import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app.market.store import MarketStore
from app.market.simulation import SimulationStore
from app.market.ai.service import MarketAI, with_time_labels
from app.market.ai.provider import FreeModelClient,ProviderError
from app.market.ai.audio import audio_input,audio_output,setup_message


class FakeClient:
    def __init__(self,text=None,fail=False): self.text=text;self.fail=fail;self.calls=[]
    def complete(self,messages,kind='text'):
        self.calls.append(messages)
        if self.fail: raise ProviderError('Provider unavailable in explicit fake test')
        context=json.loads(messages[-1]['content']) if isinstance(messages[-1]['content'],str) else {}
        point=context.get('indicator',{})
        return {'text':self.text if self.text is not None else json.dumps({'action':point.get('signal') or 'hold','reason':'Confirmed completed SMA crossover in this fictional simulation','evidence_time':point.get('time',0)}),'model':'explicit-test-double','usage':{}}


class AITests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.store=MarketStore(Path(self.tmp.name)/'market.db');self.store.initialize()
        self.simulations=SimulationStore(self.store);self.simulations.initialize();self.client=FakeClient();self.ai=MarketAI(self.simulations,self.client);self.ai.initialize()
        values=[100]*20+[90]*5+[110]*6+[80]*6+[120]*6
        bars=[{'time':1800000000+i*3600,'open':v,'high':v+1,'low':v-1,'close':v,'volume':100,'volume_known':True,'complete':True,'source_time':1800003600+i*3600} for i,v in enumerate(values)]
        self.data=self.simulations.save_dataset({'symbol':'AAPL','interval':'1h','source':'explicit synthetic test fixture','fetched_at':1800300000,'bars':bars})
        self.context={'symbol':'AAPL','simulation_only':True,'source':{'mode':'explicit recorded fixture'},'candles':bars[:22],
                      'indicator':{'time':123,'signal':'buy','fast':101,'slow':100,'provisional':False},
                      'account':{'quantity':0,'cash':10000},'recent_fills':[]}
    def tearDown(self): self.tmp.cleanup()

    def test_valid_decision_and_exact_context_persist(self):
        value=self.ai.decide(self.context)
        self.assertEqual(value['validation'],'accepted');self.assertEqual(value['decision']['action'],'buy')
        self.assertEqual(self.ai.records()[0]['context'],self.context)
        self.assertEqual(value['action_taken'],'hold; no order submitted')

    def test_model_context_supplies_exact_utc_labels_without_mutating_input(self):
        original={'source':{'fetched_at':1795099465},'indicator':{'time':1795033800}}
        value=with_time_labels(original)
        self.assertEqual(value['indicator']['time_utc'],'2026-11-18T20:30:00Z')
        self.assertEqual(value['source']['fetched_at_utc'],'2026-11-19T14:44:25Z')
        self.assertNotIn('time_utc',original['indicator'])
        self.assertNotIn('fetched_at_utc',original['source'])

    def test_selected_bot_context_keeps_its_account_and_rejects_other_chart(self):
        bot=self.ai.create_bot('AAPL',self.data['id'])
        for _ in self.data['bars']: self.ai.advance(bot['id'])
        current=self.ai.bot(bot['id'])
        context=self.ai.context('AAPL',self.data['id'],bot['id'])
        self.assertEqual(context['account'],current['result']['account'])
        self.assertEqual(context['recent_fills'],current['result']['fills'][-5:])
        self.assertEqual(context['account_source'],'selected AI bot')
        with self.assertRaises(ValueError): self.ai.context('MSFT',self.data['id'],bot['id'])
        with self.assertRaises(ValueError): self.ai.context('AAPL','another-dataset',bot['id'])

    def test_chart_context_uses_displayed_windows_and_bot_keeps_its_own(self):
        chart=self.ai.context('AAPL',self.data['id'],through=26,short=2,long=3)
        self.assertEqual(chart['parameters'],{'short':2,'long':3})
        self.assertEqual(chart['indicator']['fast'],100)
        self.assertAlmostEqual(chart['indicator']['slow'],290/3)
        bot=self.ai.create_bot('AAPL',self.data['id'])
        self.assertEqual(self.ai.context('AAPL',self.data['id'],bot['id'],short=2,long=3)['parameters'],{'short':5,'long':20})

    def test_invalid_json_action_extras_wrong_time_and_conflicting_signal_hold(self):
        for raw in ['not json','{"action":"buy"}',json.dumps({'action':'buy','reason':'a valid explanation','evidence_time':123,'quantity':999}),json.dumps({'action':'sell','reason':'wrong direction signal','evidence_time':123}),json.dumps({'action':'buy','reason':'wrong candle identifier','evidence_time':999}),json.dumps({'action':'buy','reason':'no integer evidence time','evidence_time':'123'})]:
            self.ai.client=FakeClient(raw);value=self.ai.decide(self.context)
            self.assertEqual(value['validation'],'blocked');self.assertEqual(value['decision']['action'],'hold')

    def test_provider_failure_stale_and_position_constraints_do_not_trade(self):
        self.ai.client=FakeClient(fail=True);self.assertEqual(self.ai.decide(self.context)['decision']['action'],'hold')
        self.ai.client=FakeClient();stale=copy.deepcopy(self.context);stale['source']['mode']='live observed candles';stale['candles'][-1]['source_time']=0
        self.ai.decide(stale);self.assertEqual(self.ai.client.calls,[])
        self.ai.client=FakeClient();held=copy.deepcopy(self.context);held['account']['quantity']=1
        self.assertEqual(self.ai.decide(held)['validation'],'blocked')

    def test_historical_ai_bot_uses_prefix_and_later_fills(self):
        bot=self.ai.create_bot('AAPL',self.data['id'])
        for _ in self.data['bars']: self.ai.advance(bot['id'])
        result=self.ai.bot(bot['id'])
        self.assertTrue(result['result']['fills'])
        for fill in result['result']['fills']:
            order=next(o for o in result['result']['orders'] if o['id']==fill['order_id'])
            self.assertGreater(fill['time'],order['signal_time'])
        for message in self.client.calls:
            context=json.loads(message[-1]['content'])
            self.assertLessEqual(max(b['time'] for b in context['candles']),context['indicator']['time'])
        saved=result['result'];self.ai.advance(bot['id']);self.assertEqual(self.ai.bot(bot['id'])['result'],saved)

    def test_live_order_eligibility_starts_after_model_response(self):
        from app.market.strategy import Simulation
        engine=Simulation()
        chosen=None
        for bar in self.data['bars']:
            before=engine.dump()
            point=engine.close_bar(bar,trade=False)
            if point and point['signal']=='buy':
                chosen=(before,bar);break
        state,bar=chosen
        bot=self.ai.create_bot('AAPL',self.data['id'])
        with self.store.connect() as db:
            db.execute('UPDATE ai_bots SET dataset_id=NULL,state=? WHERE id=?',(json.dumps(state),bot['id']))
        event={'id':1,'candle':bar,'received_at':100,'reason':'interval_closed'}
        checked={'decision':{'action':'buy','reason':'explicit mocked checked decision','evidence_time':bar['time']},'validation':'accepted','record_id':'test-record'}
        with patch.object(self.store,'events',return_value=[event]),patch.object(self.ai,'decide',return_value=checked),patch('app.market.ai.service.time.time',return_value=200):
            self.ai.advance(bot['id'])
        order=self.ai.bot(bot['id'])['result']['orders'][0]
        self.assertEqual(order['known_at'],200)
        # The existing simulator quote-timing regression rejects pre-eligibility receipts.

    def test_stop_during_provider_call_discards_result(self):
        bot=self.ai.create_bot('AAPL',self.data['id'])
        ai=self.ai
        class StopClient(FakeClient):
            def complete(self,messages,kind='text'):
                ai.stop(bot['id']);return super().complete(messages,kind)
        self.ai.client=StopClient()
        for _ in range(30): self.ai.advance(bot['id'])
        value=self.ai.bot(bot['id'])
        self.assertEqual(value['active'],0);self.assertEqual(value['result']['orders'],[])
        self.assertIn('discarded',value['records'][0]['response']['action_taken'])

    def test_chat_and_vision_are_explanation_only(self):
        self.ai.client=FakeClient('This is explicitly a mocked chart explanation.')
        value=self.ai.interact(self.context,'Explain the simulation','data:image/png;base64,fake-for-unit-test')
        self.assertTrue(value['image_sent']);self.assertEqual(self.ai.records()[0]['kind'],'vision')
        self.assertIn('cannot submit',value['action_taken'])

    def test_paid_model_is_blocked_before_network(self):
        with patch.dict('os.environ',{'OPENROUTER_API_KEY':'fake-test-key'}):
            client=FreeModelClient('paid/model')
            with patch.object(client,'request') as network:
                with self.assertRaises(ProviderError): client.complete([])
                network.assert_not_called()

    def test_interrupted_provider_http_body_becomes_sanitized_service_error(self):
        from http.client import IncompleteRead
        with patch('app.market.ai.provider.urlopen',side_effect=IncompleteRead(b'secret-partial-body',20)):
            with self.assertRaises(ProviderError) as error:
                FreeModelClient.request('https://openrouter.ai/api/v1/chat/completions',{},'fake-test-key')
        self.assertIn('IncompleteRead',str(error.exception))
        self.assertNotIn('secret',str(error.exception))

    def test_audio_frames_validation_transcript_and_failure_payloads(self):
        value=audio_input({'type':'audio','data':'AAAAAA=='})
        self.assertEqual(value['realtimeInput']['audio']['mimeType'],'audio/pcm;rate=16000')
        for message in ({'type':'audio','data':'invalid%'},{'type':'audio','data':'AA=='},{'type':'trade','action':'buy'}):
            with self.assertRaises(ValueError): audio_input(message)
        output=audio_output({'serverContent':{'outputTranscription':{'text':'Fictional account'},'turnComplete':True,'modelTurn':{'parts':[{'inlineData':{'mimeType':'audio/pcm;rate=24000','data':'AAAA'}}]}}})
        self.assertEqual([x['type'] for x in output],['audio','transcript','turn_complete'])
        self.assertNotIn('tools',setup_message(self.context,'gemini-3.8-live')['setup'])
        self.assertEqual(setup_message(self.context,'gemini-3.8-live')['setup']['generationConfig']['maxOutputTokens'],1024)

if __name__=='__main__':unittest.main()


class AudioSessionTests(unittest.IsolatedAsyncioTestCase):
    async def test_audio_setup_uses_selected_bot_account(self):
        import asyncio
        from app.market.ai import audio as module
        snapshot={'symbol':'AAPL','account':{'equity':9760.41},'account_source':'selected AI bot'}
        class Socket:
            headers={}
            def __init__(self):self.messages=[]
            async def accept(self):pass
            async def send_json(self,value):self.messages.append(value)
            async def receive_text(self):return '{"type":"stop"}'
            async def close(self,code=1000):pass
        class Provider:
            def __init__(self):self.messages=[]
            async def __aenter__(self):return self
            async def __aexit__(self,*args):pass
            async def send(self,value):self.messages.append(json.loads(value))
            async def recv(self):return '{"setupComplete":{}}'
            def __aiter__(self):return self
            async def __anext__(self):await asyncio.Future()
        ws=Socket();provider=Provider()
        with patch.dict('os.environ',{'GEMINI_API_KEY':'fake-test-key','GEMINI_LIVE_MODEL':'gemini-3.8-live'}),patch.object(module.ai,'context',return_value=snapshot) as context,patch.object(module,'connect',return_value=provider):
            await module.audio(ws,'AAPL','recorded-dataset','selected-bot')
        context.assert_called_once_with('AAPL','recorded-dataset','selected-bot')
        self.assertEqual(ws.messages[0]['context'],snapshot)
        self.assertIn('9760.41',provider.messages[0]['setup']['systemInstruction']['parts'][0]['text'])

    async def test_missing_key_returns_explicit_failure_without_provider_call(self):
        from app.market.ai import audio as module
        class Socket:
            headers={}
            def __init__(self):self.messages=[];self.closed=None
            async def accept(self):pass
            async def send_json(self,value):self.messages.append(value)
            async def close(self,code=1000):self.closed=code
        ws=Socket()
        with patch.dict('os.environ',{'GEMINI_API_KEY':''}),patch.object(module,'connect') as connection:
            await module.audio(ws)
            connection.assert_not_called()
        self.assertEqual(ws.messages[0]['type'],'error')
        self.assertIn('unavailable',ws.messages[0]['message'])
        self.assertEqual(ws.closed,1008)

    async def test_audio_provider_failure_is_sanitized_and_socket_closed(self):
        from app.market.ai import audio as module
        class Socket:
            headers={}
            def __init__(self):self.messages=[];self.closed=False
            async def accept(self):pass
            async def send_json(self,value):self.messages.append(value)
            async def close(self,code=1000):self.closed=True
        class Broken:
            async def __aenter__(self):raise RuntimeError('secret-test-token must not appear')
            async def __aexit__(self,*args):pass
        ws=Socket()
        with patch.dict('os.environ',{'GEMINI_API_KEY':'secret-test-token','GEMINI_LIVE_MODEL':'gemini-3.8-live'}),patch.object(module.ai,'context',return_value={}),patch.object(module,'connect',return_value=Broken()):
            await module.audio(ws)
        self.assertTrue(ws.closed);self.assertEqual(ws.messages[0]['type'],'error')
        self.assertNotIn('secret-test-token',json.dumps(ws.messages))

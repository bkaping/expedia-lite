"""Live pre-demo checks. Uses public market data and fictional speech only.
Run a separate API on port8001 with a temporary MARKET_DB_PATH and feed disabled.
The main app on8000 keeps its saved demo account. No keys are printed or saved.
"""
import argparse
import asyncio
import base64
import json
import sqlite3
import time
import urllib.error
import urllib.parse
import urllib.request
import wave
from pathlib import Path
import pandas as pd
from websockets.asyncio.client import connect

ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('--lab',default='http://127.0.0.1:8001')
parser.add_argument('--main',default='http://127.0.0.1:8000')
parser.add_argument('--speech',required=True,type=Path)
parser.add_argument('--output',required=True,type=Path)
args=parser.parse_args();args.output.mkdir(parents=True,exist_ok=True)
report={'checked_at_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'checks':{},'failures':{},'scope':'Real providers, real Yahoo recording and live observations. Audio input is deliberately synthesized fictional speech, not human microphone capture.'}


def api(base,path,body=None):
    request=urllib.request.Request(base+path,data=json.dumps(body).encode() if body is not None else None,headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(request,timeout=55) as response:return json.load(response)


def save():
    (args.output/'verification.json').write_text(json.dumps(report,indent=2)+'\n')


def check(name,action):
    try:
        value=action();report['checks'][name]=value
        print(name+': PASS',flush=True);save();return value
    except Exception as error:
        report['failures'][name]={'type':type(error).__name__,'message':str(error)[:350]}
        print(name+': FAIL '+str(error)[:150],flush=True);save()


def baseline(data):
    run=api(args.lab,'/api/strategy/backtests',{'dataset_id':data['id'],'short':5,'long':20,'initial_cash':10000,'fee':1,'slippage_bps':5})
    assert run==api(args.lab,'/api/strategy/backtests/'+run['id'])
    result=run['result'];series=pd.Series([b['close'] for b in data['bars']]);fast=series.rolling(5).mean();slow=series.rolling(20).mean();errors=[]
    for i,point in enumerate(result['indicators']):
        for key,reference in [('fast',fast),('slow',slow)]:
            if pd.notna(reference[i]):errors.append(abs(reference[i]-point[key]))
        expected='buy' if fast[i]>slow[i] and fast.shift()[i]<=slow.shift()[i] else 'sell' if fast[i]<slow[i] and fast.shift()[i]>=slow.shift()[i] else None
        assert point['signal']==expected
    assert len(result['fills'])==9 and abs(result['account']['equity']-9615.637271934265)<1e-6
    for fill in result['fills']:
        order=next(o for o in result['orders'] if o['id']==fill['order_id']);assert fill['time']>order['signal_time']
    return {'account':result['account'],'fills':len(result['fills']),'max_drawdown_pct':result['max_drawdown_pct'],'max_sma_error':max(errors),'crossovers_match_pandas':True,'reopen_identical':True,'later_fills':True}


def bot_run(data):
    bot=api(args.lab,'/api/ai/bots',{'symbol':'AAPL','dataset_id':data['id']});deadline=time.monotonic()+210
    try:
        while bot['active'] and time.monotonic()<deadline:
            time.sleep(.35);bot=api(args.lab,'/api/ai/bots/'+bot['id'])
        assert not bot['active'],'Bot did not stop within its call/time limit'
        assert 0<len(bot['records'])<=5
        for record in bot['records']:
            context=record['context'];assert max(b['time'] for b in context['candles'])<=context['indicator']['time']
            response=record['response'];assert response.get('usage',{}).get('cost',0)==0
        for fill in bot['result']['fills']:
            order=next(o for o in bot['result']['orders'] if o['id']==fill['order_id']);assert fill['time']>order['signal_time']
        assert any(r['response']['model'] for r in bot['records']),'No real model response observed'
        return bot
    finally:
        if bot['active']:api(args.lab,'/api/ai/bots/'+bot['id']+'/stop',{})


def free_result(path,body):
    result=api(args.lab,path,body)
    assert result.get('model') and result.get('usage',{}).get('cost')==0
    return result


async def market_checks():
    result={}
    async with connect(args.main.replace('http:','ws:')+'/api/market/ws?symbol=ANT',open_timeout=10) as ws:
        frame=json.loads(await asyncio.wait_for(ws.recv(),10));deadline=time.monotonic()+35
        while (not frame['events'] or frame['feed']['state']!='live') and time.monotonic()<deadline:
            frame=json.loads(await asyncio.wait_for(ws.recv(),10))
        result['feed']=frame['feed'];result['saved_candles']=len(frame['events'])
        assert frame['events'],'No ANT Yahoo observations received'
        event=frame['events'][-1]
        with sqlite3.connect(ROOT/'backend/data/market.db') as db:
            row=db.execute('SELECT candle FROM candle_events WHERE id=?',(event['id'],)).fetchone()
            assert json.loads(row[0])==event['candle']
        result['socket_equals_committed_sqlite']=True
        result['current_live']=frame['feed']['state']=='live'
        # Main app was explicitly started with the live feed enabled for this test.
        try:
            api(args.main,'/api/market/feed',{'enabled':False})
            unavailable=json.loads(await asyncio.wait_for(ws.recv(),10))
            assert unavailable['feed']['state']=='unavailable' and unavailable['events']
            result['unavailable_preserves_candles']=True
        finally:api(args.main,'/api/market/feed',{'enabled':True})
    async with connect(args.main.replace('http:','ws:')+'/api/market/ws?symbol=ANT&mode=replay&speed=50') as ws:
        start=json.loads(await asyncio.wait_for(ws.recv(),10));assert start['type']=='replay_start';count=0
        while count<3:
            message=json.loads(await asyncio.wait_for(ws.recv(),10))
            if message['type']=='replay_done':break
            assert message['event']['id']<=start['through'];count+=1
        assert count>0;result['replay_prefix_events_checked']=count;result['fixed_replay_boundary']=start['through']
    return result


async def audio_check(bot):
    with wave.open(str(args.speech),'rb') as sound:
        assert (sound.getnchannels(),sound.getsampwidth(),sound.getframerate())==(1,2,16000)
        pcm=sound.readframes(sound.getnframes())
    assert pcm
    query=urllib.parse.urlencode({'symbol':bot['symbol'],'dataset_id':bot['dataset_id'],'bot_id':bot['id']})
    result={'input':'Deliberately synthesized fictional spoken question','input_pcm_bytes':len(pcm),'turns':[]}
    async with connect(args.main.replace('http:','ws:')+'/api/ai/audio?'+query,origin='http://127.0.0.1:5173',open_timeout=10,max_size=2_000_000) as ws:
        ready=json.loads(await asyncio.wait_for(ws.recv(),35));assert ready['type']=='ready',ready
        assert ready['context']['account']==bot['result']['account']
        result.update(model=ready['model'],selected_bot_context_matches=True,context_account=ready['context']['account'])
        for offset in range(0,len(pcm),3200):
            await ws.send(json.dumps({'type':'audio','data':base64.b64encode(pcm[offset:offset+3200]).decode()}));await asyncio.sleep(.1)
        await ws.send(json.dumps({'type':'end_turn'}))
        for turn in range(2):
            if turn:await ws.send(json.dumps({'type':'text','text':'State the selected simulated account equity in one complete sentence.'}))
            output=bytearray();transcripts=[];complete=False;deadline=time.monotonic()+25
            while time.monotonic()<deadline:
                message=json.loads(await asyncio.wait_for(ws.recv(),25))
                if message['type']=='audio':output.extend(base64.b64decode(message['data']))
                elif message['type']=='transcript':transcripts.append({'role':message['role'],'text':message['text']})
                elif message['type']=='turn_complete':complete=True;break
                elif message['type'] in ('error','ended'):raise AssertionError(message)
            assert output and complete,'Expected complete provider audio turn'
            assistant=''.join(t['text'] for t in transcripts if t['role']=='assistant')
            assert assistant.strip().endswith(('.', '?', '!')),'Speech still appears truncated: '+assistant
            result['turns'].append({'kind':'audio-input' if turn==0 else 'text-input','output_pcm_bytes':len(output),'output_seconds':len(output)/48000,'turn_complete':complete,'transcripts':transcripts})
            with wave.open(str(args.output/f'gemini-response-{turn+1}.wav'),'wb') as sound:
                sound.setnchannels(1);sound.setsampwidth(2);sound.setframerate(24000);sound.writeframes(output)
        assert any(t['role']=='user' and 'hold' in t['text'].lower() for t in result['turns'][0]['transcripts']),'No recognized speech input'
        await ws.send(json.dumps({'type':'stop'}))
    return result


check('health',lambda:api(args.main,'/api/health'))
existing=api(args.main,'/api/ai/bots/latest')['bot']
data=api(args.lab,'/api/strategy/history/sample',{})
check('baseline',lambda:baseline(data))
check('real_ai_bot',lambda:bot_run(data))
scope={'symbol':'AAPL','dataset_id':data['id']}
check('real_decision',lambda:free_result('/api/ai/decision',scope))
check('real_chat',lambda:free_result('/api/ai/chat',{**scope,'question':'Explain the current SMA values, source mode, and simulated account. Keep it brief.'}))
image=(ROOT/'docs/assignment4-part2-evidence/indicators-dashboard.png').read_bytes();mime='image/png' if image.startswith(b'\x89PNG') else 'image/jpeg'
check('real_chart_vision',lambda:free_result('/api/ai/vision',{**scope,'question':'Describe the visible chart candles and SMA lines. Distinguish the image from the supplied exact numeric values.','image':'data:'+mime+';base64,'+base64.b64encode(image).decode()}))
check('anthropic_history',lambda:{k:v for k,v in api(args.main,'/api/strategy/history/fetch',{'symbol':'ANT'}).items() if k!='bars'})
check('anthropic_stream_database_failure_replay',lambda:asyncio.run(market_checks()))
check('real_two_way_audio_and_selected_account',lambda:asyncio.run(audio_check(existing)))
final=api(args.main,'/api/ai/bots/latest')['bot'];assert final['id']==existing['id'] and final['result']==existing['result']
report['saved_demo_preserved']=True;save()
print(json.dumps({'passed':list(report['checks']),'failures':report['failures'],'saved_demo_preserved':True},indent=2))
if report['failures']:raise SystemExit(1)

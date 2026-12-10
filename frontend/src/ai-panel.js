import { ref,computed,onMounted,onBeforeUnmount,watch } from 'vue'
import { startVoice } from './voice.js'
const base=import.meta.env.VITE_API_BASE_URL||''
async function api(path,body) {
  const response=await fetch(base+'/api/ai'+path,body===undefined?{}:{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})
  const value=await response.json()
  if(!response.ok)throw new Error(typeof value.detail==='string'?value.detail:'AI request failed')
  return value
}
export default {
 props:['symbol','mode','datasetId','captureChart'],
 setup(props) {
  const status=ref(null),bot=ref(null),records=ref([]),busy=ref(false),error=ref(''),question=ref('Explain the latest SMA signal and the simulated account outcome.'),answer=ref(null),proposal=ref(null)
  const voiceState=ref('disconnected'),transcript=ref(''),voicePrompt=ref('Explain the latest SMA crossover in this simulation.'),mic=ref(false)
  let poller,voice,scopeRevision=0,voiceGeneration=0
  const sameBot=computed(()=>bot.value?.symbol===props.symbol&&(bot.value.dataset_id||null)===(props.mode==='backtest'?props.datasetId||null:null))
  const account=computed(()=>sameBot.value?bot.value?.result.account:null)
  const scope=()=>({symbol:props.symbol,dataset_id:props.mode==='backtest'?props.datasetId||null:null,bot_id:sameBot.value?bot.value.id:null})
  const refresh=async()=>{
   try {const [s,b,r]=await Promise.all([api('/status'),api('/bots/latest'),api('/records')]);status.value=s;bot.value=b.bot;records.value=r.records}catch{}
  }
  const task=async (request,commit)=>{
   if(busy.value)return
   const current=scopeRevision;busy.value=true;error.value=''
   try{const value=await request();if(current===scopeRevision){commit(value);await refresh()}}
   catch(e){if(current===scopeRevision)error.value=e.message}
   finally{busy.value=false}
  }
  const decide=()=>task(()=>api('/decision',scope()),value=>proposal.value=value)
  const chat=()=>task(()=>api('/chat',{...scope(),question:question.value}),value=>answer.value=value)
  const vision=()=>task(()=>api('/vision',{...scope(),bot_id:null,question:'Interpret the visible candles and SMA lines in this chart. Separate visual inference from the exact supplied values.',image:props.captureChart()}),value=>answer.value=value)
  const start=()=>task(()=>api('/bots',scope()),value=>bot.value=value)
  const stop=()=>task(()=>api('/bots/'+bot.value.id+'/stop',{}),value=>bot.value=value)
  const stopAudio=()=>{voiceGeneration++;voice?.stop();voice=null;voiceState.value='disconnected';mic.value=false}
  const connectAudio=async()=>{
   const current=++voiceGeneration
   error.value='';transcript.value='';voiceState.value='connecting'
   try{
    const session=await startVoice({...scope(),onState:s=>{if(current===voiceGeneration){voiceState.value=s;if(s==='failed'||s==='disconnected')mic.value=false}},onText:(role,text)=>{if(current===voiceGeneration)transcript.value=(transcript.value+'\n'+role+': '+text).slice(-5000)},onError:message=>{if(current===voiceGeneration)error.value=message}})
    if(current!==voiceGeneration)session.stop();else voice=session
   }catch(e){if(current===voiceGeneration){error.value=e.message;voiceState.value='failed'}}
  }
  const toggleMic=async()=>{
   const current=voiceGeneration
   try{await voice?.microphone(!mic.value);if(current===voiceGeneration)mic.value=!mic.value}
   catch(e){if(current===voiceGeneration){mic.value=false;error.value='Microphone unavailable or permission denied. '+e.message}}
  }
  const askVoice=()=>voice?.sendText(voicePrompt.value)
  watch(()=>[props.symbol,props.mode,props.datasetId],()=>{scopeRevision++;stopAudio();answer.value=null;proposal.value=null;error.value=''})
  onMounted(()=>{refresh();poller=setInterval(refresh,2500)})
  onBeforeUnmount(()=>{clearInterval(poller);stopAudio()})
  return{status,bot,records,busy,error,question,answer,proposal,account,sameBot,voiceState,transcript,voicePrompt,mic,decide,chat,vision,start,stop,connectAudio,stopAudio,toggleMic,askVoice,
   money:n=>new Intl.NumberFormat('en-US',{style:'currency',currency:'USD'}).format(n),date:t=>new Date(t*1000).toISOString().replace('T',' ').slice(0,19)+' UTC'}
 },
 template:`<section class="records ai-panel" aria-label="AI workstation"><div class="panel-heading"><div><div class="eyebrow">PART 4.3 · SIMULATION ONLY</div><h2>AI decisions & interaction</h2></div><span class="bar-state">FREE MODELS ONLY · NO BROKER</span></div>
 <div class="strategy-body"><p class="strategy-intro">The model can confirm a completed SMA crossover or HOLD. Code validates the response, position limits and timing. Only the simulator sets quantity, costs and fill price.</p>
 <div class="strategy-actions"><button data-testid="ai-decision" @click="decide" :disabled="busy">Review current decision</button><button data-testid="ai-start" class="primary-action" @click="start" :disabled="busy || bot?.active || mode==='replay' || (mode==='backtest'&&!datasetId)">{{mode==='backtest'?'Start AI bot on recorded history':'Start live AI paper bot'}}</button><button data-testid="ai-stop" @click="stop" :disabled="!bot?.active || busy">Stop AI bot</button><span class="dataset-note">Maximum 5 model decisions per bot. Starting is explicit; restart never resumes AI calls.</span></div>
 <p v-if="bot" class="dataset-note">Bot {{bot.id.slice(0,10)}} · {{bot.symbol}} · {{bot.active?'RUNNING':'STOPPED'}} · {{bot.dataset_id?'Recorded Yahoo candles + live AI calls':'Live observed Yahoo candles'}} · {{bot.position}} historical bars processed · {{bot.result.fills.length}} simulated fills</p>
 <div v-if="account" class="account-grid" data-testid="ai-account"><div><span>AI SIMULATED EQUITY</span><strong>{{money(account.equity)}}</strong></div><div><span>CASH / POSITION</span><strong>{{money(account.cash)}} / {{account.quantity.toFixed(6)}}</strong></div><div><span>REALIZED / UNREALIZED P/L</span><strong>{{money(account.realized_pnl)}} / {{money(account.unrealized_pnl)}}</strong></div></div>
 <div v-if="sameBot && bot.result.fills.length" class="table-scroll"><table data-testid="ai-fills"><thead><tr><th>AI FILL (UTC)</th><th>SIDE</th><th>UNITS</th><th>PRICE / FEE</th><th>CASH AFTER</th></tr></thead><tbody><tr v-for="fill in bot.result.fills.slice(-5)" :key="fill.order_id"><td>{{date(fill.time)}}</td><td>{{fill.side.toUpperCase()}}</td><td>{{fill.quantity.toFixed(6)}}</td><td>{{money(fill.price)}} / {{money(fill.fee)}}</td><td>{{money(fill.cash_after)}}</td></tr></tbody></table></div>
 <div v-if="proposal" class="ai-reply"><b>MODEL {{proposal.decision.action.toUpperCase()}} · {{proposal.validation}}</b><p>{{proposal.decision.reason}}</p><small>{{proposal.action_taken}} · {{proposal.model || 'No usable provider response'}}</small></div>
 <p v-if="error" role="alert" class="notice">{{error}}</p>
 <div class="ai-columns"><div><h3>Grounded text & chart vision</h3><label class="ai-label">Question about this workstation<textarea v-model="question" maxlength="600" rows="2" /></label><div class="strategy-actions"><button data-testid="ai-chat" @click="chat" :disabled="busy">Ask chatbot</button><button data-testid="ai-vision" @click="vision" :disabled="busy">Interpret chart image</button></div><p class="dataset-note">Shares selected market candles, SMA values, simulated account and recent fills. Vision sends the full selected chart PNG and matching chart context (the separate SMA paper account, not the shorter AI bot run). Explanations cannot submit orders.</p><div v-if="answer" class="ai-reply" data-testid="ai-answer"><p>{{answer.answer}}</p><small>{{answer.model}} · {{answer.image_sent?'Chart image received by model':'Text and numeric context'}} · {{answer.action_taken}}</small></div></div>
 <div><h3>Live two-way speech</h3><p class="dataset-note">Gemini Live · {{status?.audio_configured?'key configured':'key missing'}} · {{voiceState}}. Voice gets a fixed market snapshot and can explain it, but cannot trade. Audio and live transcripts are not saved.</p><div class="strategy-actions"><button data-testid="audio-connect" @click="connectAudio" :disabled="voiceState==='ready'||voiceState==='connecting'">Connect live audio</button><button @click="stopAudio" :disabled="voiceState==='disconnected'">Disconnect</button><button @click="toggleMic" :disabled="voiceState!=='ready'">{{mic?'Stop microphone':'Enable microphone'}}</button></div><label class="ai-label">Spoken-response prompt<input v-model="voicePrompt" maxlength="600" /></label><button class="voice-send" @click="askVoice" :disabled="voiceState!=='ready'">Send to live voice</button><p class="dataset-note">Microphone starts only after you enable it and allow browser access. Input: PCM 16 kHz. Response: streamed PCM 24 kHz. Automatic 60-second session limit; no paid fallback.</p><pre class="voice-transcript" aria-live="polite">{{transcript || 'Live transcript will appear here.'}}</pre></div></div>
 </div><div class="panel-heading"><h2>Decision audit & simulated actions</h2><span class="dataset-note">Saved evidence; failures become HOLD</span></div><div v-for="item in (sameBot?bot.records:records.filter(r=>r.kind==='decision' && r.symbol===symbol && (mode==='backtest'?r.context.source.dataset_id===datasetId:r.context.source.mode.startsWith('live')))).slice(0,5)" :key="item.id" class="decision-row" data-testid="decision-record"><b>{{item.response.decision?.action.toUpperCase()}} · {{item.response.validation}}</b><span>{{date(item.context.indicator?.time || 0)}} · {{item.response.model || 'Provider unavailable / blocked'}}</span><p>{{item.response.decision?.reason}}</p><small>{{item.response.action_taken}}</small></div><p class="strategy-footnote">The bot's own account and fill history are retained in SQLite. Recorded-data AI runs are simulations, not new live market observations. AI can be wrong; validation protects the simulator’s rules, not investment performance.</p></section>`
}

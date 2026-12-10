// Provider credentials remain on FastAPI. This is real PCM streaming, not browser TTS.
export async function startVoice({symbol,dataset_id,bot_id,onState,onText,onError}) {
 const base=import.meta.env?.VITE_API_BASE_URL||globalThis.location.origin
 const url=new URL('/api/ai/audio',base);url.protocol=url.protocol==='https:'?'wss:':'ws:'
 url.search=new URLSearchParams({symbol,...(dataset_id?{dataset_id}:{}),...(bot_id?{bot_id}:{})})
 const socket=new WebSocket(url)
 let inputContext,stream,processor,nextPlay=0,closed=false,failed=false
 const outputContext=new AudioContext({sampleRate:24000});try{await outputContext.resume()}catch(error){socket.close();await outputContext.close();throw error}
 const playing=new Set()
 const clearPlayback=()=>{for(const source of playing){try{source.stop()}catch{}}playing.clear();nextPlay=0}
 const stopMic=()=>{processor?.disconnect();stream?.getTracks().forEach(t=>t.stop());inputContext?.close().catch(()=>{});processor=null;stream=null;inputContext=null}
 let timer=setTimeout(()=>fail('Live audio setup timed out'),30000)
 const stop=()=>{if(closed)return;closed=true;clearTimeout(timer);stopMic();clearPlayback();outputContext.close().catch(()=>{});if(socket.readyState===1)socket.send(JSON.stringify({type:'stop'}));socket.close();onState(failed?'failed':'disconnected')}
 const fail=message=>{failed=true;onError(message);stop()}
 const receive=async event=>{
  if(closed)return
  const message=JSON.parse(event.data)
  if(message.type==='ready'){clearTimeout(timer);onState('ready');timer=setTimeout(stop,60000)}
  if(message.type==='error')fail(message.message)
  if(message.type==='ended')stop()
  if(message.type==='interrupted')clearPlayback()
  if(message.type==='transcript')onText(message.role,message.text)
  if(message.type==='audio'){
   const bytes=Uint8Array.from(atob(message.data),c=>c.charCodeAt(0));const view=new DataView(bytes.buffer)
   if(bytes.length%2)throw new Error('Invalid provider PCM frame')
   const buffer=outputContext.createBuffer(1,bytes.length/2,message.sample_rate)
   const samples=buffer.getChannelData(0);for(let i=0;i<samples.length;i++)samples[i]=view.getInt16(i*2,true)/32768
   const source=outputContext.createBufferSource();source.buffer=buffer;source.connect(outputContext.destination)
   nextPlay=Math.max(nextPlay,outputContext.currentTime+.03);source.start(nextPlay);nextPlay+=buffer.duration
   playing.add(source);source.onended=()=>playing.delete(source)
  }
 }
 socket.onmessage=event=>receive(event).catch(error=>fail(error.message))
 socket.onclose=()=>{stop();onState(failed?'failed':'disconnected')}
 socket.onerror=()=>fail('Live audio socket unavailable')
 return {stop,sendText:text=>{if(socket.readyState===1)socket.send(JSON.stringify({type:'text',text}))},
  microphone:async enabled=>{
   if(!enabled){stopMic();if(socket.readyState===1)socket.send(JSON.stringify({type:'end_turn'}));return}
   try {
    stream=await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:true,noiseSuppression:true},video:false})
    if(closed){stopMic();throw new Error('Voice session ended before microphone permission completed')}
    inputContext=new AudioContext({sampleRate:16000});await inputContext.audioWorklet.addModule('/pcm-worklet.js')
    if(closed){stopMic();throw new Error('Voice session ended during microphone setup')}
    const source=inputContext.createMediaStreamSource(stream);processor=new AudioWorkletNode(inputContext,'pcm-capture')
    processor.port.onmessage=event=>{if(socket.readyState!==1||socket.bufferedAmount>64000)return;const bytes=new Uint8Array(event.data);let binary='';for(const b of bytes)binary+=String.fromCharCode(b);socket.send(JSON.stringify({type:'audio',data:btoa(binary)}))}
    source.connect(processor);processor.connect(inputContext.destination)
   }catch(error){stopMic();throw error}
  }}
}

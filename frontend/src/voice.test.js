import test from 'node:test'
import assert from 'node:assert/strict'
import {startVoice} from './voice.js'

function environment(){
 const sockets=[],contexts=[]
 globalThis.location={origin:'http://localhost:5173'}
 globalThis.WebSocket=class {constructor(url){this.url=url;this.readyState=1;sockets.push(this)}send(){}close(){this.readyState=3}}
 globalThis.AudioContext=class {constructor(){contexts.push(this)}async resume(){}async close(){this.closed=true}}
 return {sockets,contexts}
}
test('provider failure closes output and preserves failed state',async()=>{
 const {sockets,contexts}=environment();const states=[],errors=[]
 const voice=await startVoice({symbol:'AAPL',onState:s=>states.push(s),onText:()=>{},onError:e=>errors.push(e)})
 sockets[0].onmessage({data:JSON.stringify({type:'error',message:'provider unavailable'})})
 await Promise.resolve()
 assert.equal(sockets[0].readyState,3);assert.equal(contexts[0].closed,true)
 sockets[0].onclose();assert.equal(states.at(-1),'failed');assert.deepEqual(errors,['provider unavailable']);voice.stop()
})
test('late microphone permission after disconnect stops all granted tracks',async()=>{
 environment();let grant,stops=0
 Object.defineProperty(globalThis,'navigator',{configurable:true,value:{mediaDevices:{getUserMedia:()=>new Promise(resolve=>grant=resolve)}}})
 const voice=await startVoice({symbol:'AAPL',onState:()=>{},onText:()=>{},onError:()=>{}})
 const pending=voice.microphone(true);voice.stop();grant({getTracks:()=>[{stop(){stops++}}]})
 await assert.rejects(pending,/session ended/);assert.equal(stops,1)
})
test('voice connects with the selected AI bot and dataset scope',async()=>{
 const {sockets}=environment()
 const voice=await startVoice({symbol:'AAPL',dataset_id:'recorded-dataset',bot_id:'selected-bot',onState:()=>{},onText:()=>{},onError:()=>{}})
 assert.equal(sockets[0].url.protocol,'ws:')
 assert.equal(sockets[0].url.searchParams.get('dataset_id'),'recorded-dataset')
 assert.equal(sockets[0].url.searchParams.get('bot_id'),'selected-bot')
 voice.stop()
})

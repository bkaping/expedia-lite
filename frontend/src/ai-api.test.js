import test from 'node:test'
import assert from 'node:assert/strict'
import {readAiResponse,requestAI} from './ai-api.js'

test('valid AI JSON remains available to the interface',async()=>{
 const data={answer:'Recorded chart explanation',image_sent:true}
 assert.deepEqual(await readAiResponse(new Response(JSON.stringify(data),{status:200})),data)
})
test('JSON service errors preserve useful backend detail',async()=>{
 await assert.rejects(readAiResponse(new Response(JSON.stringify({detail:'AI provider unavailable; no paid fallback'}),{status:503})),/provider unavailable/)
})
test('empty proxy and success bodies produce an actionable error',async()=>{
 for(const status of [200,500,502,504])await assert.rejects(readAiResponse(new Response('',{status})),/temporarily unavailable.*Check the backend/)
})
test('HTML and truncated JSON never leak browser parsing exceptions',async()=>{
 for(const body of ['<html>Bad gateway</html>','{"answer":'])await assert.rejects(readAiResponse(new Response(body,{status:500})),/temporarily unavailable/)
})
test('unexpected JSON shapes are rejected',async()=>{
 for(const body of ['null','[]','"unexpected"'])await assert.rejects(readAiResponse(new Response(body,{status:200})),/temporarily unavailable/)
})
test('network and response-stream interruption give recovery guidance',async()=>{
 const original=globalThis.fetch
 try{globalThis.fetch=async()=>{throw new TypeError('fetch failed')};await assert.rejects(requestAI('/vision',{}),/Cannot reach the AI backend/)}finally{globalThis.fetch=original}
 await assert.rejects(readAiResponse({text:async()=>{throw new Error('stream reset')}}),/response was interrupted/)
})

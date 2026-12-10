"""Gemini Live bidirectional audio relay; provider keys never leave FastAPI."""
from __future__ import annotations
import asyncio
import base64
import json
import os
import ssl
import contextlib
import certifi
from fastapi import WebSocket, WebSocketDisconnect
from websockets.asyncio.client import connect
from ...config import load_local_environment
from .routes import router, ai
from ..store import SYMBOLS

URL='wss://generativelanguage.googleapis.com/ws/google.ai.generativelanguage.v1beta.GenerativeService.BidiGenerateContent'
MODELS={'gemini-3.8-live','gemini-3.1-flash-live-preview','gemini-2.5-flash-native-audio-preview-12-2025'}


def setup_message(context,model):
    return {'setup':{'model':'models/'+model,'generationConfig':{'responseModalities':['AUDIO'],'maxOutputTokens':1024},
        'systemInstruction':{'parts':[{'text':'You explain a fictional market workstation. Answer in one complete sentence of at most 30 words. All trades are simulated. Never execute trades or imply access to a broker. Use only this fixed session snapshot for factual prices, SMA/account numbers. Say when data is recorded or unavailable, but omit calendar dates unless asked. Use supplied time_utc/fetched_at_utc labels for dates; never convert epoch numbers yourself. Ask the user to reconnect to refresh context when relevant. Context: '+json.dumps(context)}]},
        'inputAudioTranscription':{},'outputAudioTranscription':{}}}


def audio_input(message):
    kind=message.get('type')
    if kind=='audio':
        data=message.get('data','')
        raw=base64.b64decode(data,validate=True)
        if not 0<len(raw)<=32768 or len(raw)%2: raise ValueError('Invalid PCM16 chunk')
        return {'realtimeInput':{'audio':{'mimeType':'audio/pcm;rate=16000','data':data}}}
    if kind=='text':
        value=message.get('text','')
        if not isinstance(value,str) or not 1<=len(value)<=600: raise ValueError('Invalid voice-session text')
        return {'clientContent':{'turns':[{'role':'user','parts':[{'text':value}]}],'turnComplete':True}}
    if kind=='end_turn': return {'realtimeInput':{'audioStreamEnd':True}}
    raise ValueError('Unsupported audio message')


def audio_output(payload):
    result=[]
    if payload.get('setupComplete') is not None: result.append({'type':'ready'})
    content=payload.get('serverContent',{})
    if content.get('interrupted'): result.append({'type':'interrupted'})
    for part in content.get('modelTurn',{}).get('parts',[]):
        data=part.get('inlineData',{})
        if data.get('mimeType','').startswith('audio/pcm'):
            result.append({'type':'audio','data':data['data'],'sample_rate':24000})
        if part.get('text'): result.append({'type':'transcript','role':'assistant','text':part['text']})
    for key,role in [('inputTranscription','user'),('outputTranscription','assistant')]:
        if content.get(key,{}).get('text'): result.append({'type':'transcript','role':role,'text':content[key]['text']})
    if content.get('turnComplete'): result.append({'type':'turn_complete'})
    return result


@router.websocket('/audio')
async def audio(ws: WebSocket,symbol: str='AAPL',dataset_id: str | None=None,bot_id: str | None=None):
    # Only a trusted local page may access provider credentials through this relay.
    origin=ws.headers.get('origin','')
    if origin and origin not in {'http://127.0.0.1:5173','http://localhost:5173','http://127.0.0.1:5174','http://localhost:5174'}:
        await ws.close(code=1008);return
    await ws.accept()
    load_local_environment()
    key=os.getenv('GEMINI_API_KEY','');model=os.getenv('GEMINI_LIVE_MODEL','gemini-3.8-live')
    if not key:
        await ws.send_json({'type':'error','message':'Live audio unavailable: add a free-tier GEMINI_API_KEY to root .env. No fake voice connection or paid fallback.'})
        await ws.close(code=1008);return
    if model not in MODELS:
        await ws.send_json({'type':'error','message':'Live audio model is not in the approved free-tier model list'})
        await ws.close(code=1008);return
    try:
        if symbol not in SYMBOLS: raise ValueError('Unsupported symbol')
        snapshot=ai.context(symbol,dataset_id,bot_id)
        async with connect(URL,additional_headers={'x-goog-api-key':key},ssl=ssl.create_default_context(cafile=certifi.where()),open_timeout=12,max_size=2_000_000) as upstream:
            await upstream.send(json.dumps(setup_message(snapshot,model)))
            first=json.loads(await asyncio.wait_for(upstream.recv(),15))
            if 'setupComplete' not in first: raise ValueError('Audio provider did not confirm setup')
            await ws.send_json({'type':'ready','model':model,'limit_seconds':60,'context':snapshot})
            sent_bytes=0
            async def browser_to_provider():
                nonlocal sent_bytes
                while True:
                    raw=await ws.receive_text()
                    if len(raw)>60000: raise ValueError('Audio message too large')
                    message=json.loads(raw)
                    if message.get('type')=='stop': return
                    item=audio_input(message)
                    sent_bytes+=len(raw)
                    if sent_bytes>4_000_000: raise ValueError('Audio session input limit reached')
                    await upstream.send(json.dumps(item))
            async def provider_to_browser():
                async for raw in upstream:
                    payload=json.loads(raw)
                    if 'error' in payload: raise ValueError('Live audio provider reported an error')
                    for item in audio_output(payload): await ws.send_json(item)
            tasks=[asyncio.create_task(browser_to_provider()),asyncio.create_task(provider_to_browser())]
            try:
                done,_=await asyncio.wait(tasks,timeout=60,return_when=asyncio.FIRST_COMPLETED)
                for task in done: task.result()
                await ws.send_json({'type':'ended','message':'Voice session ended; 60-second maximum. Microphone audio was not saved.'})
            finally:
                for task in tasks: task.cancel()
                await asyncio.gather(*tasks,return_exceptions=True)
    except WebSocketDisconnect: pass
    except Exception as error:
        with contextlib.suppress(Exception): await ws.send_json({'type':'error','message':f'Live audio unavailable ({type(error).__name__}). No paid fallback; microphone will stop.'})
    finally:
        with contextlib.suppress(Exception): await ws.close()

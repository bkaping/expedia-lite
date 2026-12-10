"""Real Gemini Live audio-to-audio verification via FastAPI relay.
Uses locally generated fictional speech; no personal microphone is recorded.
Run: say -o /tmp/market-question.aiff 'What does hold mean in this simulated account?'
     afconvert -f WAVE -d LEI16@16000 -c 1 /tmp/market-question.aiff /tmp/market-question.wav
     .venv/bin/python scripts/verify_live_audio.py /tmp/market-question.wav
"""
import asyncio
import base64
import json
import sys
import time
import wave
from pathlib import Path
from websockets.asyncio.client import connect
ROOT=Path(__file__).resolve().parents[1]

async def main():
    path=Path(sys.argv[1]);audio=wave.open(str(path),'rb')
    assert audio.getframerate()==16000 and audio.getsampwidth()==2 and audio.getnchannels()==1
    pcm=audio.readframes(audio.getnframes());audio.close()
    assert pcm, 'Input WAV has no speech frames; regenerate outside the sandbox audio service'
    result={'checked_at':time.time(),'input':'Locally synthesized fictional question, streamed as PCM16; not a personal microphone recording','input_pcm_bytes':len(pcm),'audio_received_bytes':0,'transcripts':[]}
    output=bytearray()
    async with connect('ws://127.0.0.1:8000/api/ai/audio?symbol=AAPL',origin='http://127.0.0.1:5173',open_timeout=10,max_size=2_000_000) as ws:
        ready=json.loads(await asyncio.wait_for(ws.recv(),35))
        if ready.get('type')!='ready':
            result['success']=False;result['error']=ready
        else:
            result['model']=ready['model'];result['context']=ready['context'];result['setup_confirmed']=True
            for offset in range(0,len(pcm),3200):
                await ws.send(json.dumps({'type':'audio','data':base64.b64encode(pcm[offset:offset+3200]).decode()}))
                await asyncio.sleep(.1)
            await ws.send(json.dumps({'type':'end_turn'}))
            end=time.monotonic()+35
            while time.monotonic()<end:
                message=json.loads(await asyncio.wait_for(ws.recv(),35))
                if message['type']=='audio':output.extend(base64.b64decode(message['data']))
                elif message['type']=='transcript':result['transcripts'].append({'role':message['role'],'text':message['text']})
                elif message['type']=='error':result['error']=message;break
                elif message['type']=='turn_complete':break
            result['audio_received_bytes']=len(output);result['success']=len(output)>0
            await ws.send(json.dumps({'type':'stop'}))
    if output:
        with wave.open(str(ROOT/'docs/assignment4-part3-evidence/live-audio-response.wav'),'wb') as recording:
            recording.setnchannels(1);recording.setsampwidth(2);recording.setframerate(24000);recording.writeframes(output)
    (ROOT/'docs/assignment4-part3-evidence/live-audio-verification.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='context'},indent=2))
    if not result.get('success'):raise SystemExit(1)

asyncio.run(main())

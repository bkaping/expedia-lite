"""Real free-provider checks via the running API. Never prints or saves keys."""
import base64
import json
import time
import urllib.request
import urllib.error
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
BASE='http://127.0.0.1:8000'


def api(path,body=None):
    request=urllib.request.Request(BASE+path,data=json.dumps(body).encode() if body is not None else None,headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(request,timeout=55) as response:return json.load(response)


def main():
    data=api('/api/strategy/history/sample',{})
    scope={'symbol':'AAPL','dataset_id':data['id']}
    evidence={'checked_at':time.time(),'dataset_id':data['id'],'source':'Recorded Yahoo prices with real zero-cost OpenRouter inference; not mocked'}
    evidence['decision']=api('/api/ai/decision',scope)
    evidence['chat']=api('/api/ai/chat',{**scope,'question':'Explain the current completed SMA values and whether this simulated account is holding a position. State the source mode. No real trade advice.'})
    chart=ROOT/'docs/assignment4-part2-evidence/indicators-dashboard.png'
    raw=chart.read_bytes()
    mime='image/png' if raw.startswith(b'\x89PNG') else 'image/jpeg' if raw.startswith(b'\xff\xd8') else 'image/webp'
    image='data:'+mime+';base64,'+base64.b64encode(raw).decode()
    evidence['vision']=api('/api/ai/vision',{**scope,'question':'Describe the actual attached chart image. Identify the candle and SMA colors/patterns. Distinguish visual observations from the exact numeric context. All trading is simulated.','image':image})
    evidence['vision']['image_source']='Actual browser evidence from Part 4.2; Original image bytes sent to vision-capable free model'
    path=ROOT/'docs/assignment4-part3-evidence/live-model-verification.json'
    path.write_text(json.dumps(evidence,indent=2)+'\n')
    print(json.dumps({key:{k:v for k,v in value.items() if k in ('model','validation','decision','answer','image_sent','usage')} for key,value in evidence.items() if isinstance(value,dict)},indent=2))

if __name__=='__main__': main()

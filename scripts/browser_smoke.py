"""CI browser regression using runner-provided ChromeDriver, Python stdlib only.

Runs in GitHub Actions, not against the user's desktop. Start FastAPI, Vite and
ChromeDriver (port 9515) first. Source network is disabled; the included real
Yahoo historical snapshot is explicitly loaded via the UI.
"""
import base64
import json
import time
import urllib.request
import urllib.error
from pathlib import Path

DRIVER='http://127.0.0.1:9515'
ROOT=Path(__file__).resolve().parents[1]


def request(method,path,body=None):
    raw=json.dumps(body).encode() if body is not None else None
    req=urllib.request.Request(DRIVER+path,data=raw,method=method,headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=20) as response:
        return json.load(response)['value']


def wait(action,seconds=30):
    end=time.time()+seconds
    while time.time()<end:
        try:
            value=action()
            if value: return value
        except (urllib.error.URLError,KeyError,AssertionError): pass
        time.sleep(.25)
    raise AssertionError(f'Browser condition timed out at browser_smoke.py:{action.__code__.co_firstlineno}')


wait(lambda:request('GET','/status'))
created=request('POST','/session',{'capabilities':{'alwaysMatch':{'browserName':'chrome','goog:chromeOptions':{'args':['--headless=new','--window-size=1440,1100','--disable-dev-shm-usage']}}}})
session=created['sessionId']
base='/session/'+session


def find(selector):
    value=request('POST',base+'/element',{'using':'css selector','value':selector})
    return next(iter(value.values()))


def click(selector):
    element=wait(lambda:find(selector))
    request('POST',base+'/element/'+element+'/click',{})


def text(selector):
    return request('GET',base+'/element/'+find(selector)+'/text')


def type_number(selector,value):
    element=find(selector)
    # ChromeDriver clear() can fire change before Vue receives an input event,
    # restoring the old controlled value (5 + 2 became 52). Linux Ctrl+A types
    # a real replacement, with input before the final Tab/change event.
    request('POST',base+'/element/'+element+'/value',{'text':'\ue009a\ue000'+value+'\ue004'})
    assert request('GET',base+'/element/'+element+'/property/value')==value


try:
    request('POST',base+'/url',{'url':'http://127.0.0.1:5173/'})
    wait(lambda:'Market overview' in text('h1'))
    click('[data-testid="historical-mode"]')
    click('[data-testid="load-sample"]')
    wait(lambda:'161 hourly bars' in text('[data-testid="dataset-provenance"]'))
    click('[data-testid="run-backtest"]')
    wait(lambda:'9 fills' in text('.equity-heading'))
    assert '-3.84%' in text('[data-testid="account-summary"]')
    assert 'BUY' in text('[data-testid="orders-table"]')
    assert 'SELL' in text('[data-testid="orders-table"]')
    assert 'SMA 5' in text('[data-testid="indicator-summary"]')
    assert 'SMA 20' in text('[data-testid="indicator-summary"]')
    for selector,value in (('[data-testid="short-window"]','20'),('[data-testid="long-window"]','5')):
        type_number(selector,value)
    click('[data-testid="run-backtest"]')
    wait(lambda:'Check strategy settings' in text('[role="alert"]'))
    request('POST',base+'/refresh',{})
    wait(lambda:'Market overview' in text('h1'))
    click('[data-testid="start-paper"]')
    wait(lambda:'PAPER STRATEGY ACTIVE' in text('.strategy-panel .bar-state'))
    assert 'Cash only' in text('[data-testid="paper-state"]')
    refreshed=text('[data-testid="paper-refresh"]')
    wait(lambda:text('[data-testid="paper-refresh"]')!=refreshed)
    click('[data-testid="stop-paper"]')
    wait(lambda:'PAPER STRATEGY STOPPED' in text('.strategy-panel .bar-state'))
    wait(lambda:'frozen' in text('[data-testid="paper-state"]'))
    assert 'Anthropic' in text('#symbol')
    click('#symbol option[value="ANT"]')
    wait(lambda:'ANT' in text('.chart-panel h2'))
    click('#symbol option:first-child')
    wait(lambda:'AAPL' in text('.chart-panel h2'))
    # CI has no provider secrets: invalid/unavailable paths must stay usable.
    click('[data-testid="ai-decision"]')
    wait(lambda:'HOLD' in text('.ai-panel .ai-reply'))
    # Vision must receive the windows actually displayed after the paper demo changes them.
    for selector,value in (('[data-testid="short-window"]','2'),('[data-testid="long-window"]','3')):
        type_number(selector,value)
    # Explicit empty-proxy fixture reproduces the student's vision JSON error.
    request('POST',base+'/execute/sync',{'script':"window.visionOriginalFetch=window.fetch;window.fetch=(url,options)=>String(url).endsWith('/api/ai/vision')?(window.visionRequestBody=JSON.parse(options.body),Promise.resolve(new Response('',{status:502}))):window.visionOriginalFetch(url,options);",'args':[]})
    click('[data-testid="ai-vision"]')
    wait(lambda:'temporarily unavailable' in text('.ai-panel [role="alert"]'))
    assert 'Unexpected end of JSON' not in text('.ai-panel')
    assert request('POST',base+'/execute/sync',{'script':'return [window.visionRequestBody.short,window.visionRequestBody.long];','args':[]})==[2,3]
    request('POST',base+'/execute/sync',{'script':'window.fetch=window.visionOriginalFetch;','args':[]})
    click('[data-testid="ai-vision"]')
    wait(lambda:'not configured' in text('.ai-panel [role="alert"]'))
    # Explicit browser double: an AAPL reply must not appear after switching to ANT.
    request('POST',base+'/execute/sync',{'script':"window.demoOriginalFetch=window.fetch; window.fetch=(url,options)=>String(url).endsWith('/api/ai/chat') ? new Promise(resolve=>{window.finishDemoChat=()=>resolve(new Response(JSON.stringify({answer:'OUTDATED AAPL TEST REPLY',model:'explicit-browser-double',action_taken:'Explanation only'}),{status:200,headers:{'Content-Type':'application/json'}}))}) : window.demoOriginalFetch(url,options);",'args':[]})
    click('[data-testid="ai-chat"]')
    click('#symbol option[value="ANT"]')
    request('POST',base+'/execute/sync',{'script':'window.finishDemoChat();window.fetch=window.demoOriginalFetch;','args':[]})
    wait(lambda:request('GET',base+'/element/'+find('[data-testid="ai-chat"]')+'/enabled'))
    assert 'OUTDATED AAPL TEST REPLY' not in text('.ai-panel')
    click('#symbol option:first-child')
    wait(lambda:'AAPL' in text('.chart-panel h2'))
    click('[data-testid="ai-chat"]')
    wait(lambda:'not configured' in text('.ai-panel [role="alert"]'))
    click('[data-testid="audio-connect"]')
    wait(lambda:'failed' in text('.ai-panel'))
    assert 'No fake voice connection' in text('.ai-panel [role="alert"]')
    png=request('GET',base+'/screenshot')
    Path('/tmp/strategy-browser.png').write_bytes(base64.b64decode(png))
    print('Browser PASS: real recorded dataset, SMA overlays/readout, backtest/account/fills, invalid windows, paper start/stop, Anthropic selection, AI HOLD, unavailable chat and audio failure.')
except Exception as error:
    import traceback
    detail=traceback.format_exc().replace('\n','%0A')[-6000:]
    print('::error title=Browser regression::'+detail)
    try:
        Path('/tmp/strategy-browser.png').write_bytes(base64.b64decode(request('GET',base+'/screenshot')))
    except Exception:pass
    raise
finally:
    request('DELETE',base)

from __future__ import annotations
import json
import os
import ssl
import time
from http.client import HTTPException
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
import certifi
from ...config import load_local_environment


class ProviderError(RuntimeError):
    pass


class FreeModelClient:
    """Only the free router or catalog-confirmed zero-priced :free models are allowed."""
    def __init__(self, model=None):
        self.model=model
        self.catalog={}
        self.checked_at=0

    def complete(self,messages,kind='text'):
        load_local_environment()
        key=os.getenv('OPENROUTER_API_KEY','')
        if not key or key.startswith('PASTE_'):
            raise ProviderError('OpenRouter key is not configured in root .env')
        model=self.model or os.getenv('MARKET_AI_MODEL','openrouter/free')
        if model!='openrouter/free':
            if not model.endswith(':free'):
                raise ProviderError('Paid model blocked: only openrouter/free or zero-priced :free models are allowed')
            if time.time()-self.checked_at>900:
                self.catalog={m['id']:m for m in self.request('https://openrouter.ai/api/v1/models')['data']}
                self.checked_at=time.time()
            item=self.catalog.get(model)
            if not item or any(float(item['pricing'].get(k,0))!=0 for k in ('prompt','completion','request','image')):
                raise ProviderError('Model is not confirmed free in the provider catalog')
        payload={'model':model,'messages':messages,'temperature':0,'max_tokens':650,
                 'provider':{'max_price':{'prompt':0,'completion':0}},'reasoning':{'enabled':False}}
        result=self.request('https://openrouter.ai/api/v1/chat/completions',payload,key)
        try:
            content=result['choices'][0]['message']['content']
            if not isinstance(content,str) or not content.strip():
                raise ValueError()
            return {'text':content.strip()[:6000],'model':result.get('model',model),'usage':result.get('usage',{}),'provider':'OpenRouter free models'}
        except (KeyError,IndexError,TypeError,ValueError) as error:
            raise ProviderError('Model returned no usable text') from error

    @staticmethod
    def request(url,payload=None,key=None):
        headers={'Content-Type':'application/json','X-OpenRouter-Title':'Coursework market simulation'}
        if key: headers['Authorization']='Bearer '+key
        request=Request(url,data=json.dumps(payload).encode() if payload is not None else None,headers=headers)
        try:
            with urlopen(request,context=ssl.create_default_context(cafile=certifi.where()),timeout=35) as response:
                return json.load(response)
        except HTTPError as error:
            raise ProviderError(f'AI provider unavailable (HTTP {error.code}); no paid fallback') from error
        except (URLError,TimeoutError,ValueError,OSError,HTTPException) as error:
            raise ProviderError(f'AI provider unavailable ({type(error).__name__}); no paid fallback') from error

from __future__ import annotations
import asyncio
import base64
import os
from typing import Literal
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from ...config import load_local_environment
from ..routes import check_symbol
from ..strategy_routes import simulations
from .service import MarketAI
from .provider import ProviderError

ai=MarketAI(simulations)
router=APIRouter(prefix='/api/ai')


class Scope(BaseModel):
    symbol: str='AAPL'
    dataset_id: str | None=None
    bot_id: str | None=None


class Question(Scope):
    question: str=Field(min_length=3,max_length=600)
    image: str | None=Field(None,max_length=3_000_000)
    short: int=Field(5,ge=2,le=99)
    long: int=Field(20,ge=3,le=100)


def context(scope):
    check_symbol(scope.symbol)
    try:
        value=ai.context(scope.symbol,scope.dataset_id,scope.bot_id,short=getattr(scope,'short',5),long=getattr(scope,'long',20))
        if scope.dataset_id and value['symbol']!=scope.symbol: raise ValueError('Symbol mismatch')
        return value
    except KeyError as error: raise HTTPException(404,str(error)) from error
    except ValueError as error: raise HTTPException(422,str(error)) from error


@router.get('/status')
def status():
    load_local_environment()
    return {'text_configured':bool(os.getenv('OPENROUTER_API_KEY')),'audio_configured':bool(os.getenv('GEMINI_API_KEY')),
            'text_model':os.getenv('MARKET_AI_MODEL','openrouter/free'),'audio_model':os.getenv('GEMINI_LIVE_MODEL','gemini-3.8-live'),
            'paid_models_blocked':True,'audio_limit_seconds':60,'bot_call_limit':5}


@router.post('/decision')
def decision(scope: Scope):
    return ai.decide(context(scope),scope.bot_id)


@router.post('/chat')
def chat(question: Question):
    if question.image: raise HTTPException(422,'Use the vision endpoint for images')
    try: return ai.interact(context(question),question.question)
    except ProviderError as error: raise HTTPException(503,str(error)) from error


@router.post('/vision')
def vision(question: Question):
    prefixes=('data:image/png;base64,','data:image/jpeg;base64,','data:image/webp;base64,')
    if not question.image or not question.image.startswith(prefixes):
        raise HTTPException(422,'Attach a PNG, JPEG or WebP chart screenshot')
    try:
        raw=base64.b64decode(question.image.split(',',1)[1],validate=True)
        valid=(question.image.startswith(prefixes[0]) and raw.startswith(b'\x89PNG\r\n\x1a\n')) or (question.image.startswith(prefixes[1]) and raw.startswith(b'\xff\xd8\xff')) or (question.image.startswith(prefixes[2]) and raw[:4]==b'RIFF' and raw[8:12]==b'WEBP')
        if not valid or len(raw)>2_000_000: raise ValueError()
    except (ValueError,TypeError): raise HTTPException(422,'Invalid or oversized chart image')
    try: return ai.interact(context(question),question.question,question.image)
    except ProviderError as error: raise HTTPException(503,str(error)) from error


@router.post('/bots')
def start_bot(scope: Scope):
    check_symbol(scope.symbol)
    try: return ai.create_bot(scope.symbol,scope.dataset_id)
    except KeyError as error: raise HTTPException(404,str(error)) from error
    except ValueError as error: raise HTTPException(409,str(error)) from error


@router.get('/bots/latest')
def latest():
    with ai.market.connect() as db: row=db.execute('SELECT id FROM ai_bots ORDER BY created_at DESC LIMIT 1').fetchone()
    return {'bot':ai.bot(row[0]) if row else None}


@router.get('/bots/{identifier}')
def bot(identifier: str):
    try: return ai.bot(identifier)
    except KeyError as error: raise HTTPException(404,str(error)) from error


@router.post('/bots/{identifier}/stop')
def stop(identifier: str):
    try: return ai.stop(identifier)
    except KeyError as error: raise HTTPException(404,str(error)) from error


@router.get('/records')
def records(): return {'records':ai.records()}


async def process_bots():
    # Explicit restart policy: never resume billable/provider activity automatically.
    with ai.market.connect() as db: ids=[r[0] for r in db.execute('SELECT id FROM ai_bots WHERE active=1')]
    for identifier in ids: ai.stop(identifier)
    while True:
        with ai.market.connect() as db: ids=[r[0] for r in db.execute('SELECT id FROM ai_bots WHERE active=1')]
        for identifier in ids:
            try: await asyncio.to_thread(ai.advance,identifier)
            except Exception as error:
                ai.stop(identifier)
                with ai.market.connect() as db: db.execute('UPDATE ai_bots SET error=? WHERE id=?',(f'Bot stopped ({type(error).__name__})',identifier))
        await asyncio.sleep(.15)

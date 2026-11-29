"""Optional Gemini, Groq and Anthropic APIs using standard-library HTTP.

Select LLM_PROVIDER and LLM_MODEL. API keys stay in environment variables.
Free plans have provider/account quotas; the client never switches providers.
"""
import argparse
import json
import math
import os
import re
import threading
import time
import urllib.request
import urllib.error

KEYS={'gemini':'GEMINI_API_KEY','groq':'GROQ_API_KEY','anthropic':'ANTHROPIC_API_KEY'}
_LOCK=threading.Lock()
_LAST={}
DEFAULT_MODEL=None


def configuration():
    provider=os.environ.get('LLM_PROVIDER','').strip().lower()
    if not provider:
        provider=next((p for p,k in KEYS.items() if os.environ.get(k)), 'gemini')
    model=os.environ.get('LLM_MODEL','').strip()
    try:
        interval=float(os.environ.get('LLM_REQUEST_INTERVAL', '13' if provider=='gemini' else '3' if provider=='groq' else '0'))
        valid_interval=math.isfinite(interval) and 0<=interval<=60
    except ValueError:interval=0;valid_interval=False
    valid_model=bool(re.fullmatch(r'[A-Za-z0-9_.\-/]{1,150}',model))
    if provider=='gemini':valid_model=bool(re.fullmatch(r'(?:models/)?[A-Za-z0-9_.-]{1,100}',model))
    return dict(provider=provider,model=model or None,request_interval=interval,
                configured=provider in KEYS and bool(os.environ.get(KEYS.get(provider,''))) and valid_model and valid_interval)


def setup_hint():
    cfg=configuration()
    return 'Set LLM_PROVIDER (gemini, groq or anthropic), '+KEYS.get(cfg['provider'],'the selected provider API key')+' and LLM_MODEL. LLM_REQUEST_INTERVAL must be 0..60 seconds.'


def available():return configuration()['configured']


def ask(system,user,max_tokens=700,timeout=60):
    return ask_result(system,user,max_tokens,timeout).get('text')


def _request(system,user,max_tokens,cfg):
    provider,model=cfg['provider'],cfg['model']
    key=os.environ[KEYS[provider]]
    if provider=='gemini':
        model=model.removeprefix('models/')
        url='https://generativelanguage.googleapis.com/v1beta/models/'+model+':generateContent'
        headers={'x-goog-api-key':key}
        body={'systemInstruction':{'parts':[{'text':system}]},'contents':[{'role':'user','parts':[{'text':user}]}],
              'generationConfig':{'temperature':0,'maxOutputTokens':max_tokens}}
        if 'Return ONLY JSON' in system:body['generationConfig']['responseMimeType']='application/json'
    elif provider=='groq':
        url='https://api.groq.com/openai/v1/chat/completions'
        headers={'Authorization':'Bearer '+key}
        body={'model':model,'temperature':0,'max_tokens':max_tokens,
              'messages':[{'role':'system','content':system},{'role':'user','content':user}]}
        if 'Return ONLY JSON' in system:body['response_format']={'type':'json_object'}
    else:
        url='https://api.anthropic.com/v1/messages'
        headers={'x-api-key':key,'anthropic-version':'2023-06-01'}
        body={'model':model,'temperature':0,'max_tokens':max_tokens,'system':system,
              'messages':[{'role':'user','content':user}]}
    return urllib.request.Request(url,data=json.dumps(body).encode(),method='POST',headers=dict(headers,**{'Content-Type':'application/json'}))


def _decode(data,provider):
    if provider=='gemini':
        candidates=data.get('candidates',[])
        candidate=candidates[0] if candidates else {}
        text=''.join(p.get('text','') for p in candidate.get('content',{}).get('parts',[]) if not p.get('thought')).strip()
        reason=candidate.get('finishReason') or data.get('promptFeedback',{}).get('blockReason')
        blocked=not text and (bool(data.get('promptFeedback',{}).get('blockReason')) or reason in ('SAFETY','RECITATION','PROHIBITED_CONTENT'))
        return text,data.get('modelVersion'),data.get('usageMetadata',{}),reason,blocked
    if provider=='groq':
        choices=data.get('choices',[]);choice=choices[0] if choices else {}
        return (choice.get('message',{}).get('content') or '').strip(),data.get('model'),data.get('usage',{}),choice.get('finish_reason'),False
    return ''.join(p.get('text','') for p in data.get('content',[]) if p.get('type')=='text').strip(),data.get('model'),data.get('usage',{}),data.get('stop_reason'),False


def ask_result(system,user,max_tokens=2400,timeout=45):
    cfg=configuration();base=dict(provider=cfg['provider'],model=cfg['model'])
    if not cfg['configured']:return dict(base,status='not_configured',text=None,error=setup_hint())
    start=time.monotonic()
    # Serial pacing applies to all live requests in this process, including the dashboard.
    with _LOCK:
        delay=cfg['request_interval']-(time.monotonic()-_LAST.get(cfg['provider'],-1e12))
        if delay>0:time.sleep(delay)
        _LAST[cfg['provider']]=time.monotonic()
        try:
            with urllib.request.urlopen(_request(system,user,max_tokens,cfg),timeout=timeout) as response:
                data=json.loads(response.read().decode())
            text,actual_model,usage,reason,blocked=_decode(data,cfg['provider'])
            return dict(base,status='success' if text else 'blocked' if blocked else 'empty_response',text=text or None,
                        model=actual_model or cfg['model'],requested_model=cfg['model'],usage=usage,stop_reason=reason,
                        elapsed_seconds=round(time.monotonic()-start,3))
        except urllib.error.HTTPError as error:
            # Never echo response bodies, URLs or Request objects: they may contain secrets.
            result=dict(base,status='rate_limited' if error.code==429 else 'api_error',text=None,
                        error='HTTP '+str(error.code),http_status=error.code,
                        elapsed_seconds=round(time.monotonic()-start,3))
            retry=error.headers.get('Retry-After') if error.headers else None
            if retry and re.fullmatch(r'\d+(?:\.\d+)?',retry):result['retry_after_seconds']=float(retry)
            return result
        except (urllib.error.URLError,TimeoutError,ValueError,OSError,KeyError,TypeError,AttributeError) as error:
            return dict(base,status='api_error',text=None,error=type(error).__name__,elapsed_seconds=round(time.monotonic()-start,3))


def list_models():
    cfg=configuration();provider=cfg['provider']
    if provider not in KEYS or not os.environ.get(KEYS[provider]):raise ValueError(setup_hint())
    key=os.environ[KEYS[provider]]
    if provider=='gemini':
        url='https://generativelanguage.googleapis.com/v1beta/models?pageSize=1000';headers={'x-goog-api-key':key}
    elif provider=='groq':url='https://api.groq.com/openai/v1/models';headers={'Authorization':'Bearer '+key}
    else:url='https://api.anthropic.com/v1/models';headers={'x-api-key':key,'anthropic-version':'2023-06-01'}
    with urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=20) as response:data=json.load(response)
    entries=data.get('models',[]) if provider=='gemini' else data.get('data',[])
    return [m['name'].removeprefix('models/') if provider=='gemini' else m['id'] for m in entries
            if provider!='gemini' or 'generateContent' in m.get('supportedGenerationMethods',[])]


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--models',action='store_true');args=parser.parse_args()
    if args.models:
        try:print('\n'.join(list_models()))
        except (ValueError,urllib.error.URLError,OSError) as error:parser.exit(1,'Model listing failed: '+type(error).__name__+'. Check key, account access and provider status.\n')
    else:print(json.dumps(configuration(),indent=2))

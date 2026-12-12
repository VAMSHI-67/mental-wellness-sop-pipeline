"""Explicit live preflight + complete synthetic pipeline; never substitutes mock."""
import argparse
from dataclasses import replace
import json
import os
from pathlib import Path
import urllib.request
import urllib.error
from urllib.parse import quote
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from wellness_sop.app import dotenv,read_json,status_exit
from wellness_sop.domain import Settings
from wellness_sop.engine import execute
from wellness_sop.providers import OpenAIProvider
from wellness_sop.anthropic_provider import AnthropicProvider
from wellness_sop.gemini_provider import GeminiProvider
from wellness_sop.checkpoints import atomic_json


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--provider',choices=['openai','anthropic','gemini'],required=True)
    parser.add_argument('--model');parser.add_argument('--out',default='runs/live-check');args=parser.parse_args()
    dotenv('.env')
    name=args.provider.upper();key=os.getenv(name+'_API_KEY');model=args.model or os.getenv(name+'_MODEL')
    report={'provider':args.provider,'generation_verified':False,'review_verified':False,'no_mock_fallback':True}
    try:
        if not key:raise ValueError('Configure '+name+'_API_KEY locally; do not paste secrets in chat')
        url='https://api.anthropic.com/v1/models' if args.provider=='anthropic' else 'https://api.openai.com/v1/models'
        if args.provider=='gemini':
            url='https://generativelanguage.googleapis.com/v1beta/models'
            if model:url+='/'+quote(model.removeprefix('models/'),safe='')
        headers={'x-api-key':key,'anthropic-version':'2023-06-01'} if args.provider=='anthropic' else {'Authorization':'Bearer '+key}
        if args.provider=='gemini':headers={'x-goog-api-key':key}
        with urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=20) as response:models=json.load(response)
        if args.provider=='gemini' and 'name' in models:models={'models':[models]}
        available=({x['name'].removeprefix('models/') for x in models.get('models',[]) if 'generateContent' in x.get('supportedGenerationMethods',[])}
                   if args.provider=='gemini' else {x['id'] for x in models['data']})
        if model and args.provider=='gemini':model=model.removeprefix('models/')
        if not model or model not in available:raise ValueError('Set an accessible '+name+'_MODEL; model discovery succeeded but selected model is unavailable/unset')
        settings=replace(Settings(),provider=args.provider,model=model)
        provider={'anthropic':AnthropicProvider,'openai':OpenAIProvider,'gemini':GeminiProvider}[args.provider](model=model)
        state=execute(read_json('scenarios/college.json'),read_json('sources/evidence.json'),read_json('config/chapters.json'),settings,provider,args.out,versions=read_json('config/source_versions.json'))
        report.update(model=model,generation_verified=all(c.get('draft') is not None for c in state['chapters'].values()),outcome=state['summary']['status'],run_fingerprint=state['fingerprint'])
        report.update(review_verified=state['summary']['status']=='ready_for_human_review',review_score=state['summary']['score'],
                      chapters={cid:{'state':c['state'],'error':c.get('error'),'audit_issues':(c.get('audit') or {}).get('issues',[]),
                                     'attempts':len(c['attempts'])} for cid,c in state['chapters'].items()},
                      semantic_review=state['summary']['semantic_review'],operational_approval=False)
        code=status_exit(state)
    except urllib.error.HTTPError as exc:
        report.update(outcome='authentication_failed' if exc.code in [401,403] else 'http_failure',http_status=exc.code);code=1
    except Exception as exc:
        report.update(outcome='failed',error_type=type(exc).__name__)
        if isinstance(exc,ValueError):report['diagnostic']=str(exc)
        code=1
    atomic_json('samples/live-verification.json',report)
    print(json.dumps(report,indent=2));return code


if __name__=='__main__':raise SystemExit(main())

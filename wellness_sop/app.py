"""Unified CLI. Configuration is resolved once, then hashed into the run contract."""
import argparse
from dataclasses import fields, replace
import json
import os
from pathlib import Path
from .gemini_provider import GeminiProvider
from .anthropic_provider import AnthropicProvider
from .catalog import read_catalog
from .domain import Settings, digest
from .schema import ValidationError
from .providers import MockProvider, OpenAIProvider, ProviderError
from .engine import execute, read_state
from .checkpoints import atomic_json


def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def dotenv(path, required=False):
    source=Path(path)
    if not source.exists():
        if required:raise ValidationError('Explicit .env path not found')
        return
    for line in source.read_text(encoding='utf-8').splitlines():
        line=line.strip()
        if not line or line.startswith('#'):continue
        key,sep,value=line.partition('=')
        if not sep or key.strip() not in ['OPENAI_API_KEY','OPENAI_MODEL','ANTHROPIC_API_KEY','ANTHROPIC_MODEL','GEMINI_API_KEY','GEMINI_MODEL']:
            raise ValidationError('Only supported provider API_KEY and MODEL assignments are allowed in .env')
        value=value.strip()
        if len(value)>=2 and value[0]==value[-1] and value[0] in ['"',"'"]:value=value[1:-1]
        os.environ.setdefault(key.strip(),value)


def status_exit(state):
    status=state['summary']['status']
    return 0 if status in ['ready_for_human_review','generated_unaudited'] else 1 if status=='partial_failure' else 2


def main(argv=None):
    parser=argparse.ArgumentParser(description='Synthetic engineering-college SOP authoring and review')
    parser.add_argument('--mode',choices=['generate','audit','both'],default='both')
    parser.add_argument('--scenario',default='scenarios/college.json')
    parser.add_argument('--catalog',default='sources/evidence.json')
    parser.add_argument('--plan',default='config/chapters.json')
    parser.add_argument('--versions',default='config/source_versions.json')
    parser.add_argument('--config')
    parser.add_argument('--env-file')
    parser.add_argument('--out',default='runs/college')
    parser.add_argument('--resume',action='store_true')
    parser.add_argument('--repair',action='append',default=[])
    parser.add_argument('--batch',help='JSON list of scenario file paths; isolated per-item runs')
    parser.add_argument('--trace',help='Print citation records for a step ID after the run')
    for field in fields(Settings):
        default=getattr(Settings(),field.name)
        parser.add_argument('--'+field.name.replace('_','-'),type=type(default),default=None)
    args=parser.parse_args(argv)
    try:
        dotenv(args.env_file or '.env',required=args.env_file is not None)
        values={}
        if args.config:
            config=read_json(args.config)
            if not isinstance(config,dict) or not set(config)<={f.name for f in fields(Settings)}:
                raise ValidationError('Configuration contains unknown fields')
            values.update(config)
        for field in fields(Settings):
            if getattr(args,field.name) is not None:values[field.name]=getattr(args,field.name)
        settings=Settings(**values).validate()
        if settings.provider=='mock':settings=replace(settings,model='')
        elif not settings.model:
            settings=replace(settings,model=os.getenv(settings.provider.upper()+'_MODEL',''))
        if settings.provider!='mock' and not settings.model:
            raise ValidationError('Set the selected provider MODEL variable or --model; verify model compatibility')
        provider=None
        if args.mode!='audit':
            provider=MockProvider() if settings.provider=='mock' else {'anthropic':AnthropicProvider,'openai':OpenAIProvider,'gemini':GeminiProvider}[settings.provider](model=settings.model,timeout=settings.http_timeout,attempts=settings.http_attempts)
        plan=read_json(args.plan);records=read_catalog(args.catalog);versions=read_json(args.versions)
        paths=read_json(args.batch) if args.batch else [args.scenario]
        if not isinstance(paths,list) or not paths or any(not isinstance(p,str) for p in paths):
            raise ValidationError('Batch must be a nonempty list of scenario paths')
        if args.batch and args.trace:raise ValidationError('--trace is for a single run')
        results=[]
        for i,scenario_path in enumerate(paths):
            destination=Path(args.out)/f'{i:03d}-{digest(scenario_path)[:10]}' if args.batch else Path(args.out)
            try:
                state=execute(read_json(scenario_path),records,plan,settings,provider,destination,
                              mode=args.mode,resume=args.resume or args.mode=='audit',targets=args.repair,versions=versions)
                code=status_exit(state)
                print(f"{state['summary']['status']}: {destination.as_posix()}/sop.md; score={state['summary']['score']}; operational_approval=false")
                if args.trace:
                    matches=[c for ch in state['chapters'].values() if ch.get('audit') for c in ch['audit']['citations'] if c['step_id']==args.trace]
                    if not matches:raise ValidationError('No audited citation for requested step')
                    print(json.dumps(matches,indent=2))
                results.append({'item':i,'scenario_path':scenario_path,'directory':destination.as_posix(),'exit_code':code,'status':state['summary']['status']})
            except (OSError,ValueError,ProviderError,KeyError,TypeError) as exc:
                if not args.batch:raise
                results.append({'item':i,'scenario_path':scenario_path,'exit_code':1,'status':'failed','error':str(exc)})
        if args.batch:
            atomic_json(Path(args.out)/'batch-report.json',results)
        return 1 if any(r['exit_code']==1 for r in results) else 2 if any(r['exit_code']==2 for r in results) else 0
    except (OSError,ValueError,ProviderError,KeyError,TypeError) as exc:
        print('FAILED: '+str(exc));return 1


if __name__=='__main__':raise SystemExit(main())

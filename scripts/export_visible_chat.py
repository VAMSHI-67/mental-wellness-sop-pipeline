"""Export actual user-visible native Codex events, with explicit privacy redactions.

Never exports reasoning/system/developer/runtime internals. This is a snapshot of
actual recorded visible messages and tool events, not a reconstructed transcript.
"""
import argparse
import collections
import hashlib
import json
import os
from pathlib import Path
import re

EMAIL=re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}')
PHONE=re.compile(r'(?<![A-Za-z0-9])(?:\+?91[ -]?)?[6-9][0-9]{9}(?![A-Za-z0-9])')
SECRET=re.compile(r'(?:sk-[A-Za-z0-9_-]{16,}|AIza[A-Za-z0-9_-]{25,})')
LOCAL=re.compile(r'[A-Za-z]:[\\/]+Users[\\/]+[^\r\n\"\']+')


def redact(value,counts):
    if isinstance(value,dict):return {k:redact(v,counts) for k,v in value.items()}
    if isinstance(value,list):return [redact(v,counts) for v in value]
    if not isinstance(value,str):return value
    if any(marker in value for marker in ['Vamshi_Resume_Updated','Vamshi_Maddikunta_AIML_Resume','sidebarPreferences']):
        counts['unrelated_personal_tool_output']+=1
        return '[REDACTED: connected-source output containing unrelated personal resume/sidebar data]'
    for label,pattern in [('email',EMAIL),('phone',PHONE),('credential',SECRET),('local_account_path',LOCAL)]:
        value,n=pattern.subn('['+label.upper()+'_REDACTED]',value);counts[label]+=n
    value,n=re.subn('Vamshi Maddikunta','[CANDIDATE_NAME_REDACTED]',value,flags=re.I);counts['candidate_name']+=n
    return value


def visible_records(records):
    for record in records:
        if record.get('type')!='response_item':continue
        payload=record.get('payload',{});kind=payload.get('type')
        if kind=='message':
            if payload.get('role') not in ['user','assistant']:continue
            if payload.get('channel') in ['analysis','justify','confidence']:continue
        elif kind not in ['function_call','function_call_output','custom_tool_call','custom_tool_call_output']:continue
        yield {'timestamp':record.get('timestamp'),'type':'response_item','payload':payload}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',required=True)
    parser.add_argument('--out',required=True)
    args=parser.parse_args()
    source=Path(args.source);raw=source.read_bytes()
    records=[json.loads(line) for line in raw.decode('utf-8').splitlines()]
    counts=collections.Counter();exported=[redact(r,counts) for r in visible_records(records)]
    text=''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in exported)
    for name in ['OPENAI_API_KEY','ANTHROPIC_API_KEY','GITHUB_TOKEN','GH_TOKEN','GEMINI_API_KEY']:
        secret=os.getenv(name)
        if secret and secret in text:raise SystemExit('Unredacted environment credential detected; export stopped')
    out=Path(args.out);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(text,encoding='utf-8',newline='\n')
    model_ids=sorted({r['payload']['model'] for r in records if r.get('type')=='turn_context' and isinstance(r.get('payload',{}).get('model'),str)})
    metadata={'kind':'actual native user-visible conversation/tool-event export with redactions',
              'source_sha256':hashlib.sha256(raw).hexdigest(),'export_sha256':hashlib.sha256(text.encode()).hexdigest(),
              'snapshot_cutoff':records[-1].get('timestamp'),'visible_events':len(exported),'recorded_model_ids':model_ids,
              'redactions':dict(counts),'excluded':'non-user-visible runtime records, reasoning, system/developer content',
              'completeness':'all recorded visible response items available at cutoff; later messages are not included'}
    out.with_suffix('.metadata.json').write_text(json.dumps(metadata,indent=2)+'\n',encoding='utf-8')
    print('Exported',len(exported),'actual visible events; privacy redactions recorded. Review before publishing.')


if __name__=='__main__':main()

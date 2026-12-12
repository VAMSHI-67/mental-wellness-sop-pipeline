"""Exercise the public lifecycle from a fresh source copy and isolated venv."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import venv

ROOT=Path(__file__).resolve().parents[1]


def main():
    clean=Path(tempfile.mkdtemp(prefix='sop-engineering-clean-'))
    for name in ['wellness_sop','tests','config','scenarios','sources','scripts']:
        shutil.copytree(ROOT/name,clean/name,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    for name in ['requirements.txt','.env.example','README.md','pyproject.toml']:
        shutil.copy2(ROOT/name,clean/name)
    venv.EnvBuilder(with_pip=True).create(clean/'.venv')
    python=clean/'.venv'/('Scripts/python.exe' if sys.platform=='win32' else 'bin/python')
    shutil.copy2(clean/'.env.example',clean/'.env')
    cases=[
        (['-m','pip','install','--no-index','-r','requirements.txt'],0),
        (['-m','unittest','discover','-s','tests','-v'],0),
        (['-m','wellness_sop.app','--provider','mock','--mode','both','--out','runs/demo'],0),
        (['-m','wellness_sop.app','--mode','audit','--out','runs/demo','--trace','C02-S2'],0),
        (['-m','wellness_sop.app','--resume','--out','runs/demo'],0),
        (['-m','wellness_sop.app','--mode','generate','--out','runs/staged'],0),
        (['-m','wellness_sop.app','--mode','audit','--out','runs/staged'],0),
        (['-m','wellness_sop.app','--resume','--repair','C06','--out','runs/staged'],0),
        (['-m','wellness_sop.app','--scenario','scenarios/college_policy_gap.json','--out','runs/policy-gap'],2),
        (['-m','wellness_sop.app','--batch','scenarios/batch.json','--out','runs/batch'],2),
        (['-m','wellness_sop.catalog','--manifest','sources/evidence.json','--out','runs/index-v1.json'],0),
        (['-m','wellness_sop.app','--catalog','runs/index-v1.json','--out','runs/from-index'],0),
    ]
    results=[]
    for args,expected in cases:
        observed=subprocess.run([str(python),*args],cwd=clean,text=True,capture_output=True)
        def redact(value):
            for prefix in [str(Path(tempfile.gettempdir())),Path(tempfile.gettempdir()).as_posix()]:
                value=value.replace(prefix,'<TEMP>')
            return value
        result={'command':'python '+' '.join(args),'expected_exit':expected,'actual_exit':observed.returncode,
                'stdout':redact(observed.stdout),'stderr':redact(observed.stderr)}
        results.append(result)
        if observed.returncode!=expected:
            print(result);raise SystemExit('Clean verification failed')
        print(f"PASS exit {expected}: {result['command']}")
    destination=ROOT/'samples'/'engineering'
    destination.mkdir(parents=True,exist_ok=True)
    for name in ['demo','policy-gap','staged']:
        shutil.copytree(clean/'runs'/name,destination/name,dirs_exist_ok=True)
    (ROOT/'samples'/'engineering-verification.json').write_text(json.dumps({'python':sys.version.split()[0],
        'method':'new copy + fresh venv + offline empty-requirements install + real subprocesses',
        'privacy':'Temporary account paths explicitly redacted','results':results},indent=2)+'\n',encoding='utf-8')
    print('Engineering lifecycle verified; actual results and representative artifacts saved.')


if __name__=='__main__':main()

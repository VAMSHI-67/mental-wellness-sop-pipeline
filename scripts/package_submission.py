"""Reproducible local review package tied to an actual clean Git commit."""
import hashlib
import argparse
import json
from pathlib import Path
import re
import subprocess
import zipfile

ROOT=Path(__file__).resolve().parents[1]
SECRET=re.compile(rb'(?:sk-[A-Za-z0-9_-]{16,}|AIza[A-Za-z0-9_-]{25,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)')


def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT,text=True).strip()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--commit',default='HEAD',help='Existing fetched Git commit to package exactly')
    args=parser.parse_args()
    commit=git('rev-parse',args.commit+'^{commit}')
    if git('status','--porcelain','--untracked-files=all'):
        raise SystemExit('Commit the reviewed project first; release ZIP requires a clean worktree')
    files=[ROOT/name for name in git('ls-tree','-r','--name-only',commit).splitlines()]
    contents={}
    for path in files:
        if path.is_symlink():raise SystemExit('Release paths must be regular files')
        data=subprocess.check_output(['git','show',commit+':'+path.relative_to(ROOT).as_posix()],cwd=ROOT)
        if SECRET.search(data):raise SystemExit('Potential credential found; inspect before packaging: '+path.relative_to(ROOT).as_posix())
        contents[path.relative_to(ROOT).as_posix()]=data
    contents['COMMIT.txt']=(commit+'\n').encode()
    contents['SHA256SUMS.json']=(json.dumps({name:hashlib.sha256(data).hexdigest() for name,data in sorted(contents.items())},indent=2)+'\n').encode()
    target=ROOT/'dist'/'assessment-review.zip';target.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(target,'w') as archive:
        for name,data in sorted(contents.items()):
            info=zipfile.ZipInfo(name,(2026,12,11,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
            archive.writestr(info,data)
    print('Built dist/assessment-review.zip; commit '+commit)
    print('SHA256 '+hashlib.sha256(target.read_bytes()).hexdigest())
    print('Local review only. Actual chat exports/links and external publishing remain separate.')


if __name__=='__main__':main()

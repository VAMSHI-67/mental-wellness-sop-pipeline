"""Publish reviewed committed artifacts after explicit user authorization and gh sign-in."""
import argparse
import json
from pathlib import Path
import subprocess
import zipfile

ROOT=Path(__file__).resolve().parents[1]


def command(*args):
    return subprocess.check_output(list(args),cwd=ROOT,text=True).strip()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo',required=True,help='owner/repository')
    parser.add_argument('--tag',default='v2.3.0')
    args=parser.parse_args()
    subprocess.run(['gh','auth','status'],cwd=ROOT,check=True)
    if command('git','status','--porcelain'):raise SystemExit('Commit reviewed files before publishing')
    commit=command('git','rev-parse','HEAD')
    with zipfile.ZipFile(ROOT/'dist/assessment-review.zip') as archive:
        if archive.read('COMMIT.txt').decode().strip()!=commit:raise SystemExit('Rebuild ZIP for current commit')
    if 'origin' not in command('git','remote').splitlines():
        subprocess.run(['gh','repo','create',args.repo,'--public','--source',str(ROOT),'--remote','origin','--push'],cwd=ROOT,check=True)
    else:
        url=command('git','remote','get-url','origin')
        if args.repo not in url:raise SystemExit('Existing origin does not match selected repository')
        subprocess.run(['git','push','origin','HEAD'],cwd=ROOT,check=True)
    subprocess.run(['gh','release','create',args.tag,str(ROOT/'dist/assessment-review.zip'),str(ROOT/'dist/assessment-demo.mp4'),
                    '--repo',args.repo,'--target',commit,'--title','Synthetic SOP authoring prototype '+args.tag,
                    '--notes-file',str(ROOT/'docs/release_notes.md')],cwd=ROOT,check=True)
    release=json.loads(command('gh','release','view',args.tag,'--repo',args.repo,'--json','url,assets'))
    repository=json.loads(command('gh','repo','view',args.repo,'--json','url'))
    links={'repository':repository['url'],'release':release['url'],'source_commit':commit,
           'assets':{a['name']:a['url'] for a in release['assets']}}
    (ROOT/'dist/submission-links.json').write_text(json.dumps(links,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(links,indent=2))


if __name__=='__main__':main()

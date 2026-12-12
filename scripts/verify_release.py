"""Verify ZIP provenance/integrity and execute it in a new extraction/venv."""
import hashlib
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import venv
import zipfile

ROOT=Path(__file__).resolve().parents[1]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--commit',default='HEAD',help='Git commit expected inside the source ZIP')
    args=parser.parse_args()
    target=ROOT/'dist'/'assessment-review.zip'
    extracted=Path(tempfile.mkdtemp(prefix='sop-release-check-'))
    with zipfile.ZipFile(target) as archive:
        if archive.testzip() is not None:raise SystemExit('ZIP CRC failure')
        manifest=json.loads(archive.read('SHA256SUMS.json'))
        assert set(archive.namelist())==set(manifest)|{'SHA256SUMS.json'}
        for name,expected in manifest.items():
            assert (extracted/name).resolve().is_relative_to(extracted.resolve())
            assert hashlib.sha256(archive.read(name)).hexdigest()==expected,name
        archive.extractall(extracted)
    commit=(extracted/'COMMIT.txt').read_text().strip()
    expected=subprocess.check_output(['git','rev-parse',args.commit+'^{commit}'],cwd=ROOT,text=True).strip()
    assert commit==expected
    venv.EnvBuilder(with_pip=True).create(extracted/'.venv')
    python=extracted/'.venv'/('Scripts/python.exe' if sys.platform=='win32' else 'bin/python')
    cases=[(['-m','pip','install','--no-index','-r','requirements.txt'],0),
           (['-m','unittest','discover','-s','tests','-v'],0),
           (['-m','wellness_sop.app','--out','runs/release-demo'],0),
           (['-m','wellness_sop.app','--mode','audit','--out','runs/release-demo'],0)]
    results=[]
    for args,code in cases:
        observed=subprocess.run([str(python),*args],cwd=extracted,text=True,capture_output=True)
        if observed.returncode!=code:raise SystemExit(observed.stdout+observed.stderr)
        results.append({'command':'python '+' '.join(args),'expected_exit':code,'actual_exit':observed.returncode})
    output={'source_commit':commit,'zip_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),
            'manifest_valid':True,'checks':results}
    (ROOT/'dist'/'release-verification.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')
    print('Extracted ZIP, commit identity, complete hash manifest, isolated venv, tests, demo and audit: PASS')


if __name__=='__main__':main()

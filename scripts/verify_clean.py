"""Exercise documented commands in a new isolated source copy."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def main():
    clean = Path(tempfile.mkdtemp(prefix='wellness-sop-verification-'))
    for name in ['wellness_sop', 'tests', 'sources', 'scenarios', 'scripts']:
        shutil.copytree(ROOT / name, clean / name, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    for name in ['README.md', 'pyproject.toml']:
        shutil.copy2(ROOT / name, clean / name)
    cases = [
        (['-m', 'wellness_sop.cli', '--provider', 'mock', '--out', 'runs/demo'], 0),
        (['-m', 'unittest', 'discover', '-s', 'tests', '-v'], 0),
        (['-m', 'wellness_sop.cli', '--scenario', 'scenarios/policy-review.json', '--out', 'runs/policy-review'], 2),
        (['-m', 'wellness_sop.cli', '--scenario', 'scenarios/missing-evidence.json', '--out', 'runs/missing-evidence'], 2),
        (['-m', 'wellness_sop.audit', 'runs/demo', '--claim', 'claim-6'], 0),
    ]
    results = []
    for args, expected in cases:
        completed = subprocess.run([sys.executable, *args], cwd=clean, text=True, capture_output=True)
        # Do not expose local account identifiers in distributed verification logs.
        stdout = completed.stdout
        stderr = completed.stderr
        import re
        stdout = re.sub(r'C:\\Users\\[^\r\n]+?\\out/sop\.md', '<temporary-output>/sop.md', stdout)
        results.append({'command': 'python ' + ' '.join(args), 'expected_exit': expected,
                        'actual_exit': completed.returncode, 'stdout': stdout, 'stderr': stderr})
        if completed.returncode != expected:
            print(completed.stdout, completed.stderr)
            raise SystemExit(f'Failed clean-copy command: {args}; exit {completed.returncode}')
        print(f'PASS ({expected}): python ' + ' '.join(args))
    for source, target in [('demo', 'representative'), ('policy-review', 'policy-review'), ('missing-evidence', 'missing-evidence')]:
        destination = ROOT / 'samples' / target
        destination.mkdir(parents=True, exist_ok=True)
        for file in (clean / 'runs' / source).iterdir():
            shutil.copy2(file, destination / file.name)
    record = {'python': sys.version.split()[0], 'method': 'new isolated copy, no installation, real subprocess commands',
              'redactions': 'temporary account path replaced where printed by CLI tests', 'results': results}
    (ROOT / 'samples' / 'clean-copy-verification.json').write_text(json.dumps(record, indent=2)+'\n', encoding='utf-8')
    print('Clean-copy verification passed. Representative outputs and verification record saved.')


if __name__ == '__main__':
    main()

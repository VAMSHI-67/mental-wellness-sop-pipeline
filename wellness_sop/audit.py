"""Offline artifact consistency check and a short claim tracing command."""
import argparse
import json
from pathlib import Path

from .pipeline import run
from .schema import ValidationError


def inspect_run(directory):
    path = Path(directory)
    report = json.loads((path / 'report.json').read_text(encoding='utf-8'))

    class Replay:
        def generate(self, stage, payload):
            return report['selection'] if stage == 'select' else report['draft']

    checked = run(report['scenario'], report['catalog_snapshot'], Replay())
    for key in ['input_sha256', 'status', 'operational_approval', 'review', 'citations', 'findings']:
        if checked[key] != report[key]:
            raise ValidationError(f'Report consistency failure: {key}')
    for filename, key in [('review.json', 'review'), ('citations.json', 'citations')]:
        if json.loads((path / filename).read_text(encoding='utf-8')) != report[key]:
            raise ValidationError(f'Artifact disagrees with report: {filename}')
    sop = (path / 'sop.md').read_text(encoding='utf-8')
    for chapter in report['draft']['chapters']:
        if '## ' + chapter['title'] not in sop:
            raise ValidationError('SOP chapter missing')
        for claim in chapter['claims']:
            if f"**{claim['id']}**: {claim['text']}" not in sop:
                raise ValidationError(f"SOP claim missing/changed: {claim['id']}")
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description='Offline report consistency and claim tracing; not authenticity or semantic verification')
    parser.add_argument('directory')
    parser.add_argument('--claim')
    args = parser.parse_args(argv)
    try:
        report = inspect_run(args.directory)
        print(f"CONSISTENT: {report['status']}; operational approval: false")
        if args.claim:
            matches = [c for c in report['citations'] if c['claim_id'] == args.claim]
            if not matches:
                raise ValidationError('Claim ID not found among cited claims')
            for citation in matches:
                source = citation['source']
                print(f"{citation['claim_id']}: {citation['claim']}")
                print(f"Evidence: {source['id']} / {citation['locator']}")
                print(f"Source: {source['title']} | {source['issuing_body']} | {source['version']}")
                print(f"URL/path: {source['url']}")
                print('Semantic support and local applicability: human review required')
        return 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f'AUDIT FAILED: {exc}')
        return 1


if __name__ == '__main__':
    raise SystemExit(main())

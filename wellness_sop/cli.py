import argparse
import json
from pathlib import Path

from .pipeline import run, write_result, canonical
from .providers import MockProvider, OpenAIProvider, ProviderError
from .schema import ValidationError


def main(argv=None):
    parser = argparse.ArgumentParser(description='Synthetic SOP authoring; never operational approval')
    parser.add_argument('--provider', choices=['mock', 'openai'], default='mock')
    parser.add_argument('--scenario', default='scenarios/demo.json')
    parser.add_argument('--catalog', default='sources/curated_catalog.json')
    parser.add_argument('--out', default='runs/demo')
    parser.add_argument('--max-revisions', type=int, choices=range(3), default=0)
    args = parser.parse_args(argv)
    try:
        if Path(args.out).exists():
            raise ValueError('Output path exists; choose a new --out directory (no overwrite)')
        scenario = json.loads(Path(args.scenario).read_text(encoding='utf-8'))
        catalog = json.loads(Path(args.catalog).read_text(encoding='utf-8'))
        provider = MockProvider() if args.provider == 'mock' else OpenAIProvider()
        result = run(scenario, catalog, provider, max_revisions=args.max_revisions)
        write_result(result, args.out)
        print(f"{result['status']}: {args.out}/sop.md; structural score {result['review']['total']}/100")
        return 2 if result['status'] == 'human_review_required' else 0
    except (OSError, ValueError, ProviderError) as exc:
        # No provider body or credential is included in application diagnostics.
        print(f'FAILED: {exc}')
        return 1


if __name__ == '__main__':
    raise SystemExit(main())

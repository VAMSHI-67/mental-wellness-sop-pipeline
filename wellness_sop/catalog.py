"""Versioned section-manifest ingestion and offline index serialization."""
import argparse
import json
from pathlib import Path
from collections import defaultdict
from .domain import digest
from .retrieval import ingest, tokens
from .schema import ValidationError
from .checkpoints import atomic_json


def build_index(records):
    ingest(records)
    postings=defaultdict(list)
    for record in records:
        for word in sorted(set(tokens(record['text']+' '+record['title']))):
            postings[word].append(record['id'])
    data={'index_version':1,'records':records,'postings':dict(postings)}
    return dict(data,sha256=digest(data))


def read_catalog(path):
    value=json.loads(Path(path).read_text(encoding='utf-8'))
    if isinstance(value,list):return ingest(value)
    if not isinstance(value,dict) or set(value)!={'index_version','records','postings','sha256'}:
        raise ValidationError('Invalid evidence index schema')
    expected=build_index(value['records'])
    if value!=expected:raise ValidationError('Evidence index checksum/content mismatch')
    return value['records']


def main(argv=None):
    parser=argparse.ArgumentParser(description='Ingest human-curated section records into a checksummed offline index')
    parser.add_argument('--manifest',default='sources/evidence.json')
    parser.add_argument('--out',required=True)
    args=parser.parse_args(argv)
    try:
        if Path(args.out).exists():raise ValidationError('Index output already exists; use a new versioned path')
        index=build_index(read_catalog(args.manifest));atomic_json(args.out,index)
        print(f"Indexed {len(index['records'])} provenance-preserving sections; checksum={index['sha256']}")
        return 0
    except (OSError,ValueError,KeyError,TypeError) as exc:
        print('INGEST FAILED: '+str(exc));return 1


if __name__=='__main__':raise SystemExit(main())

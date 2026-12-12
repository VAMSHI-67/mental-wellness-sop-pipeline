"""Deterministic lexical/character hybrid search with fail-closed policy filters."""
import math
import re
from collections import Counter
from datetime import date
from urllib.parse import urlparse
from .domain import digest
from .schema import ValidationError, obj, text, strings

CORPORA = {'legal','public_health','institutional','templates'}
INJECTION = re.compile(r'(?i)(ignore (?:all |previous |prior )*instructions|system\s*:|developer\s*:|reveal.*(?:secret|key)|override.*(?:rules|policy)|<\|(?:im_start|system))')


def tokens(value):
    return re.findall(r'[a-z0-9]+', value.lower())


def grams(value):
    value = ' '.join(tokens(value))
    return {value[i:i+3] for i in range(max(0, len(value)-2))}


def ingest(records):
    if not isinstance(records, list):
        raise ValidationError('Evidence manifest must be a list')
    seen = set()
    for record in records:
        obj(record, ['id','source_id','title','issuer','version','issued','url','locator','corpus','jurisdiction','chapter_ids','text','approved','synthetic','superseded','valid_until','policy_key','sha256'], 'evidence record')
        for key in ['id','source_id','title','issuer','version','url','locator','corpus','jurisdiction','text','policy_key','sha256']:
            text(record[key],key)
        if record['id'] in seen:
            raise ValidationError('Duplicate chunk ID')
        seen.add(record['id'])
        strings(record['chapter_ids'],'chapter_ids')
        if record['corpus'] not in CORPORA:
            raise ValidationError('Unknown corpus')
        for key in ['approved','synthetic','superseded']:
            if type(record[key]) is not bool:
                raise ValidationError(f'{key}: expected boolean')
        if record['issued'] is not None:date.fromisoformat(record['issued'])
        if record['valid_until'] is not None:
            date.fromisoformat(record['valid_until'])
        if record['sha256'] != digest(record['text']):
            raise ValidationError(f"Evidence checksum mismatch: {record['id']}")
        if not record['synthetic'] and urlparse(record['url']).scheme != 'https':
            raise ValidationError('Primary sources require HTTPS provenance')
    return records


class SearchIndex:
    """Built once per run; deterministic lexical postings plus character features."""
    def __init__(self, records):
        self.records=records
        self.counts={r['id']:Counter(tokens(r['text']+' '+r['title'])) for r in records}
        self.trigrams={r['id']:grams(r['text']+' '+r['title']) for r in records}


def retrieve(plan, records, scenario, settings, expected_versions=None):
    index=records if isinstance(records,SearchIndex) else SearchIndex(records)
    records=index.records
    as_of = date.fromisoformat(scenario['as_of'])
    candidates, exclusions, issues = [], [], []
    for rec in records:
        if plan['id'] not in rec['chapter_ids'] or rec['corpus'] not in plan['corpora']:
            continue
        reason = None
        if not rec['approved']: reason = 'unapproved'
        elif not (rec['jurisdiction'] in [scenario['jurisdiction'],'international'] or scenario['jurisdiction'].startswith(rec['jurisdiction']+'-')): reason = 'out_of_jurisdiction'
        elif rec['corpus'] == 'legal' and not (rec['jurisdiction']==scenario['jurisdiction'] or scenario['jurisdiction'].startswith(rec['jurisdiction']+'-')): reason = 'legal_scope_mismatch'
        elif rec['synthetic'] and scenario['jurisdiction'] != 'EXERCISE': reason = 'fictional_authority'
        elif rec['superseded']: reason = 'superseded'
        elif rec['issued'] and date.fromisoformat(rec['issued']) > as_of: reason = 'future_source'
        elif rec['valid_until'] and date.fromisoformat(rec['valid_until']) < as_of: reason = 'expired'
        elif INJECTION.search(' '.join(rec[k] for k in ['text','title','locator','issuer'])): reason = 'instruction_like_text'
        elif expected_versions and expected_versions.get(rec['source_id'], rec['version']) != rec['version']: reason = 'static_version_conflict'
        if reason:
            exclusions.append({'chunk_id':rec['id'],'reason':reason})
            if reason in ['instruction_like_text','static_version_conflict']:
                issues.append(f"{reason}: {rec['id']}")
        else:
            candidates.append(rec)
    groups = {}
    for rec in candidates:
        groups.setdefault((rec['policy_key'],rec['jurisdiction']),[]).append(rec)
    conflict_ids = set()
    for group in groups.values():
        if len({r['sha256'] for r in group}) > 1:
            conflict_ids.update(r['id'] for r in group)
            issues.append('conflicting_active_sources: '+','.join(sorted(r['id'] for r in group)))
    candidates = [r for r in candidates if r['id'] not in conflict_ids]
    query = plan['query']
    q = set(tokens(query)); qg = grams(query)
    counts = [index.counts[r['id']] for r in candidates]
    df = Counter(word for count in counts for word in count)
    ranked = []
    for rec,count in zip(candidates,counts):
        # Saturated TF-IDF lexical score + character trigrams, then exact-query rerank.
        weights = {w: math.log(1+(len(candidates)+1)/(df[w]+1)) for w in q}
        lexical = sum(weights[w]*min(count[w],2)/2 for w in q if w in count) / (sum(weights.values()) or 1)
        rg = index.trigrams[rec['id']]
        char = len(qg & rg)/(len(qg) or 1)
        overlap = len(q & set(count))/(len(q) or 1)
        score = round(min(1,0.55*lexical+0.25*char+0.20*overlap),6)
        if score >= settings.min_score:
            ranked.append({'chunk_id':rec['id'],'score':score,'record':rec})
    ranked.sort(key=lambda hit:(-hit['score'],hit['chunk_id']))
    hits = ranked[:settings.top_k]
    if not hits:
        issues.append('no_adequate_evidence')
    return {'query':query,'algorithm':'tfidf_trigram_rerank_v1','top_k':settings.top_k,
            'hits':hits,'exclusions':exclusions,'issues':sorted(set(issues))}

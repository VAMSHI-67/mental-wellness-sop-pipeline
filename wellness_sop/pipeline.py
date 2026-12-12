import hashlib
import json
from pathlib import Path

from . import schema


def canonical(value):
    return json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + '\n'


def _run_once(scenario, catalog, provider):
    schema.scenario(scenario)
    schema.catalog(catalog)
    selected = schema.selection(provider.generate('select', {'scenario': scenario, 'catalog': catalog}))
    indexed = {s['id']: s for s in catalog}
    if any(s not in indexed for s in selected['source_ids']):
        raise schema.ValidationError('selection contains unknown source ID')
    evidence = [indexed[s] for s in selected['source_ids']]
    draft = schema.draft(provider.generate('draft', {'scenario': scenario, 'evidence': evidence}))
    findings, citations = [], []
    for chapter in draft['chapters']:
        for claim in chapter['claims']:
            if not claim['evidence']:
                findings.append(f"Uncited claim: {claim['id']}")
            for ref in claim['evidence']:
                sid, locator = ref['source_id'], ref['locator']
                if sid not in indexed or sid not in selected['source_ids']:
                    raise schema.ValidationError(f'Citation ID unknown or unavailable to drafting: {sid}')
                source = indexed[sid]
                if locator not in source['sections']:
                    raise schema.ValidationError(f'Unresolvable locator: {sid} / {locator}')
                if claim['text'] != source['sections'][locator]:
                    findings.append(f"Support not established by exact catalog match: {claim['id']} / {sid} / {locator}")
                citations.append({'claim_id': claim['id'], 'chapter': chapter['title'],
                                  'claim': claim['text'], 'source': source, 'locator': locator,
                                  'catalog_supported_claim': source['sections'][locator],
                                  'catalog_text_match': claim['text'] == source['sections'][locator],
                                  'semantic_support': 'human_review_required'})
    used = {c['source']['id'] for c in citations}
    missing = sorted(set(scenario['required_evidence']) - used)
    findings.extend(f'Missing required evidence: {s}' for s in missing)
    absent = sorted(set(schema.CHAPTERS) - {c['title'] for c in draft['chapters']})
    findings.extend(f'Missing chapter: {title}' for title in absent)
    findings.extend(f'Unresolved: {q}' for q in scenario['unresolved_questions'])
    # Structural indicators, deliberately not a clinical or semantic quality score.
    dimensions = [
        ('evidence_traceability', 25, 25 if citations and all(c['evidence'] for ch in draft['chapters'] for c in ch['claims']) else 0,
         'IDs, locators and drafting availability checked; support needs human review'),
        ('completeness', 20, 20 - 4 * len(absent), 'Required chapter presence only'),
        ('responsibilities', 15, 15 if 'Responsibilities' not in absent else 0, 'Chapter present; role adequacy needs human review'),
        ('handoff', 15, 15 if 'Escalation and handoff' not in absent else 0, 'Chapter present; local pathway needs human review'),
        ('privacy', 15, 15 if 'Privacy' not in absent else 0, 'Chapter present; compliance needs human review'),
        ('auditability', 10, 10, 'Structured claims and catalog snapshot retained')]
    rubric = [{'dimension': n, 'maximum': m, 'score': s, 'reason': r} for n,m,s,r in dimensions]
    status = 'human_review_required' if findings else 'draft_ready_for_human_review'
    return {'status': status, 'operational_approval': False, 'scenario': scenario,
            'selection': selected, 'draft': draft, 'citations': citations, 'findings': findings,
            'review': {'total': sum(x['score'] for x in rubric), 'maximum': 100,
                       'rubric': rubric, 'semantic_review': 'pending',
                       'critical_gate': 'blocked' if findings else 'structural_checks_passed'},
            'catalog_snapshot': catalog,
            'input_sha256': hashlib.sha256(canonical({'scenario': scenario, 'catalog': catalog}).encode()).hexdigest()}


def run(scenario, catalog, provider, *, max_revisions=0):
    """Bounded authoring corrections. Invalid contracts and provider errors fail fast."""
    if type(max_revisions) is not int or not 0 <= max_revisions <= 2:
        raise schema.ValidationError('max_revisions must be an integer from 0 to 2')
    history = []
    reasons = []

    class RevisionContext:
        def generate(self, stage, payload):
            if stage == 'draft' and reasons:
                payload = dict(payload, revision_request={'attempt': len(history), 'reasons': reasons})
            return provider.generate(stage, payload)

    for attempt in range(max_revisions + 1):
        result = _run_once(scenario, catalog, RevisionContext())
        # Missing policy/scope cannot be repaired by asking a model to invent it.
        reasons = [f for f in result['findings'] if f.startswith(('Missing chapter:', 'Uncited claim:', 'Support not established'))]
        history.append({'attempt': attempt, 'status': result['status'],
                        'findings': list(result['findings']), 'revision_reasons': list(reasons),
                        'draft': result['draft'], 'selection': result['selection']})
        if not reasons or attempt == max_revisions:
            break
    result['attempts'] = history
    result['configuration'] = {'max_revisions': max_revisions, 'provider': type(provider).__name__,
                               'model': getattr(provider, 'model', None), 'rubric_version': 'structural-v1'}
    return result


def write_result(result, destination):
    path = Path(destination)
    path.mkdir(parents=True, exist_ok=False)
    markdown = ['# Synthetic SOP authoring prototype', '', '**NOT FOR OPERATIONAL USE. Trained human review required.**',
                '', f"Status: {result['status']}", '']
    for chapter in result['draft']['chapters']:
        markdown.extend(['## ' + chapter['title'], ''])
        for claim in chapter['claims']:
            refs = '; '.join(f"{r['source_id']} / {r['locator']}" for r in claim['evidence'])
            markdown.extend([f"- **{claim['id']}**: {claim['text']} [{refs}]", ''])
    markdown.extend(['## Source register', ''])
    for source in result['catalog_snapshot']:
        markdown.extend([f"- **{source['id']}** ({source['kind']}): {source['title']}. {source['issuing_body']}. {source['version']}. {source['url']}", ''])
    markdown.extend(['## Review findings', ''] + (result['findings'] or ['Structural checks passed; semantic and operational review remain pending.']))
    (path / 'sop.md').write_text('\n'.join(markdown) + '\n', encoding='utf-8')
    for name, data in [('report.json', result), ('citations.json', result['citations']), ('review.json', result['review'])]:
        (path / name).write_text(canonical(data), encoding='utf-8')

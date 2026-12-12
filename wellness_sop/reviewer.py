"""Auditable rule-based review. Scores cannot override hard gates."""
from .domain import PLACEHOLDER, canonical, validate_chapter

PARAMETERS = [
 ('evidence_coverage',15,'All steps cite available evidence'),
 ('support_alignment',15,'Actions exactly match curated support text; entailment remains human'),
 ('required_contents',10,'Exactly one step mapped to each planned content item'),
 ('objective',5,'Output objective matches approved plan'),
 ('responsibilities',10,'Every step has a non-placeholder owner'),
 ('handoff',10,'Every step has a non-placeholder handoff'),
 ('privacy',10,'Canonical privacy rule retained without contradiction'),
 ('auditability',10,'Every step names a non-placeholder record'),
 ('canonical_consistency',10,'Required facts match canonical scenario'),
 ('clarity',5,'Actions bounded to 20..1200 characters; no unresolved placeholders'),
]


def audit_chapter(draft, plan, retrieval, scenario):
    validate_chapter(draft,plan)
    issues=list(retrieval['issues'])
    available={h['chunk_id']:h['record'] for h in retrieval['hits']}
    citations=[]
    cited=True; support=True
    for step in draft['steps']:
        if not step['evidence']:
            cited=False;issues.append('missing_evidence: '+step['id'])
        supported=False
        for evidence_id in step['evidence']:
            if evidence_id not in available:
                cited=False;issues.append('unavailable_citation: '+evidence_id);continue
            record=available[evidence_id]
            match=step['action']==record['text']
            supported = supported or match
            if not match:issues.append('citation_support_not_established: '+evidence_id)
            citations.append({'step_id':step['id'],'chunk_id':evidence_id,'locator':record['locator'],
                              'source_id':record['source_id'],'title':record['title'],'issuer':record['issuer'],
                              'version':record['version'],'issued':record['issued'],'url':record['url'],
                              'corpus':record['corpus'],'synthetic':record['synthetic'],
                              'text_match':match,'semantic_support':'human_review_required'})
        if not supported:
            support=False;issues.append('unsupported_action: '+step['id'])
    facts=draft['facts']; canonical_facts=scenario['facts']
    consistent=all(facts.get(k)==canonical_facts.get(k) for k in plan['required_facts'])
    for key,val in facts.items():
        if key not in canonical_facts or val != canonical_facts[key]:
            consistent=False;issues.append('canonical_fact_conflict: '+key)
    if not all(k in facts for k in plan['required_facts']):
        issues.append('missing_required_fact')
    if PLACEHOLDER.search(canonical(draft)):
        issues.append('unresolved_placeholder')
    owners=all(s['owner']==canonical_facts['author_role'] for s in draft['steps'])
    handoffs=all(s['handoff']==canonical_facts['review_role'] for s in draft['steps'])
    if not owners:issues.append('accountable_role_conflict')
    if not handoffs:issues.append('handoff_role_conflict')
    coverage=(len(draft['steps'])==len(plan['contents']) and {s['content'] for s in draft['steps']}==set(plan['contents']))
    objective=draft['objective']==plan['objective']
    if not coverage:issues.append('incomplete_chapter')
    if not objective:issues.append('objective_drift')
    def populated(key):
        return all(not PLACEHOLDER.search(step[key]) for step in draft['steps'])
    checks={'evidence_coverage':cited,'support_alignment':support,'required_contents':coverage,
            'objective':objective,'responsibilities':owners and populated('owner'),'handoff':handoffs and populated('handoff'),
            'privacy':facts.get('data_class')==canonical_facts.get('data_class')=='synthetic_only',
            'auditability':populated('record'),'canonical_consistency':consistent,
            'clarity':all(20<=len(s['action'])<=1200 for s in draft['steps']) and not PLACEHOLDER.search(canonical(draft))}
    rubric=[{'parameter':name,'weight':weight,'score':weight if checks[name] else 0,
             'anchor':'met' if checks[name] else 'not_met','reason':reason} for name,weight,reason in PARAMETERS]
    return {'issues':sorted(set(issues)),'rubric':rubric,'score':sum(p['score'] for p in rubric),
            'citations':citations,'semantic_review':'pending','operational_approval':False}


def global_review(state, scenario, plan, threshold):
    issues=[]; values={};used_sources=set();scores=[]
    for chapter in plan:
        record=state['chapters'][chapter['id']]
        if record['state']!='audited':
            issues.append('incomplete_or_failed_chapter: '+chapter['id']);continue
        review=record['audit'];scores.append(review['score'])
        issues.extend(chapter['id']+': '+i for i in review['issues'])
        used_sources.update(c['source_id'] for c in review['citations'])
        for key,value in record['draft']['facts'].items():
            values.setdefault(key,set()).add(value)
    for key,variants in values.items():
        if len(variants)>1:issues.append('cross_chapter_contradiction: '+key)
    issues.extend('missing_required_source: '+sid for sid in sorted(set(scenario['required_sources'])-used_sources))
    issues.extend('unresolved_policy_question: '+q for q in scenario['unresolved_questions'])
    score=round(sum(scores)/len(plan),2)
    if score<threshold:issues.append('score_below_threshold')
    if len(scores)!=len(plan):status='partial_failure'
    elif issues:status='human_review_required'
    else:status='ready_for_human_review'
    # Publication here means a review bundle only. Never an operational SOP.
    return {'status':status,'score':score,'threshold':threshold,'issues':sorted(set(issues)),
            'planned_chapters':len(plan),'audited_chapters':len(scores),
            'coverage':round(len(scores)/len(plan),4),
            'score_denominator':'all planned chapters; missing audits contribute zero',
            'review_bundle_publishable':status=='ready_for_human_review',
            'operational_approval':False,'semantic_review':'pending'}

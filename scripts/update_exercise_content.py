"""Rebuild the versioned fictional tabletop protocol and its exact section catalog.

These are AI-proposed exercise procedures, not law or adopted college policy.
Run after reviewing edits here; primary-source records are preserved unchanged.
"""
import json
from pathlib import Path
from wellness_sop.domain import digest

ROOT = Path(__file__).resolve().parents[1]
CHAPTERS = [
    ('Governance and response boundaries', 'Define a human-led college response exercise and accountable roles.',
     ['activation and boundaries', 'response accountability'],
     'governance response exercise scope accountability human', [
      'In the fictional college tabletop exercise, a staff observer reports a scripted wellness concern to the exercise coordinator. The coordinator opens an exercise incident record and identifies the designated human response lead. The software only authors and reviews this SOP: it does not assess urgency, diagnose, contact anyone or authorize operational use. An actual concern must leave the simulation and be handled by trained staff under their institution-approved procedure; this draft cannot supply that procedure.',
      'The exercise coordinator maintains the role roster: observer supplies the scripted facts; response lead owns response decisions; designated professional owns any clinical judgment; records custodian controls the exercise log; policy reviewer resolves authority gaps. Before rehearsal the coordinator confirms role acceptance with the facilitator. A missing real role, approved procedure or contact is an adoption blocker, never an invitation for the model to invent one.']),
    ('Evidence and local policy prerequisites', 'Separate verified source context from proposed exercise procedures and unresolved local authority.',
     ['source verification', 'local adoption prerequisites'],
     'source evidence legal jurisdiction policy provenance review', [
      'The source reviewer records the issuing body, date or undated status, version, jurisdiction, exact section and URL for each external claim. Fictional exercise procedures are labeled proposals, not authoritative legal or clinical evidence. Before local adoption, the authorized reviewer must verify applicable law and current college policy; missing or conflicting authority remains an open finding irrespective of the draft score.',
      'The policy reviewer maintains an adoption register covering the authorized response lead and backup, institution-approved emergency sequencing, professional referral pathway, consent and confidentiality exceptions, records access and retention, and follow-up responsibilities. Each entry needs an approved source and named approving role. The exercise may rehearse fictional roles, but no entry becomes approved through generation, a matching citation or a high audit score.']),
    ('Concern intake and exercise activation', 'Record a scripted concern and establish human ownership without automated assessment.',
     ['minimum concern record', 'activation acknowledgement'],
     'synthetic concern intake record activation acknowledgement owner', [
      'For the scripted concern, the observer gives the coordinator the exercise incident ID, fictional setting, observed statement or event, exercise timestamp, reporting role and actions already rehearsed. The coordinator separates observations from assumptions and omits names, contact details, health histories and risk labels. The record states that the scenario is synthetic and is awaiting a human response lead; the pipeline performs no triage or treatment recommendation.',
      'The coordinator records the response lead role, the request for acknowledgement and the facilitator-approved exercise acknowledgement interval. If acknowledgement is absent at that interval, the coordinator rehearses escalation to the facilitator-designated backup and leaves ownership unresolved until acceptance is recorded. No numerical response time, contact address or emergency sequence is invented. Urgent real-world decisions belong to trained staff using approved procedures, never to this pipeline.']),
    ('Human escalation and professional handoff', 'Maintain accountable human decision ownership and a documented receiving handoff.',
     ['response lead decision record', 'receiving handoff acceptance'],
     'response responsibilities professional handoff escalation acceptance owner', [
      'The designated response lead reviews the scripted observations and identifies which institution-approved response or professional-referral procedure would govern. In the tabletop record, the coordinator records the lead role, applicable procedure identifier, decision owner and any missing authority. The model must not classify severity, choose emergency sequencing or decide that waiting is safe. Missing procedure authority is routed to the policy reviewer and prevents operational adoption.',
      'The coordinator prepares the exercise handoff with incident ID, observed facts, actions already rehearsed, unresolved questions, sending role and receiving professional or response role. The response lead retains exercise ownership until the receiver explicitly accepts; record acknowledgement, transfer time and next accountable role. If acceptance fails, rehearse the approved backup route with the facilitator and keep the transfer open. The software sends no messages and invents no contact details.']),
    ('Communication and continuity of support', 'Define controlled staff communication and accountable follow-up within the tabletop exercise.',
     ['authorized communication record', 'follow-up and closure'],
     'communication policy escalation follow-up closure human review', [
      'The response lead owns decisions about who may receive information under approved policy. The coordinator records the intended recipient role, purpose, minimum information, authorized channel and authorizing role in the exercise log. Notifications to family, college leadership or outside services require the responsible human to verify consent, confidentiality rules and any applicable exception; this draft establishes no exception and the software performs no outreach or patient communication.',
      'After a rehearsed handoff, the response lead assigns a follow-up owner and a facilitator-approved review point. The coordinator records acceptance of the next action, unresolved questions and the evidence needed to close each question. Closure requires the human lead to confirm the handoff outcome and ownership of remaining work; it does not mean a person is safe, recovered or clinically cleared. A missed review point or unresolved owner remains open for facilitator review.']),
    ('Privacy and incident record controls', 'Constrain exercise records and identify privacy approvals needed before real use.',
     ['minimum data and access', 'retention and disclosure review'],
     'privacy synthetic data record access retention information', [
      'The exercise records custodian restricts the fictional log to incident ID, role-based observations, ownership, decisions and handoff acknowledgements. Use synthetic data only in inputs, prompts, outputs and demonstrations. Exclude credentials, identifiable student or patient information and unrelated records. Access is limited to designated exercise reviewers; real institutional collection or sharing requires separate authorized policy and legal review.',
      'The coordinator records proposed storage, permitted reviewer roles, retention owner and deletion-review decision in the exercise register. The privacy reviewer must approve real retention periods, disclosure authority, access controls and incident-reporting duties before adoption; none are inferred from this fictional template. Preserve the source and audit provenance of a review bundle while preventing publication of secrets or real personal records.']),
    ('After-action review and controlled release', 'Review the simulated response, reconcile failures and maintain versioned SOP changes.',
     ['after-action accountability', 'release and change control'],
     'audit assurance version conflict evidence after-action review publication', [
      'The facilitator conducts an after-action review of the fictional concern: compare the observation record, acknowledgement, escalation decision ownership, receiving acceptance, communication authorization and follow-up closure. Record delayed or missing handoffs, privacy questions and unresolved authority, with a responsible correction role. The review evaluates the exercise process, not a person or a clinical outcome.',
      'The policy reviewer preserves source versions, exact locators, chapter attempts and audit findings for each proposed SOP revision. Identify affected dependencies and repeat local and global review after changes. Missing chapters, required evidence, unresolved placeholders or contradictory canonical rules block a publishable review bundle regardless of average score. Deterministic success means ready for human semantic review only; the prototype never grants operational approval.']),
]


def main():
    plan = json.loads((ROOT/'config/chapters.json').read_text())
    old = json.loads((ROOT/'sources/evidence.json').read_text(encoding='utf-8'))
    records = []
    lines = ['# Fictional engineering-college crisis response exercise protocol', '',
             'Version exercise-v5, 12 December 2026. AI-proposed tabletop procedures only.',
             'No legal, clinical or adopted institutional authority. Not for operational use.', '']
    for spec, (title, objective, contents, query, paragraphs) in zip(plan, CHAPTERS):
        spec.update(title=title, objective=objective, contents=contents, query=query)
        spec['required_facts']=list(dict.fromkeys(spec['required_facts']+['emergency_sequence']))
        lines += ['## '+spec['id']+' '+title, '']
        for n, (content, paragraph) in enumerate(zip(contents, paragraphs), 1):
            locator = spec['id']+' '+title+' / '+content+' / paragraph '+str(n)
            lines += ['### '+content, '', paragraph, '']
            records.append(dict(id=spec['id']+'-EX-'+str(n), source_id='EXERCISE-PROTOCOL',
                title='Fictional engineering-college crisis response exercise: '+title,
                issuer='Fictional exercise team — no legal authority', version='exercise-v5',
                issued='2026-12-12', url='sources/exercise_protocol.md', locator=locator,
                corpus='templates' if spec['id'] in ['C01','C02','C07'] else 'institutional',
                jurisdiction='EXERCISE', chapter_ids=[spec['id']], text=paragraph,
                approved=True, synthetic=True, superseded=False, valid_until=None,
                policy_key=spec['id']+'-exercise-rule-'+str(n), sha256=digest(paragraph)))
    records.extend(r for r in old if r['source_id'] != 'EXERCISE-PROTOCOL')
    (ROOT/'config/chapters.json').write_text(json.dumps(plan, indent=2)+'\n', encoding='utf-8')
    (ROOT/'sources/evidence.json').write_text(json.dumps(records, indent=2)+'\n', encoding='utf-8')
    (ROOT/'sources/exercise_protocol.md').write_text('\n'.join(lines), encoding='utf-8')
    versions=json.loads((ROOT/'config/source_versions.json').read_text())
    versions['EXERCISE-PROTOCOL']='exercise-v5'
    (ROOT/'config/source_versions.json').write_text(json.dumps(versions, indent=2)+'\n', encoding='utf-8')
    for name in ['college.json', 'college_policy_gap.json']:
        path=ROOT/'scenarios'/name
        scenario=json.loads(path.read_text())
        scenario['as_of']='2026-12-12'
        scenario['facts'].update(author_role='Exercise coordinator', review_role='Human response lead and policy reviewer',
            exercise_event='A fictional staff observer reports a scripted wellness concern during a campus tabletop exercise.',
            emergency_sequence='Human response lead follows approved institutional procedure; software makes no urgency or dispatch decision.')
        path.write_text(json.dumps(scenario, indent=2)+'\n', encoding='utf-8')
    print('Updated fictional exercise-v5; external primary-source records preserved.')


if __name__ == '__main__':
    main()

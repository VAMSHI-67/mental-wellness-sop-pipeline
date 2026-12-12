"""Bind explicit human judgments to exact generated claims; never fabricate sign-off."""
import argparse
from datetime import datetime
import json
from pathlib import Path
from .domain import digest
from .engine import read_state
from .schema import ValidationError, obj, text
from .checkpoints import atomic_json


def request_for(state):
    claims=[]
    for cid,chapter in state['chapters'].items():
        if chapter.get('draft'):
            for step in chapter['draft']['steps']:
                claims.append({'chapter_id':cid,'step_id':step['id'],'action_sha256':digest(step['action']),
                               'action':step['action'],'evidence_ids':step['evidence']})
    data={'run_fingerprint':state['fingerprint'],'institution':state['inputs']['scenario']['facts'].get('institution','fictional exercise'),
          'jurisdiction':state['inputs']['scenario']['jurisdiction'],'claims':claims,
          'required_reviews':['semantic_support','institutional_policy'],'operational_approval':False,
          'generation_complete':bool(claims) and all(c.get('draft') for c in state['chapters'].values()),
          'structural_status':state.get('summary',{}).get('status','unknown')}
    return dict(data,request_sha256=digest(data))


def verify_receipt(request,receipt):
    obj(receipt,['request_sha256','run_fingerprint','reviewer','reviewer_role','reviewed_at','semantic_decisions','institutional_policy_reference','institutional_policy_sha256','institutional_decision'],'human receipt')
    if receipt['request_sha256']!=request['request_sha256'] or receipt['run_fingerprint']!=request['run_fingerprint']:
        raise ValidationError('Human receipt is stale or bound to another run')
    for key in ['reviewer','reviewer_role','reviewed_at','institutional_policy_reference','institutional_policy_sha256']:
        text(receipt[key],key)
    datetime.fromisoformat(receipt['reviewed_at'])
    if not isinstance(receipt['semantic_decisions'],list):raise ValidationError('Semantic decisions must be a list')
    expected={c['step_id']:c for c in request['claims']};seen=set();issues=[]
    if not request['generation_complete']:issues.append('incomplete_generated_sop')
    if request['structural_status']!='ready_for_human_review':issues.append('deterministic_gates_not_cleared')
    for decision in receipt['semantic_decisions']:
        obj(decision,['step_id','action_sha256','verdict','reason'],'semantic decision')
        sid=decision['step_id']
        if sid not in expected or sid in seen or decision['action_sha256']!=expected[sid]['action_sha256']:
            raise ValidationError('Unknown/duplicate/changed claim in human receipt')
        seen.add(sid);text(decision['reason'],'reason')
        if decision['verdict'] not in ['supported','unsupported','uncertain']:raise ValidationError('Unknown human verdict')
        if decision['verdict']!='supported':issues.append('human_semantic_issue: '+sid)
    if seen!=set(expected):issues.append('human_review_incomplete')
    if receipt['institutional_decision'] not in ['approved','rejected','pending']:raise ValidationError('Invalid institutional decision')
    if receipt['institutional_decision']!='approved':issues.append('institutional_policy_not_approved')
    if len(receipt['institutional_policy_sha256'])!=64 or any(c not in '0123456789abcdef' for c in receipt['institutional_policy_sha256']):
        raise ValidationError('Policy document SHA-256 must be exact 64-character hexadecimal')
    return {'status':'recorded_human_signoff' if not issues else 'human_review_required','issues':issues,
            'request_sha256':request['request_sha256'],'receipt_sha256':digest(receipt),'reviewer_declaration_only':True,
            'identity_or_institutional_authority_authenticated':False,'operational_approval':False}


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-dir',required=True);parser.add_argument('--receipt');parser.add_argument('--out',required=True)
    args=parser.parse_args(argv)
    try:
        request=request_for(read_state(args.run_dir))
        if args.receipt:
            report=verify_receipt(request,json.loads(Path(args.receipt).read_text(encoding='utf-8')))
            atomic_json(args.out,report);print(report['status']);return 0 if not report['issues'] else 2
        atomic_json(args.out,request);print('Human review request created; no approval claimed');return 0
    except (OSError,ValueError,KeyError,TypeError) as exc:
        print('HUMAN REVIEW FAILED: '+str(exc));return 1


if __name__=='__main__':raise SystemExit(main())

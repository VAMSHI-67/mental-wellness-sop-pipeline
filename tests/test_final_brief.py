"""Combined page-4 failure exercise and substantive sample trace acceptance."""
import copy
import json
from pathlib import Path
import tempfile
import unittest

from wellness_sop.domain import Settings
from wellness_sop.engine import execute, read_state
from wellness_sop.providers import MockProvider, ProviderError

ROOT=Path(__file__).resolve().parents[1]


class FinalBriefTests(unittest.TestCase):
    def load(self, name):
        return json.loads((ROOT/name).read_text(encoding='utf-8'))

    def test_response_sample_covers_handoff_and_exact_local_locator(self):
        scenario=self.load('scenarios/college.json')
        records=self.load('sources/evidence.json')
        plan=self.load('config/chapters.json')
        with tempfile.TemporaryDirectory() as directory:
            result=execute(scenario,records,plan,Settings(),MockProvider(),directory)
            self.assertEqual(result['summary']['coverage'],1)
            self.assertEqual(result['summary']['status'],'ready_for_human_review')
            protocol=(ROOT/'sources/exercise_protocol.md').read_text(encoding='utf-8')
            for cid in ['C03','C04','C05']:
                for step in result['chapters'][cid]['draft']['steps']:
                    record=next(r for r in records if r['id']==step['evidence'][0])
                    self.assertIn(' / '+step['content']+' / ',record['locator'])
                    self.assertIn(step['action'],protocol)
            handoff=result['chapters']['C04']['draft']['steps'][1]['action']
            self.assertIn('receiver explicitly accepts',handoff)
            self.assertFalse(result['summary']['operational_approval'])

    def test_combined_failure_retains_audits_lineage_and_blocks_bundle(self):
        scenario=self.load('scenarios/college.json')
        records=self.load('sources/evidence.json')
        plan=copy.deepcopy(self.load('config/chapters.json')[:5])
        # Independent chapters make the stated hypothetical audit-eligible.
        for chapter in plan:
            chapter['dependencies']=[]
            chapter['required_facts']=list(dict.fromkeys(chapter['required_facts']+['emergency_sequence']))
        class Faults(MockProvider):
            def generate(self,stage,payload):
                cid=payload['plan']['id']
                if cid=='C04':
                    raise ProviderError('Simulated timeout exhausted 3 attempts; retry explicitly')
                draft=super().generate(stage,payload)
                if cid=='C02':draft['steps'][0]['record']='TBD'
                if cid=='C03':draft['facts']['emergency_sequence']='Conflicting exercise sequence'
                if cid=='C05':draft['steps'][0]['evidence']=[]
                return draft
        with tempfile.TemporaryDirectory() as directory:
            result=execute(scenario,records,plan,Settings(),Faults(),directory)
            self.assertEqual(result['chapters']['C01']['audit']['score'],100)
            self.assertEqual(result['chapters']['C04']['state'],'failed')
            self.assertEqual(result['chapters']['C05']['state'],'audited')
            self.assertIn('unresolved_placeholder',result['chapters']['C02']['audit']['issues'])
            self.assertEqual(len(result['chapters']['C02']['attempts']),2)
            self.assertIn('cross_chapter_contradiction: emergency_sequence',result['summary']['issues'])
            self.assertEqual(result['summary']['status'],'partial_failure')
            self.assertEqual(result['summary']['audited_chapters'],4)
            self.assertEqual(result['summary']['coverage'],0.8)
            self.assertFalse((Path(directory)/'review_bundle.md').exists())
            self.assertEqual(read_state(directory),result)


if __name__=='__main__':unittest.main()

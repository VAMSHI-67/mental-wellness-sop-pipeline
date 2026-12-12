"""Versioned domain contracts and configuration. Model output never controls workflow."""
from dataclasses import dataclass, asdict
import hashlib
import json
import re
from .schema import ValidationError, obj, text, strings

ENGINE_VERSION = '2.3.0'
PLACEHOLDER = re.compile(r'(?i)(\bTODO\b|\bTBD\b|\bTBC\b|\bPLACEHOLDER\b|\{\{.+?\}\}|<insert[^>]*>)')


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, indent=2) + '\n'


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


@dataclass(frozen=True)
class Settings:
    top_k: int = 3
    min_score: float = 0.12
    context_tokens: int = 16000
    context_cushion: int = 1000
    output_tokens: int = 1800
    min_output_tokens: int = 256
    revisions: int = 1
    publication_threshold: int = 85
    http_timeout: int = 30
    http_attempts: int = 3
    provider: str = 'mock'
    model: str = ''

    def validate(self):
        for key in ['top_k', 'context_tokens', 'context_cushion', 'output_tokens', 'min_output_tokens', 'revisions', 'publication_threshold','http_timeout','http_attempts']:
            if type(getattr(self, key)) is not int:
                raise ValidationError(f'{key}: expected integer')
        if not 1 <= self.top_k <= 20 or not 0 <= self.revisions <= 2:
            raise ValidationError('top_k must be 1..20; revisions 0..2')
        if type(self.min_score) not in [int, float] or not 0 <= self.min_score <= 1:
            raise ValidationError('min_score must be in [0,1]')
        if not 0 <= self.publication_threshold <= 100:
            raise ValidationError('publication_threshold must be 0..100')
        if not 0 < self.min_output_tokens <= self.output_tokens or self.context_cushion < 256 or self.context_tokens < 1024:
            raise ValidationError('Invalid context/output budget')
        if not 1 <= self.http_attempts <= 3 or not 1 <= self.http_timeout <= 120:
            raise ValidationError('HTTP attempts must be 1..3; timeout 1..120 seconds')
        if self.provider not in ['mock', 'openai','anthropic','gemini'] or not isinstance(self.model, str):
            raise ValidationError('Invalid provider/model')
        return self


def validate_plan(plan):
    if not isinstance(plan, list) or not plan:
        raise ValidationError('Plan must contain chapters')
    seen = set()
    for chapter in plan:
        obj(chapter, ['id','title','objective','contents','dependencies','query','corpora','required_facts'], 'plan chapter')
        for key in ['id','title','objective','query']:
            text(chapter[key], key)
        for key in ['contents','dependencies','corpora','required_facts']:
            strings(chapter[key], key)
        if not re.fullmatch(r'C[0-9]{2}', chapter['id']) or chapter['id'] in seen:
            raise ValidationError('Chapter IDs must be unique Cnn identifiers')
        if not set(chapter['dependencies']) <= seen:
            raise ValidationError('Plan must be topologically ordered; unknown/cyclic dependency')
        if not chapter['contents'] or not chapter['corpora']:
            raise ValidationError('Chapter contents and corpora required')
        seen.add(chapter['id'])
    return plan


def validate_scenario(value):
    obj(value, ['id','synthetic','setting','jurisdiction','as_of','facts','required_sources','unresolved_questions'], 'scenario')
    if value['synthetic'] is not True or value['setting'] != 'engineering_college':
        raise ValidationError('Only synthetic engineering_college authoring scenarios accepted')
    text(value['id'],'id')
    if not re.fullmatch(r'[A-Za-z0-9_-]+',value['id']):
        raise ValidationError('Scenario ID must contain letters, numbers, underscores or hyphens')
    if not isinstance(value['facts'],dict) or value['facts'].get('data_class') != 'synthetic_only':
        raise ValidationError('Canonical data_class must be synthetic_only')
    for key in ['id','jurisdiction','as_of']:
        text(value[key], key)
    from datetime import date
    date.fromisoformat(value['as_of'])
    if not isinstance(value['facts'],dict) or not value['facts']:
        raise ValidationError('Canonical scenario facts required')
    for key, val in value['facts'].items():
        text(key, 'fact key'); text(val, 'fact value')
    for key in ['author_role','review_role']:
        text(value['facts'].get(key),key)
    strings(value['required_sources'], 'required_sources')
    strings(value['unresolved_questions'], 'unresolved_questions')
    return value


def validate_chapter(value, plan):
    obj(value, ['chapter_id','objective','steps','facts'], 'chapter output')
    if value['chapter_id'] != plan['id']:
        raise ValidationError('Wrong chapter_id')
    text(value['objective'], 'objective')
    if not isinstance(value['steps'], list) or not value['steps']:
        raise ValidationError('Nonempty steps required')
    seen = set()
    for step in value['steps']:
        obj(step, ['id','content','owner','action','handoff','record','evidence'], 'step')
        for key in ['id','content','owner','action','handoff','record']:
            text(step[key], key)
        if not step['id'].startswith(plan['id']+'-'):
            raise ValidationError('Step ID must be prefixed by chapter ID')
        if step['id'] in seen:
            raise ValidationError('Duplicate step ID')
        seen.add(step['id'])
        strings(step['evidence'], 'step evidence')
    if not isinstance(value['facts'],dict):
        raise ValidationError('Output facts must be an object')
    for key, val in value['facts'].items():
        text(key, 'fact key'); text(val, 'fact value')
    return value

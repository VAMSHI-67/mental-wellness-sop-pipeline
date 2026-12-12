"""Small strict validators: no coercion, unknown fields rejected."""

class ValidationError(ValueError):
    pass


def obj(value, fields, label):
    if not isinstance(value, dict) or set(value) != set(fields):
        raise ValidationError(f"{label}: expected exactly {sorted(fields)}")
    return value


def text(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"{label}: expected nonempty string")
    return value


def strings(value, label):
    if not isinstance(value, list) or any(not isinstance(x, str) or not x.strip() for x in value):
        raise ValidationError(f"{label}: expected list of nonempty strings")
    if len(value) != len(set(value)):
        raise ValidationError(f"{label}: duplicate entries")
    return value


def scenario(value):
    obj(value, ['id', 'synthetic', 'scope', 'required_evidence', 'unresolved_questions'], 'scenario')
    if value['synthetic'] is not True:
        raise ValidationError('Only explicitly synthetic scenarios are accepted')
    for key in ['id', 'scope']:
        text(value[key], key)
    for key in ['required_evidence', 'unresolved_questions']:
        strings(value[key], key)
    return value


def catalog(value):
    if not isinstance(value, list):
        raise ValidationError('catalog must be a list')
    seen = set()
    for source in value:
        obj(source, ['id', 'title', 'issuing_body', 'version', 'url', 'kind', 'sections'], 'source')
        for key in ['id', 'title', 'issuing_body', 'version', 'url', 'kind']:
            text(source[key], key)
        if source['id'] in seen:
            raise ValidationError('duplicate source ID')
        seen.add(source['id'])
        if source['kind'] not in ['synthetic', 'primary']:
            raise ValidationError('unsupported source kind')
        if not isinstance(source['sections'], dict) or not source['sections']:
            raise ValidationError('source sections required')
        for locator, claim in source['sections'].items():
            text(locator, 'locator')
            text(claim, 'supported claim')
    return value


CHAPTERS = ['Scope and limits', 'Responsibilities', 'Escalation and handoff', 'Privacy', 'Audit and review']


def selection(value):
    obj(value, ['source_ids'], 'selection')
    strings(value['source_ids'], 'source_ids')
    return value


def draft(value):
    obj(value, ['chapters'], 'draft')
    if not isinstance(value['chapters'], list) or not value['chapters']:
        raise ValidationError('chapters must be a nonempty list')
    titles, claim_ids = set(), set()
    for chapter in value['chapters']:
        obj(chapter, ['title', 'claims'], 'chapter')
        title = text(chapter['title'], 'title')
        if title not in CHAPTERS or title in titles:
            raise ValidationError('unknown or duplicate chapter')
        titles.add(title)
        if not isinstance(chapter['claims'], list) or not chapter['claims']:
            raise ValidationError('chapter claims required')
        for claim in chapter['claims']:
            obj(claim, ['id', 'text', 'evidence'], 'claim')
            for key in ['id', 'text']:
                text(claim[key], key)
            if claim['id'] in claim_ids:
                raise ValidationError('duplicate claim ID')
            claim_ids.add(claim['id'])
            if not isinstance(claim['evidence'], list):
                raise ValidationError('evidence must be a list')
            for ref in claim['evidence']:
                obj(ref, ['source_id', 'locator'], 'evidence')
                text(ref['source_id'], 'source_id')
                text(ref['locator'], 'locator')
    return value

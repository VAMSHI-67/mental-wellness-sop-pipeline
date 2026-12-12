"""Content-hashed checkpoints, atomic replacement, and single-writer exclusion."""
from contextlib import contextmanager
import json
import os
from pathlib import Path
from .domain import canonical, digest
from .schema import ValidationError


def atomic_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    temp = path.with_name(path.name+'.tmp')
    with temp.open('w',encoding='utf-8',newline='\n') as stream:
        stream.write(canonical(value)); stream.flush(); os.fsync(stream.fileno())
    os.replace(temp,path)


def save(path, data):
    atomic_json(path, {'sha256':digest(data),'data':data})


def load(path):
    try:
        envelope=json.loads(Path(path).read_text(encoding='utf-8'))
        if set(envelope) != {'sha256','data'} or envelope['sha256'] != digest(envelope['data']):
            raise ValidationError('Checkpoint integrity mismatch')
        return envelope['data']
    except (OSError,ValueError,TypeError,KeyError) as exc:
        raise ValidationError(f'Invalid checkpoint: {exc}') from None


@contextmanager
def writer(directory):
    path=Path(directory);path.mkdir(parents=True,exist_ok=True)
    lock=path/'writer.lock'
    try:
        descriptor=os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY)
    except FileExistsError:
        raise ValidationError('Run is locked; stop other writer first. After a hard kill, verify it stopped before removing writer.lock.') from None
    try:
        with os.fdopen(descriptor,'w') as stream:
            stream.write(str(os.getpid()))
        yield
    finally:
        lock.unlink(missing_ok=True)

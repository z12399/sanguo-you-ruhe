"""Narrow public-source IO, absolute acceptance deadline, early private journal."""
from datetime import datetime,timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import time

from .context import ROOT


def now():return datetime.now(timezone.utc).isoformat()
def encode(value):return (json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode('utf8')


def strict(raw):
    def pairs(rows):
        result={}
        for key,value in rows:
            if key in result:raise ValueError('duplicate_JSON_key')
            result[key]=value
        return result
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in ()).throw(ValueError('nonfinite_JSON')))


def ref(path):
    path=Path(path);raw=path.read_bytes()
    return ref_from_bytes(path,raw)


def ref_from_bytes(path,raw):
    if type(raw)is not bytes:raise TypeError('exact_bytes_required')
    return {'file':Path(path).relative_to(ROOT).as_posix(),'bytes':len(raw),'sha256':sha256(raw).hexdigest()}


def read_manifest_once(path,journal):
    raw=path.read_bytes()
    journal.save('actual_source_manifest_before_parse',{'file':path.relative_to(ROOT).as_posix(),'bytes_hex':raw.hex()})
    return raw,ref_from_bytes(path,raw)


def public_path(name):
    if type(name)is not str:raise ValueError('public_relative_path_required')
    given=Path(name)
    if given.is_absolute()or '..'in given.parts:raise ValueError('contained_relative_path_required')
    path=(ROOT/given).resolve()
    if not path.is_relative_to(ROOT)or any('private'in part.lower()for part in given.parts)or path.suffix!='.json':raise ValueError('public_JSON_path_required')
    return path


def checked(row,*,public=False):
    if type(row)is not dict or set(row)!={'file','bytes','sha256'}:raise ValueError('exact_source_reference_required')
    path=public_path(row['file'])if public else(ROOT/row['file']).resolve()
    if not path.is_relative_to(ROOT)or any('private'in part.lower()for part in path.relative_to(ROOT).parts):raise ValueError('private_or_escaping_reference_forbidden')
    if ref(path)!=row:raise ValueError('source_fingerprint_changed')
    return path


class Deadline:
    def __init__(self,started,seconds=180,clock=time.monotonic):self.clock,self.end=clock,started+seconds
    def check(self):
        if self.clock()>=self.end:raise TimeoutError('heldout_native_acceptance_deadline')


class DeadlineCalls:
    def _call(self,*args,**kwargs):
        self._deadline_check();value=super()._call(*args,**kwargs);self._deadline_check();return value


def exclusive(path,raw):
    with path.open('xb')as f:
        if f.write(raw)!=len(raw):raise OSError('short_output_write')
        f.flush();os.fsync(f.fileno())


class RawJournal:
    def __init__(self,out):self.folder=out/'journal';self.folder.mkdir(exist_ok=False);self.count=0
    def save(self,stage,value):
        raw=encode({'stage':stage,'value':value,'unaccepted_raw_observation':True,'do_not_publish_or_commit':True})
        exclusive(self.folder/f'{self.count:04d}.private.json',raw);self.count+=1
    def read_public(self,row):
        if type(row)is not dict or set(row)!={'file','bytes','sha256'}:raise ValueError('exact_source_reference_required')
        path=public_path(row['file']);raw=path.read_bytes()
        self.save('public_source_bytes_before_parse',{'source_ref':row,'bytes_hex':raw.hex()})
        if (len(raw),sha256(raw).hexdigest())!=(row['bytes'],row['sha256']):raise ValueError('observed_source_fingerprint_changed')
        return strict(raw)


def save_pair(out,public,private,gate):
    def pair(value):
        raw=encode(value);private['public_output_sha256']=sha256(raw).hexdigest();return raw,encode(private)
    raw,hidden=pair(public)
    if public.get('status')in {'compared_in_declared_initial_projection','raw_source_only'}:
        try:gate.check()
        except TimeoutError:
            private['late_unaccepted_candidate']=public
            public={'status':'error','error_type':'TimeoutError','accepted_as_completed':False};raw,hidden=pair(public)
    exclusive(out/'result.private.json',hidden);exclusive(out/'result.public.json',raw)
    return public

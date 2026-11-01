"""One application composition: unchanged readable query + observed data."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from sanguo.native_evidence import strict_json,verified_bytes,local_path
from sanguo.manifest_readable_query import ManifestReadableGameQuery
from .observed_player_inputs import ObservedPlayerInputs,require,finite

class ApplicationQuery:
 def __init__(self,catalog,root,binding_path):
  self.root=Path(root).resolve()
  path=local_path(self.root,binding_path)
  require(all('private'not in part.lower()for part in path.relative_to(self.root).parts)and path.suffix=='.json','public_observed_binding_path_required')
  require(path.is_relative_to(self.root/'models'),'formal_observed_binding_must_be_in_models')
  raw=path.read_bytes();binding=strict_json(raw);finite(binding)
  self.binding_ref={'file':binding_path,'bytes':len(raw),'sha256':sha256(raw).hexdigest()}
  self.observed=ObservedPlayerInputs(self.root,binding)
  parent=strict_json(verified_bytes(self.root,binding['readable_query_binding']))
  require(parent.get('kind')=='per_manifest_readable_query_extension_bindings','observed_application_requires_one_formal_readable_parent')
  required={'src/sanguo/manifest_domains.py','src/sanguo/manifest_readable_query.py','src/sanguo/readable_query.py',
   'src/sanguo/query_facade.py','src/sanguo/native_evidence.py','src/sanguo/readable_ledger.py',
   Path(__file__).resolve().relative_to(self.root).as_posix(),
   Path(__file__).with_name('observed_player_inputs.py').resolve().relative_to(self.root).as_posix()}
  pins=binding['implementation_sources']
  require(isinstance(pins,list)and all(isinstance(p,dict)for p in pins)and len(pins)==len(required)and {p.get('file')for p in pins}==required,'observed_application_implementation_pin_set')
  for pin in pins:verified_bytes(self.root,pin)
  self.catalog=catalog
  self.base=ManifestReadableGameQuery(catalog,self.root,binding['readable_query_binding']['file'])

 def query(self,kind,identifier,**kwargs):
  if kind=='player_constraints':
   require(not kwargs,'player_constraints_has_no_card_options')
   answer=self.base._envelope(self.observed.constraints(self.catalog,identifier))
  else:
   answer=self.base.query(kind,identifier,**kwargs)
   if kind=='card':answer['result']['observed_current_cost']=self.observed.card(self.catalog,identifier)
  answer['observed_player_inputs_binding']=deepcopy(self.binding_ref)
  answer['observed_player_inputs_implementation_sources']=deepcopy(self.observed.binding['implementation_sources'])
  return answer

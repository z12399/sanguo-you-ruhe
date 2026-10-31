"""Original Evolve238/239 codec/getter under fixed sources; no battle or account mutation."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from uuid import uuid4
import math,struct
from sanguo.native_player import NativePlayerBattle, validate_player_json, INT_OFFSETS, CARD_MAX_LEVEL
from sanguo.native_response import NativeResponseBattle
from sanguo.native_battle import _guard_mutation,FrozenXmlProvider
from sanguo.native_oracle import NativeOracleError

SOURCE_SHA256=sha256(Path(__file__).read_bytes()).hexdigest()
MANIFESTS={'dabf62aba1d18d846e2fd044f6201a155f238201ec3d21fca8132def3032b149','ab00122a0cd62afd6d3d4a5c3010a95b12029d46fd210cbca15d063ab94abfaf'}
LIBRARY_SHA='31ee9c660dfabc1e324d89e23dcdbf4e2c4cb44eb49e5c0cd6c2079c2c0a1e4a'
PARENTS={'native_oracle.py':'81a37f4868f5ffc949174360995015235931934b35030a574e4205649464b9f2','native_battle.py':'454b5858f547a50010e2957d22d28b7914ba7e3064bc9b0642282e834efabca9','native_player.py':'8effd0864931368f0c4ccc6865ed3044fba6def23b5024db564380de78403ec0','native_response.py':'142fdd8a380dba81214f22cdc668fe4e1acfed13c2611d1f56d9c7a438a080d9','native_boss.py':'60f045d298fe1332a5ea5f904f0725bbc85ded4622851970eaf7c99734532c6a'}
TYPES={'request':{'ctor':0xa60144,'create':0xa60160,'parse':0xa601ec,'extent':0x28,'command':238,'vtable':'_ZTV17MessageCardEvolve','slots':4,'wire_bytes':32},'response':{'ctor':0xa60234,'create':0xa60284,'parse':0xa602f8,'extent':0x60,'command':239,'vtable':'_ZTV23MessageReturnCardEvolve','slots':6,'wire_bytes':84}}

def integer(x,lo,hi,label):
 if type(x)is not int or not lo<=x<=hi:raise NativeOracleError(label+' outside declared integer domain')
 return x

def source(value):
 if not isinstance(value,dict)or set(value)!={'kind','source_ref'}or value['kind']!='synthetic_offline_fixture'or not isinstance(value['source_ref'],str)or not 1<=len(value['source_ref'].encode('utf-8'))<=1024:raise NativeOracleError('This version requires exact synthetic_offline_fixture/source_ref attribution')
 return deepcopy(value)

class NativeEvolveExchange(NativePlayerBattle,NativeResponseBattle):
 def __init__(self,library,repository,*,manifest=None,observe=False):
  repo=Path(repository).resolve();provider=FrozenXmlProvider(repo,manifest)
  if provider.manifest_sha256 not in MANIFESTS:raise NativeOracleError('Evolve requires one of two fixed manifests')
  if sha256(Path(library).read_bytes()).hexdigest()!=LIBRARY_SHA:raise NativeOracleError('Evolve native library fingerprint mismatch')
  for name,digest in PARENTS.items():
   if sha256((repo/'src/sanguo'/name).read_bytes()).hexdigest()!=digest:raise NativeOracleError('Frozen parent fingerprint mismatch:'+name)
  super().__init__(library,repo,manifest=manifest,observe=observe)
  self.evolve_issuer=uuid4().hex;self.evolve_requests={};self.evolve_responses={};self.evolve_fixtures=[];self.evolve_inspections=[];self.evolve_vtables=[];self.evolve_tail_observations=[]

 def _ready(self):
  if self.logic is not None or not self.combat_readiness or not self.combat_readiness.get('passed'):raise NativeOracleError('Evolve codec requires verified combat tables and no BattleLogic')

 def _message(self,kind):
  spec=TYPES[kind];p=self.oracle.allocate(spec['extent']);self._call(spec['ctor'],p)
  v=self.oracle.read64(p);expected=self.oracle.symbols.get(spec['vtable'])
  if expected is None or v!=expected+16:raise NativeOracleError('Evolve native vptr mismatch')
  methods=[self.oracle.read64(v+8*i)-self.oracle.BASE for i in range(spec['slots'])]
  if spec['create']not in methods or spec['parse']not in methods:raise NativeOracleError('Evolve vtable does notbind original codec')
  if self.oracle.read32(p+8)!=spec['command']:raise NativeOracleError('Evolve original command differs')
  self.evolve_vtables.append({'kind':kind,'command':spec['command'],'writer':hex(spec['create']),'parser':hex(spec['parse']),'vptr_and_methods_verified':True})
  return p,spec

 @_guard_mutation
 def create_request_fixture(self,*,request_card_uid,raw_header,input_source):
  origin=source(input_source);self._ready();integer(request_card_uid,0,(1<<64)-1,'requestCard UID')
  if not isinstance(raw_header,dict)or set(raw_header)!={hex(n)for n in [12,16,20,24,28]}:raise NativeOracleError('All five opaque request header ints required')
  for x in raw_header.values():integer(x,-(1<<31),(1<<31)-1,'request header')
  p,spec=self._message('request')
  for offset,x in raw_header.items():self.oracle.write32(p+int(offset,16),x)
  self.oracle.write64(p+0x20,request_card_uid)
  body=self._serialize_message(p,spec)
  if len(body)!=32:raise NativeOracleError('Original request writer length differs from source')
  self.evolve_fixtures.append({'kind':'request','source':origin,'body_bytes':len(body),'body_sha256':sha256(body).hexdigest(),'request_card_uid':request_card_uid,'raw_header':deepcopy(raw_header),'fixture_fields_only_not_a_UI_request_execution':True})
  return body

 @_guard_mutation
 def create_response_fixture(self,*,card_fields,card_u16_3a,pill,raw_header,raw_scalar_14,input_source):
  origin=source(input_source);self._ready();payload=validate_player_json(card_fields);integer(card_u16_3a,0,65535,'Card+3a')
  if not isinstance(pill,dict)or set(pill)!={'id','count'}:raise NativeOracleError('CardEvolvePill explicit id/count required')
  if not isinstance(raw_header,dict)or set(raw_header)!={'0xc','0x10'}:raise NativeOracleError('Both opaque response header fields required')
  for x in [*pill.values(),*raw_header.values(),raw_scalar_14]:integer(x,-(1<<31),(1<<31)-1,'response rawscalar')
  card=self.create_player_card(payload,input_source={'kind':'synthetic','description':'Original JSON Card source for Evolve fixture: '+origin['source_ref']})
  p,spec=self._message('response');tail_before=bytes(self.oracle.uc.mem_read(p+0x18+60,4))
  # Fixture source fields only: no BattleCard/stat/skill or iterator is altered.
  self.oracle.uc.mem_write(p+0x18,bytes(self.oracle.uc.mem_read(card,60)))
  self.oracle.uc.mem_write(p+0x18+0x3a,struct.pack('<H',card_u16_3a))
  for offset,x in raw_header.items():self.oracle.write32(p+int(offset,16),x)
  self.oracle.write32(p+0x14,raw_scalar_14);self.oracle.write32(p+0x58,pill['id']);self.oracle.write32(p+0x5c,pill['count'])
  if bytes(self.oracle.uc.mem_read(p+0x18+60,4))!=tail_before:raise NativeOracleError('Fixture sourcecopy overwrote untransmittedtail')
  body=self._serialize_message(p,spec)
  if len(body)!=84:raise NativeOracleError('Original response writer length differs from source')
  self.evolve_fixtures.append({'kind':'response','source':origin,'body_bytes':len(body),'body_sha256':sha256(body).hexdigest(),'Card14':self._fields(p+0x18),'Card_u16_3a':card_u16_3a,'Pill_raw':deepcopy(pill),'raw_header':deepcopy(raw_header),'raw_scalar_14':raw_scalar_14,'sourcecopy60_tail4_unchanged':True,'Cocos_callback_or_inventory_update_executed':False})
  return body

 def _fields(self,p):
  fields={k:self.oracle.read32(p+n,signed=True)for k,n in INT_OFFSETS.items()}
  fields.update(uid=self.oracle.read64(p),attack=struct.unpack('<f',self.oracle.uc.mem_read(p+12,4))[0],hp=struct.unpack('<f',self.oracle.uc.mem_read(p+16,4))[0],locked=struct.unpack('<H',self.oracle.uc.mem_read(p+0x38,2))[0])
  return validate_player_json(fields)

 def _parse(self,kind,body,origin):
  spec=TYPES[kind]
  if not isinstance(body,bytes)or not 4<=len(body)<=4096:raise NativeOracleError('Explicit bounded complete body bytes required')
  p,spec=self._message(kind);packet=self.oracle.allocate(0x30)
  self._call(0xa48d18,packet,self.oracle.bytes(body),len(body),1)
  if self._call(0xa48fd4,packet,packet+8,4,1)!=1 or self.oracle.read32(packet+8)!=spec['command']:raise NativeOracleError('Evolve command mismatch')
  tail_before=None;writes=[];hook=None
  if kind=='response':
   tail=p+0x18+60;tail_before=bytes(self.oracle.uc.mem_read(tail,4))
   def observer(uc,access,address,size,value,data):
    if address<tail+4 and address+size>tail:writes.append({'offset':address-tail,'bytes':size})
   hook=self.oracle.uc.hook_add(self.oracle.uc_api.UC_HOOK_MEM_WRITE,observer,begin=tail,end=tail+3)
  try:ok=self._call(spec['parse'],p,packet,instruction_limit=1_000_000)
  finally:
   if hook is not None:self.oracle.uc.hook_del(hook)
  if ok!=1:raise NativeOracleError('Original Evolve parser rejected body')
  consumed=self.oracle.read32(packet+0x10)
  if consumed!=len(body)or self._serialize_message(p,spec)!=body:raise NativeOracleError('Complete Evolve body not consumed or native roundtrip differs')
  result={'kind':kind,'command':spec['command'],'body_bytes':len(body),'body_sha256':sha256(body).hexdigest(),'native_bytes_consumed':consumed,'complete_original_roundtrip_equal':True,'input_source':origin}
  if kind=='request':
   result.update(request_card_uid=self.oracle.read64(p+0x20),raw_header={hex(n):self.oracle.read32(p+n,signed=True)for n in [12,16,20,24,28]})
  else:
   if self.oracle.read32(p+0x10,signed=True)!=0:raise NativeOracleError('Original callback result gate rejects response; no usable Card source')
   fields=self._fields(p+0x18)
   if not self.get_config('CardBaseInfo.xml',fields['id']):raise NativeOracleError('ReturnedCardID outside loadedsource')
   for name in ['inscription','rune']:
    if fields[name]and not self.get_config('CardSkill.xml',fields[name]):raise NativeOracleError('Returned equipment SkillID outside loadedsource')
   if fields['skin']and not self.get_config('Skin.xml',fields['skin']):raise NativeOracleError('Returned SkinID outside loadedsource')
   native_max=self._signed_call(CARD_MAX_LEVEL,p+0x18)
   tail_after=bytes(self.oracle.uc.mem_read(p+0x18+60,4))
   if tail_after!=tail_before or writes:raise NativeOracleError('Original Card parser changed untransmitted tail')
   result.update(Card14=fields,Card_u16_3a=struct.unpack('<H',self.oracle.uc.mem_read(p+0x18+0x3a,2))[0],Pill_raw={'id':self.oracle.read32(p+0x58,signed=True),'count':self.oracle.read32(p+0x5c,signed=True)},raw_header={hex(n):self.oracle.read32(p+n,signed=True)for n in [12,16]},raw_scalar_14=self.oracle.read32(p+0x14,signed=True),native_getMaxLevel=native_max,Card_payload_bytes=60,Card_object_stride=64,untransmitted_tail4_unchanged=True,native_parser_tail_write_events=len(writes),tail4_exported=False,player_legal=None,server_transition_verified=False)
   self.evolve_tail_observations.append({'body_sha256':result['body_sha256'],'tail4_unchanged':True,'native_parser_tail_write_events':0,'raw_tail_or_tailhash_exported':False})
  return p,result

 @_guard_mutation
 def parse_request(self,body,*,input_source):
  origin=source(input_source);self._ready();p,result=self._parse('request',body,origin)
  key=f'evolve-request:{self.evolve_issuer}:{len(self.evolve_requests)+1}:{result["body_sha256"]}';result['token']=key;self.evolve_requests[key]={'pointer':p,'snapshot':deepcopy(result)};return deepcopy(result)

 @_guard_mutation
 def parse_response(self,body,*,input_source):
  origin=source(input_source);self._ready();p,result=self._parse('response',body,origin)
  key=f'evolve-response:{self.evolve_issuer}:{len(self.evolve_responses)+1}:{result["body_sha256"]}';result['token']=key;self.evolve_responses[key]={'pointer':p,'snapshot':deepcopy(result)};return deepcopy(result)

 @_guard_mutation
 def inspect_exchange(self,request_token,response_token,*,source_relation):
  relation=source(source_relation);self._ready()
  if request_token not in self.evolve_requests or response_token not in self.evolve_responses:raise NativeOracleError('Tokens must belong to thiscodec session')
  req=self.evolve_requests[request_token]['snapshot'];resp=self.evolve_responses[response_token]['snapshot']
  result={'request':deepcopy(req),'response':deepcopy(resp),'relation_source':relation,'UID_values_equal':req['request_card_uid']==resp['Card14']['uid'],'native_request_response_UID_equality_guard':False,'source_association_status':'caller_explicit_not_server_authenticated','evolve_is_returned_value_not_old_plus_one':True,'inventory_or_Cocos_callback_executed':False,'player_legal':None,'server_accepted_transition':None}
  self.evolve_inspections.append(deepcopy(result));return result

 @_guard_mutation
 def initialize_battle(self,*a,**k):raise NativeOracleError('Evolve codec is not a battle initializer')
 @_guard_mutation
 def initialize_from_response(self,*a,**k):raise NativeOracleError('Evolve codec does notinitialize anybattle route')
 @_guard_mutation
 def parse_response_body(self,*a,**k):raise NativeOracleError('Use exact Evolve239 parse_response, not seven battle routes')

 def receipt(self):
  result=super().receipt();result['executor_sources']['native_evolve_exchange_sha256']=SOURCE_SHA256
  result['native_evolve_codec']={'fixtures':deepcopy(self.evolve_fixtures),'requests':[deepcopy(x['snapshot'])for x in self.evolve_requests.values()],'responses':[deepcopy(x['snapshot'])for x in self.evolve_responses.values()],'inspections':deepcopy(self.evolve_inspections),'vtables':deepcopy(self.evolve_vtables),'tail_observations':deepcopy(self.evolve_tail_observations),'native_end_count':0,'CommonConfig_Load_executed':False,'Cocos_callback_or_inventory_update_executed':False,'server_legality_verified':False,'scope':'twofixedmanifest synthetic body codec/Card-getter only; not authenticated networkcapture or valid accounttransition'}
  return result

"""Pure callback-only Rog inscription popup decoder draft; no game capability."""
from collections import deque
from hashlib import sha256
import json
from pathlib import Path
import struct
from sanguo.live_battle_snapshot import _Reader, _Torn, LiveSnapshotError, SnapshotBudgets, DIRECTOR_GLOBAL

LAYOUT=Path(__file__).resolve().parents[2]/'evidence/native-live-rog-inscription-choice-layout-0433-20261031.json'
LAYOUT_SHA256='53e0a6854df25553fba6b9663cf4445d2ca109a061bf042b082637d373dc13e0'
SOURCE_SHA256=sha256(Path(__file__).read_bytes()).hexdigest()

class LiveRogInscriptionChoiceSnapshot:
    def __init__(self,memory_reader,library_base,*,budgets=None):
        if not callable(memory_reader):raise TypeError('callback required')
        if type(library_base) is not int or library_base<4096 or library_base%4096 or library_base+DIRECTOR_GLOBAL+8>=1<<64:
            raise ValueError('bounded page aligned base required')
        self.budgets=SnapshotBudgets() if budgets is None else budgets
        if not isinstance(self.budgets,SnapshotBudgets):raise TypeError('SnapshotBudgets required')
        raw=LAYOUT.read_bytes()
        if sha256(raw).hexdigest()!=LAYOUT_SHA256:raise ValueError('draft layout fingerprint mismatch')
        self.evidence=json.loads(raw)
        from sanguo import live_battle_snapshot as shared
        if sha256(Path(shared.__file__).read_bytes()).hexdigest()!=self.evidence['shared_reader_source']['sha256']:
            raise ValueError('shared reader fingerprint mismatch')
        self.callback,self.base=memory_reader,library_base
        self.layout={k:int(v,16) for k,v in self.evidence['layout'].items()}

    def _code(self,r):
        r.stage='library_validation'
        for row in self.evidence['verification_functions']:
            if sha256(r.read(self.base+int(row['va'],16),row['size_bytes'],observe=False)).hexdigest()!=row['sha256']:
                raise LiveSnapshotError('library_code_mismatch',r.stage)

    def _roots(self,r):
        r.stage='root_validation';l=self.layout
        for got,target in [('client_GOT','client_global'),('guard_GOT','guard_global'),('popup_vtable_GOT','popup_vtable')]:
            if r.pointer(self.base+l[got])!=self.base+l[target]:raise LiveSnapshotError('root_GOT_mismatch',r.stage)
        if not r.read(self.base+l['guard_global'],1)[0]&1:raise LiveSnapshotError('client_guard_not_initialized',r.stage)

    def _scene(self,r):
        r.stage='scene_graph';l=self.layout
        director=r.pointer(self.base+DIRECTOR_GLOBAL,allow_null=True)
        scene=r.pointer(director+0xb8,allow_null=True) if director else 0
        queue=deque([scene] if scene else []);seen=set();layers=[];popups=[]
        while queue:
            p=queue.popleft()
            if p in seen:raise LiveSnapshotError('scene_cycle_or_shared_node',r.stage)
            if len(seen)>=self.budgets.max_scene_nodes:raise LiveSnapshotError('scene_node_budget_exceeded',r.stage)
            seen.add(p);v=r.pointer(p)
            if v==self.base+l['RogLayer_vptr']:layers.append(p)
            if v==self.base+l['popup_vptr']:popups.append(p)
            if len(layers)>1:raise LiveSnapshotError('ambiguous_rog_layers',r.stage)
            if len(popups)>1:raise LiveSnapshotError('ambiguous_inscription_popups',r.stage)
            children=r.pointer(p+0xb8,allow_null=True)
            if not children:continue
            data=r.pointer(children+0x18)
            count,capacity,values=struct.unpack('<IIQ',r.read(data,16))
            if count>capacity:raise LiveSnapshotError('invalid_scene_child_header',r.stage)
            if count>self.budgets.max_children_per_node:raise LiveSnapshotError('scene_child_budget_exceeded',r.stage)
            if count:
                if values<4096 or values%8:raise LiveSnapshotError('invalid_scene_child_array',r.stage)
                pointers=struct.unpack('<%dQ'%count,r.read(values,count*8))
                if any(p<4096 or p%8 for p in pointers):raise LiveSnapshotError('invalid_scene_child',r.stage)
                if len(seen)+len(queue)+count>self.budgets.max_scene_nodes:raise LiveSnapshotError('scene_node_budget_exceeded',r.stage)
                queue.extend(pointers)
        return (layers[0] if layers else None),seen

    def _vector(self,r,address):
        begin,end,capacity=struct.unpack('<3Q',r.read(address,24))
        if not any((begin,end,capacity)):return []
        if begin<4096 or begin%4 or not begin<=end<=capacity or (end-begin)%4 or (capacity-begin)%4:
            raise LiveSnapshotError('invalid_inscription_vector',r.stage)
        count=(end-begin)//4
        if count>self.budgets.max_cards:raise LiveSnapshotError('choice_item_budget_exceeded',r.stage)
        if (capacity-begin)//4>self.budgets.max_cards:raise LiveSnapshotError('choice_capacity_budget_exceeded',r.stage)
        values=list(struct.unpack('<%di'%count,r.read(begin,count*4))) if count else []
        if any(v<=0 for v in values):raise LiveSnapshotError('inscription_id_outside_positive_signed32',r.stage)
        return values

    def snapshot(self,*,retries=0):
        if type(retries) is not int or not 0<=retries<=self.budgets.max_retries:raise ValueError('retry outside explicit budget')
        errors=[];calls=0;bytes_read=0
        for i in range(retries+1):
            r=_Reader(self.callback,self.budgets);r.calls,r.bytes=calls,bytes_read
            try:
                self._code(r);self._roots(r);layer,nodes=self._scene(r)
                status='not_rog_scene';state=None
                if layer:
                    r.stage='rog_inscription_choice';popup=r.pointer(layer+self.layout['popup_in_RogLayer'],allow_null=True)
                    status='not_inscription_choice_popup'
                    if popup:
                        if popup not in nodes:raise LiveSnapshotError('inscription_popup_not_in_scene',r.stage)
                        if r.pointer(popup)!=self.base+self.layout['popup_vptr']:raise LiveSnapshotError('unexpected_inscription_popup_vptr',r.stage)
                        candidates=self._vector(r,popup+self.layout['candidates']);selected=self._vector(r,popup+self.layout['selected'])
                        required=struct.unpack('<i',r.read(popup+self.layout['required_count'],4))[0]
                        if required!=1:raise LiveSnapshotError('required_count_outside_proven_Rog_path',r.stage)
                        if len(selected)>required or any(v not in candidates for v in selected):raise LiveSnapshotError('selected_not_subset_or_over_required',r.stage)
                        state={'candidate_inscription_config_ids':candidates,'selected_inscription_config_ids':selected,
                               'required_count_raw':required,'candidate_count':len(candidates),'selected_count':len(selected),
                               'scope':'stable client popup template IDs only; no name/UID/ownership or recommended action',
                               'server_response_received_verified':False,'server_or_main_account_isolation_verified':False}
                        status='completed'
                r.verify_window();self._code(r);self._roots(r)
                result={'status':status,'attempts':i+1,'reads':{'calls':r.calls,'bytes':r.bytes},
                        'sources':{'decoder_sha256':SOURCE_SHA256,'layout_sha256':LAYOUT_SHA256},
                        'consistency':'every observed data region reread and selected code/GOT roots checked again; not atomic/ABA proof',
                        'names_UIDs_or_main_inventory_read':False,'game_or_process_functions_called':False}
                if state is not None:
                    result['state']=state;result['public_state_sha256']=sha256(json.dumps(state,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
                return result
            except _Torn as exc:
                errors.append({'code':exc.code,'stage':exc.stage})
                if i<retries:calls,bytes_read=r.calls,r.bytes;continue
                status='torn'
            except LiveSnapshotError as exc:
                errors.append({'code':exc.code,'stage':exc.stage});status='error'
            return {'status':status,'attempts':i+1,'errors':errors,'reads':{'calls':r.calls,'bytes':r.bytes},
                    'sources':{'decoder_sha256':SOURCE_SHA256,'layout_sha256':LAYOUT_SHA256},'partial_state_returned':False}

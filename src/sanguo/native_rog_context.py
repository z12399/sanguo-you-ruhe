"""Observed Common fields plus a frozen RoleExp snapshot, not full Common.Load.

This module accepts an existing public snapshot; it provides no live reader.
Only two attributed numbers are projected into the isolated native Common ABI.
All three actual Rog getters and the RoleExp loader execute original code.
"""

from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import xml.etree.ElementTree as ET

from .native_battle import NativeBattle, _guard_mutation
from .native_oracle import NativeOracleError


SOURCE_SHA256=sha256(Path(__file__).read_bytes()).hexdigest()
DECODER_SHA256="208a9344e4338cf6529b103e6a8a2417b14c384cd88126bd4a90e6c0827034cd"
LAYOUT_SHA256="6e63e26fe1c1b5e0157ddbf23c825b19a82326ef123f5b4fba2c74fd6f5d9c96"
LIBRARY_SHA256="31ee9c660dfabc1e324d89e23dcdbf4e2c4cb44eb49e5c0cd6c2079c2c0a1e4a"
ROLE_FIELDS=("exp","ap","cost","slot","hp")
GETTERS={"player_level":0xA1FD34,"wall_hp":0xA1FE40,"max_cost":0xA1FEE4}


def _i32(value):
    value&=0xFFFFFFFF
    return value if value<1<<31 else value-(1<<32)


def validate_context_capture(capture,input_source):
    if not isinstance(input_source,dict) or input_source.get("kind") not in {"synthetic_offline_fixture","observed_client_cache_projection"} or not input_source.get("description"):
        raise NativeOracleError("Typed Rog projection requires an explicit attributed synthetic/cache source")
    if not isinstance(capture,dict) or capture.get("kind")!="live_Rog_client_cache_snapshot" or capture.get("status")!="completed":
        raise NativeOracleError("Rog projection requires a complete public cache snapshot")
    if "private_diagnostics" in capture:
        raise NativeOracleError("Use the public snapshot projection; private identifiers are not context inputs")
    expected={"decoder_sha256":DECODER_SHA256,"layout_evidence_sha256":LAYOUT_SHA256,"frozen_library_sha256":LIBRARY_SHA256}
    if capture.get("sources")!=expected:
        raise NativeOracleError("Unrecognized Rog decoder/library/layout source binding")
    state=capture.get("state")
    if not isinstance(state,dict) or state.get("server_response_received_verified") is not False:
        raise NativeOracleError("Rog cache must retain its unverified server-reception scope")
    fingerprint=sha256(json.dumps(state,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
    if fingerprint!=capture.get("public_state_sha256"):
        raise NativeOracleError("Rog public state hash differs from supplied fields")
    progress=state.get("progression",{}).get("progress_raw")
    common=state.get("common",{})
    if common.get("status")!="observed_selected_client_values" or not isinstance(common.get("selected_values"),dict):
        raise NativeOracleError("Observed Common numbers are missing/uninitialized; no values are defaulted")
    values=common["selected_values"]
    base,step=values.get("RogPlayerLevel"),values.get("RogPlayerLevelUp")
    if any(type(v) is not int for v in (progress,base,step)):
        raise NativeOracleError("Progress/base-level/level-step must be exact signed32 integers")
    if not 0<=progress<1<<31 or not 1<=base<=90 or not 1<=step<1<<31:
        raise NativeOracleError("Rog typed projection supports nonnegative signed32 progress, base1..90 and positive signed32 interval")
    return {"progress_raw":progress,"RogPlayerLevel":base,"RogPlayerLevelUp":step,
            "public_state_sha256":fingerprint,"input_source":deepcopy(input_source),
            "server_response_received_verified":False,"progress_zero_may_be_constructor_default":progress==0}


class NativeRogContext(NativeBattle):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.rog_role_exp=None
        self.rog_context_common=None
        self.rog_context_active=None
        self.rog_context_reads=[]
        self.rog_context_denied_reads=[]
        self.rog_context_results=[]
        self.rog_manager=None
        common=self.oracle.symbols["_ZZN12CommonConfig8instanceEvE9_instance"]
        def observe(machine,access,address,size,value,context):
            if self.rog_context_active is None or not (address<common+680 and address+size>common):return
            offset=address-common
            allowed={*range(0x268,0x26C),*range(0x280,0x284),672}  # original Common C++ guard byte
            if any(byte not in allowed for byte in range(offset,offset+size)):
                if len(self.rog_context_denied_reads)>=1000:raise NativeOracleError("Common denied-read budget exceeded")
                self.rog_context_denied_reads.append({"getter":self.rog_context_active,"offset":hex(offset),"bytes":size,
                    "pc_va":hex(machine.reg_read(self.oracle.regs.UC_ARM64_REG_PC)-self.oracle.BASE)})
                raise NativeOracleError("Rog getter read unprojected Common field; no context result accepted")
            if len(self.rog_context_reads)>=1000:raise NativeOracleError("Common read-observer budget exceeded")
            self.rog_context_reads.append({"getter":self.rog_context_active,"offset":hex(offset),"bytes":size,
                "pc_va":hex(machine.reg_read(self.oracle.regs.UC_ARM64_REG_PC)-self.oracle.BASE)})
        self.oracle.uc.hook_add(self.oracle.uc_api.UC_HOOK_MEM_READ,observe,begin=common,end=common+679)

    @_guard_mutation
    def load_role_exp(self):
        if self.rog_role_exp is not None:raise NativeOracleError("RoleExp is already initialized")
        raw=self.provider.read("ExpConfig.xml",reason="Rog_RoleExp_source")
        root=ET.fromstring(raw)
        rows=[]
        for index,node in enumerate(root):
            if node.tag!="Level":raise NativeOracleError("Unsupported RoleExp source child")
            row={"index":index,"raw_attributes":dict(node.attrib),"source_node_path":"/"+root.tag+"[1]/Level["+str(index+1)+"]"}
            for field in ROLE_FIELDS:
                if field not in node.attrib:raise NativeOracleError("Missing RoleExp field; native0 default is not a source fact")
                value=int(node.attrib[field])
                if str(value)!=node.attrib[field].strip() or not -(1<<31)<=value<1<<31:raise NativeOracleError("RoleExp field outside canonical signed32")
                row[field]=value
            rows.append(row)
        if not rows:raise NativeOracleError("Empty RoleExp source")
        if self.config is None:self.initialize_config()
        self._call(0xA36F3C,self.config,self.oracle.cpp_string("ExpConfig.xml"),instruction_limit=100_000_000)
        begin,end,capacity=[self.oracle.read64(self.config+n) for n in (0x168,0x170,0x178)]
        if end<begin or capacity<end or (end-begin)%20 or (end-begin)//20!=len(rows):raise NativeOracleError("Original RoleExp vector differs from source count/layout")
        for row in rows:
            pointer=self._call(0xA3CDE4,self.config,row["index"])
            if pointer!=begin+20*row["index"]:raise NativeOracleError("Original getRoleExp positional lookup differs")
            actual={field:self.oracle.read32(pointer+4*i,signed=True) for i,field in enumerate(ROLE_FIELDS)}
            if actual!={field:row[field] for field in ROLE_FIELDS}:raise NativeOracleError("Original RoleExp row differs from all five source fields")
        self.loaded.append("ExpConfig.xml")
        self.rog_role_exp={"passed":True,"source_bytes":len(raw),"source_sha256":sha256(raw).hexdigest(),
            "manifest_sha256":self.provider.manifest_sha256,"rows":rows,"row_count":len(rows),
            "original_loader_va":"0xa36f3c","lookup_va":"0xa3cde4","stride_bytes":20,
            "lookup_key":"native positional index; XML lv string is not parsed into a key",
            "live_ExpConfig_equivalence_verified":False}
        return deepcopy(self.rog_role_exp)

    def _prepare_common_projection(self,source):
        common=self.oracle.symbols["_ZZN12CommonConfig8instanceEvE9_instance"]
        guard=self.oracle.symbols["_ZGVZN12CommonConfig8instanceEvE9_instance"]
        if self.rog_context_common is None:
            if self._call("__cxa_guard_acquire",guard)!=1:raise NativeOracleError("Fresh isolated Common guard was already initialized")
            self._call(0xA46258,common)
            self._call("__cxa_guard_release",guard)
            if self.oracle.uc.mem_read(guard,1)[0]&1!=1:raise NativeOracleError("Common C++ ABI guard release did not initialize")
            self.rog_context_common=common
            self.rog_manager=self.oracle.allocate(56)
            self._call(0xA1F818,self.rog_manager)
            self.boundaries.append({"kind":"typed_observed_Common_numeric_ABI_projection",
                "constructor_va":"0xa46258","guard":"existing single-thread C++ ABI acquire/release",
                "projected_fields":{"0x268":"RogPlayerLevel","0x280":"RogPlayerLevelUp"},
                "full_CommonConfig_Load_executed":False,"unprojected_common_fields":"native constructor values; forbidden query dependencies"})
        for offset,key in ((0x268,"RogPlayerLevel"),(0x280,"RogPlayerLevelUp")):
            self.oracle.write32(common+offset,source[key])
            if self.oracle.read32(common+offset,signed=True)!=source[key]:raise NativeOracleError("Typed Common ABI projection readback differs")

    def _observed_getter(self,name,va,progress):
        self.rog_context_active=name
        try:return _i32(self._call(va,self.rog_manager,progress)&0xFFFFFFFF)
        finally:self.rog_context_active=None

    @_guard_mutation
    def project_context(self,capture,*,input_source):
        source=validate_context_capture(capture,input_source)
        if self.rog_role_exp is None:raise NativeOracleError("Context requires fully validated original RoleExp loader")
        self._prepare_common_projection(source)
        start=len(self.rog_context_reads)
        values={name:self._observed_getter(name,va,source["progress_raw"]) for name,va in GETTERS.items()}
        index=max(0,min(values["player_level"],len(self.rog_role_exp["rows"])-1))
        row=self.rog_role_exp["rows"][index]
        if values["wall_hp"]!=row["hp"] or values["max_cost"]!=row["cost"]:
            raise NativeOracleError("Rog context HP/cost differ from original lookup/source row")
        reads=deepcopy(self.rog_context_reads[start:])
        for getter in GETTERS:
            if {r["offset"] for r in reads if r["getter"]==getter}!={"0x268","0x280","0x2a0"}:
                raise NativeOracleError("Expected two Common read dependencies not observed for each getter")
        result={"kind":"conditional_native_Rog_context_projection","source":source,"native":values,
            "RoleExp_index":index,"RoleExp_row":deepcopy(row),"RoleExp_slot_is_Rog_deployment_limit":None,
            "native_common_reads":reads,"manifest_sha256":self.provider.manifest_sha256,
            "RoleExp_source_sha256":self.rog_role_exp["source_sha256"],"full_CommonConfig_Load_executed":False,
            "server_response_received_verified":False,"live_ExpConfig_equivalence_verified":False,"DerivedVerified":False,
            "scope":"Conditional operation from observed/synthetic Common numbers and specified frozen RoleExp snapshot; no live/server context equivalence inferred"}
        self.rog_context_results.append(result)
        return deepcopy(result)

    def receipt(self):
        result=super().receipt()
        result["executor_sources"]["native_rog_context_sha256"]=SOURCE_SHA256
        result["Rog_context_projection"]={"RoleExp":deepcopy(self.rog_role_exp),"results":deepcopy(self.rog_context_results),
            "all_Common_reads":deepcopy(self.rog_context_reads),"full_CommonConfig_Load_executed":False,
            "denied_Common_reads":deepcopy(self.rog_context_denied_reads),
            "account_or_device_operations":False,"active_RoleExp_equivalence_claimed":False}
        return result

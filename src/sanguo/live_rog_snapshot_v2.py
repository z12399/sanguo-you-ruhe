"""Bounded read-callback-only projection of the client's Rog cache.

No ADB, UI, account access, process function call or writes are provided here.
Stable native cache bytes do not prove reception of a successful server reply.
Names are never read; raw identifiers and unbound fields require private mode.
V2 retains the original Deck slot vector, including source-proven empty0.
Negative or oversized identifiers are not silently reinterpreted as sentinels.
"""

from dataclasses import asdict, dataclass
from hashlib import sha256
import json
import math
from pathlib import Path
import struct


LIBRARY_SHA256="31ee9c660dfabc1e324d89e23dcdbf4e2c4cb44eb49e5c0cd6c2079c2c0a1e4a"
CLIENT_GLOBAL,CLIENT_GUARD,CLIENT_GOT,CLIENT_GUARD_GOT=0x126D590,0x126F0B0,0x125AA50,0x1254490
COMMON_GLOBAL,COMMON_GUARD,COMMON_GOT,COMMON_GUARD_GOT=0x126FBC0,0x126FE60,0x1253A10,0x1253130
ROG_OFFSET,ROG_BYTES,CLIENT_BYTES=0xFB8,0x248,6944
EVIDENCE=Path(__file__).resolve().parents[2]/"evidence/native-live-rog-layout-v2-0433-20261031.json"
EVIDENCE_SHA256="b3b24733d9c981d544c9e0fa3a82f78212928b7c3538d1997bf6207a1d94905f"
SOURCE_SHA256=sha256(Path(__file__).read_bytes()).hexdigest()
CARD_INT_OFFSETS={"id":8,"level":0x14,"exp":0x18,"stars":0x1C,"bless":0x20,
                  "inscription":0x24,"rune":0x28,"skin":0x2C,"evolve":0x30,"lucky":0x34}


class RogSnapshotError(ValueError):
    def __init__(self,code,stage):
        super().__init__(code)
        self.code,self.stage=code,stage


class _Torn(RogSnapshotError):
    pass


@dataclass(frozen=True)
class RogSnapshotBudgets:
    max_pool_cards:int=1024
    max_opaque_vector_items:int=2048
    max_cards_per_deck:int=128
    max_read_calls:int=4096
    max_read_bytes:int=4194304
    max_retries:int=2

    def __post_init__(self):
        for name,value in asdict(self).items():
            if type(value) is not int or value<(0 if name=="max_retries" else 1):
                raise ValueError("Integer positive budgets required; retry budget may be0")


class _Reader:
    def __init__(self,callback,budgets):
        self.callback,self.budgets=callback,budgets
        self.calls,self.byte_count=0,0
        self.regions,self.forbidden={},[]
        self.stage="library_validation"

    def read(self,address,size,*,observe=True):
        if type(address) is not int or type(size) is not int or address<4096 or size<0 or address+size>=1<<64:
            raise RogSnapshotError("invalid_read_range",self.stage)
        if not size:return b""
        if any(address<end and address+size>start for start,end in self.forbidden):
            raise RogSnapshotError("privacy_range_overlap",self.stage)
        if self.calls+1>self.budgets.max_read_calls or self.byte_count+size>self.budgets.max_read_bytes:
            raise RogSnapshotError("read_budget_exceeded",self.stage)
        self.calls+=1;self.byte_count+=size
        try:
            value=self.callback(address,size)
            if not isinstance(value,(bytes,bytearray,memoryview)):raise TypeError()
            raw=bytes(value)
        except Exception:
            raise RogSnapshotError("memory_read_failed",self.stage) from None
        if len(raw)!=size:raise RogSnapshotError("short_memory_read",self.stage)
        if observe and self.regions.setdefault((address,size),raw)!=raw:
            raise _Torn("memory_changed_during_capture",self.stage)
        return raw

    def verify(self):
        self.stage="consistency_check"
        for (address,size),expected in tuple(self.regions.items()):
            if self.read(address,size,observe=False)!=expected:
                raise _Torn("memory_changed_during_capture",self.stage)


class LiveRogStateSnapshotV2:
    """Read a complete stable cache view, never an inferred server-run state."""

    def __init__(self,memory_reader,library_base,*,budgets=None):
        if not callable(memory_reader):raise TypeError("memory_reader must be callable")
        if type(library_base) is not int or library_base<4096 or library_base%4096 or library_base+COMMON_GUARD+8>=1<<64:
            raise ValueError("library_base must be nonzero, page-aligned and bounded")
        self.budgets=budgets if budgets is not None else RogSnapshotBudgets()
        if not isinstance(self.budgets,RogSnapshotBudgets):raise TypeError("budgets must be RogSnapshotBudgets")
        raw=EVIDENCE.read_bytes()
        if sha256(raw).hexdigest()!=EVIDENCE_SHA256:raise ValueError("Rog layout evidence fingerprint mismatch")
        self.evidence=json.loads(raw.decode("utf8"))
        if self.evidence["library_sha256"]!=LIBRARY_SHA256:raise ValueError("Rog layout library binding mismatch")
        self.callback,self.base=memory_reader,library_base

    def _root(self,reader,got,target,guard_got,guard):
        actual=struct.unpack("<Q",reader.read(self.base+got,8))[0]
        guard_actual=struct.unpack("<Q",reader.read(self.base+guard_got,8))[0]
        if actual!=self.base+target or guard_actual!=self.base+guard:
            raise RogSnapshotError("singleton_root_mismatch",reader.stage)
        return actual,bool(reader.read(guard_actual,1)[0]&1)

    def _vector(self,reader,header,stride,limit):
        start,end,capacity=struct.unpack("<3Q",reader.read(header,24))
        if not any((start,end,capacity)):return start,b""
        if start<4096 or start%min(stride,8) or not start<=end<=capacity or (end-start)%stride or (capacity-start)%stride:
            raise RogSnapshotError("invalid_vector_header",reader.stage)
        count=(end-start)//stride
        if count>limit:raise RogSnapshotError("vector_item_budget_exceeded",reader.stage)
        return start,reader.read(start,count*stride)

    def _common(self,reader,private):
        reader.stage="common_cache"
        address,initialized=self._root(reader,COMMON_GOT,COMMON_GLOBAL,COMMON_GUARD_GOT,COMMON_GUARD)
        private["common_address"]=address
        if not initialized:
            return {"status":"not_initialized","selected_values":None,"config_load_verified":False,
                    "server_equivalence_verified":False,"derived_player_level_hp_cost":None}
        values={}
        for item in self.evidence["common_selected_fields"]:
            size=1 if item["type"]=="bool_byte" else 4
            raw=reader.read(address+int(item["object_offset"],16),size)
            values[item["xml_tag"]]=raw[0] if size==1 else struct.unpack("<i",raw)[0]
        return {"status":"observed_selected_client_values","selected_values":values,
                "config_load_verified":False,"server_equivalence_verified":False,
                "derived_player_level_hp_cost":None,
                "scope":"Raw reads; constructed singleton does not prove full Load or a charge/cost formula for this run"}

    def _capture(self,reader,private):
        for item in self.evidence["verification_functions"]:
            raw=reader.read(self.base+int(item["va"],16),item["size_bytes"])
            if sha256(raw).hexdigest()!=item["sha256"]:
                raise RogSnapshotError("library_code_mismatch",reader.stage)
        reader.stage="client_root"
        client,initialized=self._root(reader,CLIENT_GOT,CLIENT_GLOBAL,CLIENT_GUARD_GOT,CLIENT_GUARD)
        private["client_address"]=client
        if not initialized:return None,"client_singleton_not_initialized"
        rog=client+ROG_OFFSET
        private["rog_address"]=rog
        # No other ClientInfo fields, names or string headers may be followed.
        reader.forbidden.extend([(client,rog),(rog+ROG_BYTES,client+CLIENT_BYTES)])
        for index in range(6):
            name=rog+0x90+index*0x48
            reader.forbidden.append((name,name+24))
        reader.stage="rog_header"
        header=reader.read(rog,0x48)
        progression={name:struct.unpack_from("<i",header,int(offset,16))[0]
                     for offset,name in self.evidence["public_scalars"].items()}
        private["all_scalar_fields"]={offset:struct.unpack_from("<i",header,int(offset,16))[0]
            for offset in list(self.evidence["public_scalars"])+self.evidence["private_only_scalars"]}
        private["dates"]={hex(offset):list(struct.unpack_from("<8h",header,offset)) for offset in (0x10,0x34)}
        private["header_raw_48_hex"]=header.hex()
        reader.stage="rog_pool"
        pool_start,pool= self._vector(reader,rog+0x48,64,self.budgets.max_pool_cards)
        aliases,cards={},[]
        private["pool_address"]=pool_start
        private["cards_raw64_hex"]=[]
        for index in range(len(pool)//64):
            raw=pool[index*64:(index+1)*64]
            uid=struct.unpack_from("<Q",raw)[0]
            alias=0 if uid==0 else aliases.setdefault(uid,len(aliases)+1)
            attack,hp=struct.unpack_from("<ff",raw,12)
            if not math.isfinite(attack) or not math.isfinite(hp):
                raise RogSnapshotError("nonfinite_card_float32",reader.stage)
            card={name:struct.unpack_from("<i",raw,offset)[0] for name,offset in CARD_INT_OFFSETS.items()}
            card.update(uid=alias,attack=attack,hp=hp,locked=struct.unpack_from("<H",raw,0x38)[0])
            cards.append({"slot":index,"instance_alias":"pool-card-"+format(index,"04d"),"card":card,
                          "unknown_u16_3a":"private_only","unserialized_tail_3c":"private_only"})
            private["cards_raw64_hex"].append(raw.hex())
        private["card_uid_mapping"]=[{"ordinal":alias,"raw_uid":str(uid)} for uid,alias in aliases.items()]
        reader.stage="opaque_vectors"
        opaque_counts={}
        private["opaque_vectors"]={}
        for offset in (0x60,0x78):
            address,raw=self._vector(reader,rog+offset,4,self.budgets.max_opaque_vector_items)
            key=hex(offset);opaque_counts[key]=len(raw)//4
            private["opaque_vectors"][key]={"address":address,"values":list(struct.unpack("<"+str(len(raw)//4)+"i",raw))}
        reader.stage="decks"
        decks=[];private["deck_opaque_fields"]={}
        for index in range(6):
            address=rog+0x90+index*0x48
            private["deck_opaque_fields"][str(index)]=struct.unpack("<i",reader.read(address+0x18,4))[0]
            strategy=struct.unpack("<q",reader.read(address+0x20,8))[0]
            turn=struct.unpack("<i",reader.read(address+0x28,4))[0]
            vector_address,raw=self._vector(reader,address+0x30,8,self.budgets.max_cards_per_deck)
            ids=list(struct.unpack("<"+str(len(raw)//8)+"q",raw))
            if not 0<=strategy<1<<31 or any(not 0<=identifier<1<<31 for identifier in ids):
                raise RogSnapshotError("deck_identifier_outside_proven_domain",reader.stage)
            private["deck_opaque_fields"][str(index)]={"field_18":private["deck_opaque_fields"][str(index)],
                                                     "card_vector_address":vector_address}
            decks.append({"deck_alias":"deck-"+str(index),"card_ids":ids,"strategy_id":strategy,
                          "strategy_start_turn":turn,"name":"not_read","field_18":"private_only",
                          "slots":[{"slot":slot,"raw_identifier":identifier,
                              "kind":"empty" if identifier==0 else "card_id",
                              "card_id":None if identifier==0 else identifier} for slot,identifier in enumerate(ids)],
                          "active_card_ids":[identifier for identifier in ids if identifier>0],
                          "strategy_projection":{"raw_identifier":strategy,"kind":"none" if strategy==0 else "strategy_id",
                              "strategy_id":None if strategy==0 else strategy}})
        current=struct.unpack("<i",reader.read(rog+0x240,4))[0]
        if not 0<=current<6:raise RogSnapshotError("current_deck_index_outside_six",reader.stage)
        common=self._common(reader,private)
        return {"progression":progression,"cards":cards,"decks":decks,"current_deck_index":current,
            "opaque_fields":{"scalar_count":2,"date_count":2,"shorts_per_date":8,
                             "vector_counts":opaque_counts,"values":"private_only; no raw/hash identifiers in public"},
            "common":common,"server_response_received_verified":False,
            "source_state":"observed_stable_client_cache_view; constructor defaults possible; external UI/context required",
            "derived_wall_hp":None,"derived_max_cost":None,"remaining_lives":None,
            "cross_floor_server_transition":None},None

    def snapshot(self,*,includePrivate=False,retries=0):
        if type(includePrivate) is not bool:raise TypeError("includePrivate must be bool")
        if type(retries) is not int or not 0<=retries<=self.budgets.max_retries:raise ValueError("retries outside budget")
        result={"schema_version":"2.0","kind":"live_Rog_client_cache_snapshot",
            "sources":{"decoder_sha256":SOURCE_SHA256,"layout_evidence_sha256":EVIDENCE_SHA256,"frozen_library_sha256":LIBRARY_SHA256},
            "scope":{"read_callback_only":True,"names_read":False,"server_response_received_verified":False,
                     "stability":"two-pass observed equality, not atomicity/ABA proof","game_or_server_validated":False,
                     "uid_policy":"zero remains0; nonzero CardUID mapped to capture-local ordinal; no raw UID/hash or runtime address public"}}
        for attempt in range(retries+1):
            reader=_Reader(self.callback,self.budgets)
            private={"contains_private_data":True,"do_not_publish_or_commit":True,"library_base":self.base}
            try:
                state,reason=self._capture(reader,private)
                reader.verify()
                result.update(status="completed" if state is not None else "not_available",attempts=attempt+1,
                              read_calls=reader.calls,read_bytes=reader.byte_count,code_fingerprint_functions=len(self.evidence["verification_functions"]))
                if state is not None:
                    result["state"]=state
                    result["public_state_sha256"]=sha256(json.dumps(state,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
                else:result["reason"]=reason
                if includePrivate:
                    private["observed_regions"]=[{"address":a,"bytes":n} for a,n in reader.regions]
                    result["private_diagnostics"]=private
                return result
            except RogSnapshotError as failure:
                if not isinstance(failure,_Torn):
                    try:reader.verify()
                    except _Torn as changed:failure=changed
                    except RogSnapshotError:pass
                if isinstance(failure,_Torn) and attempt<retries:continue
                result.update(status="torn" if isinstance(failure,_Torn) else "error",error_code=failure.code,
                              stage=failure.stage,attempts=attempt+1,read_calls=reader.calls,read_bytes=reader.byte_count)
                if includePrivate:result["private_diagnostics"]={"do_not_publish_or_commit":True,"capture_failed":True}
                return result

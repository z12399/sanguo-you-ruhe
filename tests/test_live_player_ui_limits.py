"""Pure fake memory tests; importing this file never opens a live process."""
import importlib.util
import json
from pathlib import Path
import struct
import unittest

ROOT = Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0, str(ROOT / "src"))
from sanguo import live_player_ui_limits as module


class Memory:
    def __init__(self, caps=(124, 8, 7), guard=1):
        self.base = 0x100000000
        self.parts = {}
        self.calls = []
        source = json.loads(module.SOURCE.read_text(encoding="utf8"))
        selected = set(source["verification_function_names"])
        for fn in source["functions"]:
            if fn["name"] in selected:
                self.parts[self.base + fn["va"]] = bytes.fromhex(fn["bytes_hex"])
        for root in source["got_relocations"]:
            self.parts[self.base + int(root["got_va"],16)] = struct.pack("<Q", self.base + int(root["symbol_va"],16))
        self.parts[self.base+module.CLIENT_GUARD] = bytes([guard])
        self.parts[self.base+module.COMMON_GUARD] = bytes([guard])
        self.parts[self.base+module.CLIENT+0x58] = struct.pack("<ii", *caps[:2])
        self.parts[self.base+module.COMMON+0x17C] = struct.pack("<i", caps[2])
        self.mutate = None

    def __call__(self, address, size):
        self.calls.append((address, size))
        raw = self.parts[address]
        if len(raw) != size:
            raise AssertionError("Unexpected read expands the approved domain")
        if self.mutate and self.calls.count((address,size)) == 2:
            return self.mutate(address, raw)
        return raw

    def snapshot(self, **kw):
        return module.PlayerCapSnapshot(self, self.base, **kw).snapshot()


class CapTests(unittest.TestCase):
    def test_three_fields_and_signed_min8(self):
        m=Memory((124,12,7)); result=m.snapshot()
        self.assertEqual(result["status"],"completed")
        self.assertEqual(result["state"]["standard_deck_UI_signed_min8"],8)
        self.assertEqual(result["state"]["standard_deck_unlocked_slots_raw"],12)
        self.assertEqual(result["reads"]["calls"],24)
        self.assertEqual(result["consistency"]["regions"],12)
        self.assertIsNone(result["scope"]["player_legal"])

    def test_raw_signed_zero_negative_are_not_defaulted(self):
        for caps in [(0,0,0),(-1,-2,-3),(-(1<<31),(1<<31)-1,1)]:
            r=Memory(caps).snapshot()
            self.assertEqual(r["status"],"completed")
            self.assertEqual(r["state"]["standard_deck_max_cost"],caps[0])
            self.assertEqual(r["state"]["standard_deck_UI_signed_min8"],min(caps[1],8))
            self.assertFalse(r["state"]["positive_cap_rule_domain"])

    def test_all_256_byte_guard_patterns_only_bit0(self):
        for guard in range(256):
            m=Memory(guard=guard);r=m.snapshot()
            self.assertEqual(r["status"],"completed" if guard&1 else "error")
            guard_reads=[size for address,size in m.calls if address in (m.base+module.CLIENT_GUARD,m.base+module.COMMON_GUARD)]
            self.assertTrue(guard_reads)
            self.assertTrue(all(size==1 for size in guard_reads))

    def test_guard_does_not_prove_loaded_config_or_login(self):
        r=Memory().snapshot()
        self.assertFalse(r["scope"]["loaded_CommonConfig_manifest_verified"])
        self.assertFalse(r["scope"]["authenticated_login_or_account_session_verified"])
        self.assertFalse(r["scope"]["server_acceptance_verified"])

    def test_Common_guard_must_also_be_initialized(self):
        m=Memory();m.parts[m.base+module.COMMON_GUARD]=b"\xfe"
        r=m.snapshot()
        self.assertEqual(r["error"]["code"],"Common_guard_bit0_unset")
        self.assertNotIn((m.base+module.CLIENT+0x58,8),m.calls)
        self.assertNotIn("state",r)

    def test_code_tamper_rejected_before_field_read(self):
        m=Memory(); first=next(iter(m.parts));m.parts[first]=b"\0"*len(m.parts[first])
        r=m.snapshot();self.assertEqual(r["error"]["code"],"code_fingerprint_mismatch")
        self.assertNotIn("state",r);self.assertNotIn((m.base+module.CLIENT+0x58,8),m.calls)

    def test_root_mismatch_rejected(self):
        m=Memory();source=json.loads(module.SOURCE.read_text(encoding="utf8"));root=source["got_relocations"][0]
        m.parts[m.base+int(root["got_va"],16)]=struct.pack("<Q",m.base+123)
        r=m.snapshot();self.assertEqual(r["error"]["code"],"root_GOT_mismatch");self.assertNotIn("state",r)

    def test_every_consumed_region_is_fenced(self):
        pristine=Memory()
        for changed in pristine.parts:
            m=Memory()
            m.mutate=lambda address,raw,changed=changed: bytes([raw[0]^1])+raw[1:] if address==changed else raw
            r=m.snapshot();self.assertEqual(r["error"]["code"],"torn_capture");self.assertNotIn("state",r)

    def test_short_wrong_type_exception_no_sensitive_message(self):
        for mode in ("short","type","exception"):
            m=Memory()
            def read(address,size):
                if address==m.base+module.CLIENT+0x58:
                    if mode=="short":return b""
                    if mode=="type":return "sensitive text"
                    raise RuntimeError("sensitive text")
                return m(address,size)
            r=module.PlayerCapSnapshot(read,m.base).snapshot()
            self.assertEqual(r["status"],"error");self.assertNotIn("state",r)
            self.assertNotIn("sensitive",json.dumps(r))

    def test_budget_and_bad_inputs(self):
        m=Memory();r=m.snapshot(max_read_calls=1)
        self.assertEqual(r["error"]["code"],"read_budget_exceeded")
        r=Memory().snapshot(max_read_bytes=1);self.assertEqual(r["error"]["code"],"read_budget_exceeded")
        for base in (True,0,12345,(1<<64)-4096):
            with self.assertRaises(ValueError):module.PlayerCapSnapshot(m,base)
        with self.assertRaises(TypeError):module.PlayerCapSnapshot(None,m.base)

    def test_public_no_identity_addresses_or_private_raw(self):
        m=Memory();r=m.snapshot();text=json.dumps(r,allow_nan=False)
        for key in ("UID","playerid","serverid","rolelevel","address","private_diagnostics","bytes_hex"):
            self.assertNotIn(key,text)
        self.assertNotIn(str(m.base),text)
        # Exact approved domain: only source function ranges, four pointers,
        # two guard bytes and the twelve scalar bytes; fake map rejects more.
        self.assertEqual(set(m.calls),{(a,len(v)) for a,v in m.parts.items()})


if __name__ == "__main__":unittest.main(verbosity=2)

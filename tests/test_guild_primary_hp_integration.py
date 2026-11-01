"""Host-only integration. No Unicorn instance/ELF or disk allow=true file."""
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace
import unittest
from sanguo._guild_boss import service,io,runtime,primary_hp as L,primary_hp_native as N
import test_guild_boss_t_parameters as old


class GateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        class Helper(old.GuildBossTParameterTests):pass
        import uuid
        Helper.fixtures=old.context.ROOT/'outputs'/('primary-hp-host-'+uuid.uuid4().hex)
        Helper.fixtures.mkdir();Helper.case_no=0;cls.helper=Helper('runTest')
    def fixture(self):
        d,oldpath,_,plan,request=self.helper.fixture(old.CONTROL)
        plan.update(kind='root_Guild1101_primary_hp_plan_v1',experimental_profile=deepcopy(N.PROFILE))
        p=d/'experimental-plan.json';runtime.save_new(p,plan)
        return p,plan,request
    def test_normal_and_experimental_check_same_complete_input(self):
        a=service.check(old.CONTROL);b=service.check(old.CONTROL,experimental_primary_hp=True)
        self.assertNotIn('experimental_profile',a)
        self.assertEqual({k:b[k]for k in a},a);self.assertEqual(b['experimental_profile'],N.PROFILE)
        with self.assertRaisesRegex(ValueError,'conditional_Auto_only'):
            service.check(old.REC,experimental_primary_hp=True)
    def test_actual_runtime_new_plan_and_exact_RAM_auth(self):
        p,plan,req=self.fixture()
        self.assertEqual(runtime.load_plan(p)[1],req)
        def accepted(a):a.update(kind='root_authorized_Guild1101_primary_hp_v1',experimental_profile=deepcopy(N.PROFILE))
        self.helper.with_RAM_auth(p,plan,req,alter=accepted)
        self.helper.with_RAM_auth(p,plan,req,expect_error='root_exact_native_authorization_required')
    def test_missing_source_or_wrong_profile_rejected(self):
        z,zplan,_=self.fixture();zplan['budgets']['checkpoint_replays']=0;zplan['maximum_native_ends']=1
        zero=z.parent/'bad-CP0-plan.json';runtime.save_new(zero,zplan)
        with self.assertRaisesRegex(ValueError,'full_cold_CP_required_before_native'):runtime.load_plan(zero)
        p,plan,req=self.fixture()
        plan['source_pins']=plan['source_pins'][1:]
        q=p.parent/'bad-source-plan.json';runtime.save_new(q,plan)
        with self.assertRaisesRegex(ValueError,'complete_v4_primary_HP_source_gate'):runtime.load_plan(q)
        for k,v in [('schema_version',True),('maximum_sidecar_events',200000.0)]:
            with self.subTest(k=k):
                x=deepcopy(N.PROFILE);x[k]=v
                with self.assertRaises(ValueError):N.validate_profile(x)


class FakeUC:
    def __init__(self):self.memory={};self.regs={};self.hooks=[]
    def reg_read(self,k):return self.regs.get(k,0)
    def mem_read(self,a,n):return bytes(self.memory.get(a+i,0)for i in range(n))
    def put(self,a,b):self.memory.update({a+i:v for i,v in enumerate(b)})
    def hook_add(self,*args,**kwargs):self.hooks.append((args,kwargs));return len(self.hooks)


class TapTests(unittest.TestCase):
    def fake(self):
        uc=FakeUC();names=['X0','X1','W0','W1','W2','W3','PC','SP','LR']
        regs=SimpleNamespace(**{'UC_ARM64_REG_'+k:k for k in names})
        o=SimpleNamespace(uc=uc,regs=regs,uc_api=SimpleNamespace(UC_HOOK_CODE=1),BASE=0x10000000,
            allocations={0x20001000:0x190},freed_allocations={},listeners=[])
        o.register_readonly_memory_listener=lambda t:o.listeners.append(t)
        o.read32=lambda p,signed=False:int.from_bytes(uc.mem_read(p,4),'little',signed=signed)
        o.read64=lambda p:int.from_bytes(uc.mem_read(p,8),'little')
        e=SimpleNamespace(oracle=o,logic=0x20004000)
        original={'active':True,'step':1,'by_pointer':{hex(0x20001000):'primary'},'next_id':99,'events':[{'id':98,'kind':'unchanged'}]}
        observer=SimpleNamespace(battle=e,state=original)
        journal=SimpleNamespace(rows=[]);journal.save=lambda k,v:journal.rows.append((k,deepcopy(v)))
        gate=SimpleNamespace(check=lambda:None)
        t=N.Tap(observer,gate,journal,N.PROFILE)
        s=t.state;L.bind_before_original_ctor(s,primary_pointer=0x20001000,generation=1,source_Card_pointer=0x20000100,
            original_up_vector_slot=0,constructor_event_ref={'fixture':True},owner_player=0x20000200)
        s['collector']['binding_verified']=True
        s['collector']['expected']={'logic':0x20004000,'up_vector':0x20000080,'position':0,
            'source_Card_pointer':0x20000100,'source_Card_id':586}
        s['collector']['up_owner']=0x20000200
        uc.put(0x20001000,(0x20000200).to_bytes(8,'little'));uc.put(0x20001048,(586).to_bytes(4,'little'))
        uc.put(0x20001084,(500000000).to_bytes(4,'little',signed=True));uc.put(0x2000108c,(500000000).to_bytes(4,'little',signed=True))
        uc.put(0x20001094,(0).to_bytes(4,'little'))
        return t,uc,e,original,journal
    def event(self,t,uc,*,api,entry,pc,lr,sp,request=None):
        uc.regs.update(PC=t.o.BASE+pc,LR=t.o.BASE+lr,SP=sp,W1=0,W0=0)
        if entry:
            row={'id':1 if api=='resetAttribute'else 3,'kind':'api_entry','api':api,
                 'target_before':{'instance':'primary'},'request_signed32':request}
        else:row={'id':2 if api=='resetAttribute'else 4,'entry_id':1 if api=='resetAttribute'else 3,'kind':'api_return','api':api}
        t.original_event(row)
    def test_clamp_then_first_effect_per_write_and_old_state_unchanged(self):
        t,uc,e,original,j=self.fake();saved=deepcopy(original);p=0x20001000
        self.event(t,uc,api='resetAttribute',entry=True,pc=0x9deda4,lr=0xa099d4,sp=0x40000000)
        uc.regs.update(PC=t.o.BASE+0x9dee70,SP=0x3fffffd0)
        t.guest_memory(uc,0,p+0x84,4,131274920,None)
        uc.put(p+0x84,(131274920).to_bytes(4,'little',signed=True));t.code(uc,t.o.BASE+0x9dee74,4,None)
        self.event(t,uc,api='resetAttribute',entry=False,pc=0xa099d4,lr=0xa099d4,sp=0x40000000)
        self.event(t,uc,api='receiveDamage',entry=True,pc=0x9dd05c,lr=0x9fc098,sp=0x40000000,request=1000)
        uc.regs.update(PC=t.o.BASE+0x9dd0b8,SP=0x3fffffb0)
        t.guest_memory(uc,0,p+0x84,4,131273920,None)
        uc.put(p+0x84,(131273920).to_bytes(4,'little',signed=True));t.code(uc,t.o.BASE+0x9dd0bc,4,None)
        self.event(t,uc,api='receiveDamage',entry=False,pc=0x9fc098,lr=0x9fc098,sp=0x40000000)
        raw=t.snapshot_terminal_unsealed();ans=N.project_completed(raw,whole_CP_equal=True,source_pins_current=True,raw_saved_before_projection=True)
        self.assertEqual(ans['certified_selected_primary_available_HP_damage'],1000)
        self.assertEqual(original,saved);self.assertEqual(len(raw['ledger']['writes']),2)
        self.assertTrue(j.rows);self.assertEqual(len(uc.hooks),1) # code only; no second memory hook
    def test_restore_reads_replaced_dictionary_and_logs_outside_it(self):
        t,uc,e,original,j=self.fake();cold=deepcopy(t.state)
        t.suspended=True;token=t.before_host_write(0x20001084,b'\0'*4)
        self.assertIsNone(token);self.assertEqual(t.state,cold)
        setattr(e,L.STATE,deepcopy(cold));t.suspended=False
        self.assertIs(t.state,getattr(e,L.STATE));self.assertIsNot(t.state,cold)
        self.assertEqual(j.rows[-1][0],'original_restore_write_outside_damage_window')


if __name__=='__main__':unittest.main()

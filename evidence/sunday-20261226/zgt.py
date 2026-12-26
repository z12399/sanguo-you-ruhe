"""電腦端半回合追蹤 1101。import 後用 trace(cards, seed)"""
import os,sys,json
sys.path[:0]=['E:/sanguo-you-ruhe/src','E:/sanguo-you-ruhe/outputs/claude-hh1224/tools/phone-native']
os.chdir('E:/sanguo-you-ruhe');sys.stdout.reconfigure(encoding='utf8')
import trace_guild as T;G=T.G
TPL=json.loads(open('outputs/cx18/g21template/cases.tsv',encoding='utf8').readline().rstrip('\n').split('\t')[-1])
assert G.tape(12200)==TPL['randinfo']['vectorrandom'] or print('亂數帶不同',G.tape(12200)[:8],TPL['randinfo']['vectorrandom'][:8])
def body(cards,seed,sid=11,gate=3):
    b=json.loads(json.dumps(TPL));d=b['playerinfodown'];d['card']=[dict(c,uid=i+1) for i,c in enumerate(cards)]
    d['strategystartturn']=gate;d['strategy']['id']=sid;b['randinfo']['vectorrandom']=G.tape(seed);return b
def start(bt,cold,cards,seed,sid=11,gate=3):
    bt.restore(cold);b=body(cards,seed,sid,gate);src={'kind':'synthetic','description':'週日邪神追蹤'}
    ex={'side_0x60':{'down':0,'up':0},'card_u16_0x3a':{'down':[0]*len(cards),'up':[0]*5},'dialog_id':0,'random_position':0}
    p=bt.parse_replay_json(b,excluded_fields=ex,input_source=src)
    boss={'producer':'guild_boss_response','response_fields':{'0x14':0,'0x27c':131274920,'0x280':500000000},'expected_card_id':586,'input_source':src}
    bt.initialize_from_replay(p['id'],route='guild_boss_start',max_turns=80,boss_initialization=boss,input_source=src)
    return bt.battle_snapshot()

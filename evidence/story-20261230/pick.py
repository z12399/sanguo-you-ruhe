"""從 pop 檔取隊伍（JSON，給 vf.py 用）：python pick.py 關卡 島 前幾名 起始回合列表"""
import json,sys
f,g,p=json.load(open('outputs/claude-story-1230/pop_%s_%s.json'%(sys.argv[1],sys.argv[2])))
print(json.dumps([[a,s,x] for a,s,q in p[:int(sys.argv[3])] for x in (json.loads(sys.argv[4]) if len(sys.argv)>4 else [q])]))

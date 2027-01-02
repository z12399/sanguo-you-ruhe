import subprocess,re,time,os
def yield_phone():
    """電量 ≥40、溫度狀態 ≤2、手機上沒有別人的模擬，連兩次才放行"""
    f=w=0
    while 1:
        o=subprocess.run(['adb','-s',os.environ['SG_PHONE'],'shell','dumpsys battery | grep level; dumpsys thermalservice | grep -m1 "Thermal Status"; echo busy: $(ps -A -o NAME | grep -cE "^(sgbatch|sgrun|dungeon|gi_sgrun)")'],capture_output=True,text=True,timeout=60,stdin=subprocess.DEVNULL).stdout
        v,T,B=(int(re.search(p,o)[1]) for p in(r'level: (\d+)',r'Status: (\d+)',r'busy: (\d+)'));f=f+1 if v>=40 and T<=2 and B==0 else 0
        if f>=2: return
        w+=1
        if w%40==0: print('等手機空檔',v,T,B,flush=True)
        time.sleep(1.5)

import sys;sys.path.insert(0,'outputs/smash');from zc2 import *
if __name__=='__main__':
  setup();ok=pickle.load(open('outputs/smash/zc-after20.pkl','rb'));st=resample(ok,512,3)
  compare('p21',21,{'原隊':(T,L,P,D,N,H),'鮑第4':(T,L,P,B,D,N,H),'華佗移第4':(T,L,P,H,D,N),'華佗第5南華第6':(T,L,P,D,H,N),'華4南5貂6':(T,L,P,H,N,D),'無南華':(T,L,P,D,H),'無貂蟬':(T,L,P,N,H)},st,512,75000)

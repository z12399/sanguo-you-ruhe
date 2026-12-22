import sys;sys.path.insert(0,'outputs/smash');from zc2 import *
if __name__=='__main__':
  setup();ok=pickle.load(open('outputs/smash/zc-after20.pkl','rb'));st=resample(ok,1024,6)
  o=compare('q21',21,{'華佗移第4':(T,L,P,H,D,N),'鮑第4':(T,L,P,B,D,N,H)},st,1024,78000)

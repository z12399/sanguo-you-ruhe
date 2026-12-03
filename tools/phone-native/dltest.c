// 手機原生可行性測試：載入 libMyGame.so、找到戰鬥函式位址。
#include <dlfcn.h>
#include <stdio.h>
#include <time.h>
int main(int argc,char**argv){
  const char*path=argc>1?argv[1]:"./libMyGame.so";
  struct timespec a,b;clock_gettime(CLOCK_MONOTONIC,&a);
  void*h=dlopen(path,RTLD_NOW|RTLD_LOCAL);
  clock_gettime(CLOCK_MONOTONIC,&b);
  if(!h){printf("dlopen failed: %s\n",dlerror());return 1;}
  printf("dlopen ok in %.3f s\n",(b.tv_sec-a.tv_sec)+(b.tv_nsec-a.tv_nsec)/1e9);
  const char*syms[]={"_ZN11BattleLogic8execTurnEv","_ZN11BattleLogic11isBattleEndEv","_ZN11BattleLogic11initPlayersERKNSt6__ndk16vectorI4CardNS0_9allocatorIS2_EEEES7_iii",0};
  void*exec=dlsym(h,syms[0]);
  for(int i=0;syms[i];i++){void*p=dlsym(h,syms[i]);printf("%s -> %p (base+%#lx)\n",syms[i],p,p&&exec?(unsigned long)((char*)p-(char*)exec+0x9d7424):0);}
  Dl_info info; if(dladdr(exec,&info))printf("load base %p\n",info.dli_fbase);
  return 0;
}

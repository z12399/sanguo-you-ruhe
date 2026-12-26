/* 整體配置的退火（assign.py 用）：決定每張卡裝哪個銘文，讓全部敵陣合計用掉的重置＋刷新最少。
   每支隊有一到多個「量過的點」（那時的銘文、真的勝算）和單張替換表；預測＝離目前配置最近的點，再加上差的幾張的勝算，扣掉 pen[差幾張]。
   一次只重算用到被改卡片的隊，所以比 numpy 版快約 100 倍。用法：anneal <輸入檔> <輸出檔> [只跑第幾個起點，從 0 算]  （格式見 assign.py 的 dump） */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#define MN 200
#define MO 40
#define MS 12
#define MH 1600
#define MP 6000
#define ML 100
static int N, L, H, P, NS, no[MN], nw[MN], isnew[MN]; static uint8_t have[MS][MN][MO], havec[MS][MN]; static float w[ML], LI, SOFT, pen[10];
static int hl[MH], hs[MH + 1], hc[MH][8], hn[MH], at[MP][8]; static float B[MP], D[MP][8][MO];
static int cn[MN], *cl[MN], ls[ML + 1];           /* 每張卡出現在哪些隊；敵陣 l 的隊是 ls[l]..ls[l+1]-1 */
static int ty[MN][MO], NT, tc[400]; static float CK[8];     /* 選項是哪一種銘文（-1＝已經有或沒裝）；同一種缺第幾份的代價 */
static int st[MN]; static float U[MS][MH], E[MS][ML]; static double tot[MS]; static int miss;
static uint64_t rs; static inline uint32_t rnd(void){ rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return (uint32_t)(rs >> 32); } static inline double r01(void){ return rnd() / 4294967296.0; }
static float usef(float x){ float p = 1.f / (1.f + expf(-x)), a = (1 - p) / (p < 1e-3f ? 1e-3f : p); if (a > 1.2f) a = 1.2f; float s = .45f - p; return a + .02f * (1 - p) + SOFT * (s > 0 ? s : 0); }
static float team(int s, int h){
    float bx = 0; int bm = 99, n = hn[h], S[8], lack = 0;
    for (int j = 0; j < n; j++){ int c = hc[h][j]; S[j] = (st[c] == nw[c] || have[s][c][st[c]]) ? st[c] : nw[c]; if (isnew[c] && !havec[s][c]) lack++; }
    for (int q = hs[h]; q < hs[h + 1]; q++){
        int m = 0; float x = B[q]; for (int j = 0; j < n; j++) if (S[j] != at[q][j]){ m++; x += D[q][j][S[j]]; }
        x -= pen[m > 9 ? 9 : m]; if (x > 8) x = 8; if (x < -8) x = -8; if (m < bm || (m == bm && x < bx)){ bm = m; bx = x; } }
    return usef(bx - 4 * lack); }
static void enemy(int s, int l){ float b = 9; for (int h = ls[l]; h < ls[l + 1]; h++) if (U[s][h] < b) b = U[s][h]; tot[s] += w[l] * (b - E[s][l]); E[s][l] = b; }
static void full(void){ miss = 0; for (int k = 0; k < N; k++) miss += st[k] != nw[k]; for (int s = 0; s < NS; s++){ tot[s] = 0; memset(E[s], 0, sizeof E[s]); for (int h = 0; h < H; h++) U[s][h] = team(s, h); for (int l = 0; l < L; l++) enemy(s, l); } }
static double lackc(void){ double x = 0; memset(tc, 0, sizeof(int) * NT); for (int k = 0; k < N; k++){ int y = ty[k][st[k]]; if (y >= 0){ int q = tc[y]++; x += CK[q > 7 ? 7 : q]; } } return x; }
static double J(void){ double m = 0; for (int s = 1; s < NS; s++) m += tot[s]; return (NS > 1 ? .4 * tot[0] + .6 * m / (NS - 1) : tot[0]) + LI * miss + lackc(); }
static int mark[MH], ml[ML], tick, HH[MH], nh, LL[ML], nl;
static void touch(int k){ for (int i = 0; i < cn[k]; i++){ int h = cl[k][i]; if (mark[h] != tick){ mark[h] = tick; HH[nh++] = h; if (ml[hl[h]] != tick){ ml[hl[h]] = tick; LL[nl++] = hl[h]; } } } }
static float su[MS][MH], se[MS][ML]; static double stt[MS];      /* 改之前的值，不採用時直接放回去，不必重算 */
static void keep(void){ for (int s = 0; s < NS; s++){ stt[s] = tot[s]; for (int i = 0; i < nh; i++) su[s][i] = U[s][HH[i]]; for (int i = 0; i < nl; i++) se[s][i] = E[s][LL[i]]; } }
static void back(void){ for (int s = 0; s < NS; s++){ tot[s] = stt[s]; for (int i = 0; i < nh; i++) U[s][HH[i]] = su[s][i]; for (int i = 0; i < nl; i++) E[s][LL[i]] = se[s][i]; } }
static void redo(void){ for (int s = 0; s < NS; s++){ for (int i = 0; i < nh; i++) U[s][HH[i]] = team(s, HH[i]); for (int i = 0; i < nl; i++) enemy(s, LL[i]); } }
int main(int c, char **v){
    FILE *f = fopen(v[1], "r"), *g = fopen(v[2], "w"); if (!f || !g) return 1; long steps; int runs; float hot0, cold; unsigned long long sd;
    if (fscanf(f, "%d %d %d %d %d %f %f %ld %d %f %f %llu", &N, &L, &H, &P, &NS, &LI, &SOFT, &steps, &runs, &hot0, &cold, &sd) != 12 || N > MN || L > ML || H > MH || P > MP || NS > MS) return 2;
    for (int i = 0; i < 10; i++) if (fscanf(f, "%f", pen + i) != 1) return 3;
    if (fscanf(f, "%d", &NT) != 1 || NT > 400) return 3; for (int i = 0; i < 8; i++) if (fscanf(f, "%f", CK + i) != 1) return 3;
    for (int i = 0; i < N; i++){ if (fscanf(f, "%d %d %d", no + i, nw + i, isnew + i) != 3 || no[i] > MO) return 4; for (int o = 0; o < no[i]; o++) if (fscanf(f, "%d", &ty[i][o]) != 1) return 4; }
    for (int i = 0; i < L; i++) if (fscanf(f, "%f", w + i) != 1) return 5;
    for (int s = 0; s < NS; s++) for (int k = 0; k < N; k++){ int x; if (fscanf(f, "%d", &x) != 1) return 6; havec[s][k] = x; for (int o = 0; o < no[k]; o++){ if (fscanf(f, "%d", &x) != 1) return 6; have[s][k][o] = x; } }
    int q = 0; for (int h = 0; h < H; h++){ int np; if (fscanf(f, "%d %d %d", hl + h, hn + h, &np) != 3) return 7; for (int j = 0; j < hn[h]; j++) if (fscanf(f, "%d", &hc[h][j]) != 1) return 7; hs[h] = q;
        for (int i = 0; i < np; i++, q++){ if (fscanf(f, "%f", B + q) != 1) return 8; for (int j = 0; j < hn[h]; j++){ if (fscanf(f, "%d", &at[q][j]) != 1) return 8; for (int o = 0; o < no[hc[h][j]]; o++) if (fscanf(f, "%f", &D[q][j][o]) != 1) return 8; } } }
    hs[H] = q; for (int l = 0; l <= L; l++) ls[l] = H; for (int h = H - 1; h >= 0; h--) ls[hl[h]] = h; for (int l = L - 1; l >= 0; l--) if (ls[l] == H) ls[l] = ls[l + 1];
    for (int h = 0; h < H; h++) for (int j = 0; j < hn[h]; j++) cn[hc[h][j]]++;
    for (int k = 0; k < N; k++){ cl[k] = malloc(sizeof(int) * (cn[k] + 1)); cn[k] = 0; } for (int h = 0; h < H; h++) for (int j = 0; j < hn[h]; j++) cl[hc[h][j]][cn[hc[h][j]]++] = h;
    int C[MN], nc = 0; for (int k = 0; k < N; k++) if (no[k] > 1) C[nc++] = k;
    for (int r = 0; r < runs; r++){
        int fix[MN], best[MN], old[MN], ch[8]; double hot = hot0; for (int k = 0; k < N; k++) if (fscanf(f, "%d", st + k) != 1) return 9; { float z; if (fscanf(f, "%f", &z) != 1) return 9; if (z > 0) hot = z; }
        if (c > 3 && r != atoi(v[3])) continue;
        rs = sd * 1000003ULL + r * 7919ULL + 88172645463325252ULL; for (int i = 0; i < 20; i++) rnd(); full(); double cur = J(), bj = cur; memcpy(best, st, sizeof best); (void)fix;
        for (long it = 0; it < steps; it++){
            double T = hot * pow(cold / hot, (double)it / steps); int n = 0; tick++; nh = nl = 0;
            if (r01() < .3){ int h = rnd() % H, p = hs[h] + rnd() % (hs[h + 1] - hs[h]); for (int j = 0; j < hn[h]; j++) if (st[hc[h][j]] != at[p][j] && r01() < .85) { ch[n] = hc[h][j]; old[n++] = st[hc[h][j]]; st[hc[h][j]] = at[p][j]; } }
            else for (int m = rnd() % 4 ? 1 : 2; m--;){ int k = C[rnd() % nc], o = rnd() % no[k]; if (rnd() % 5 == 0) o = nw[k]; if (o != st[k]){ int d = 0; for (int i = 0; i < n; i++) d |= ch[i] == k; if (!d){ ch[n] = k; old[n++] = st[k]; st[k] = o; } } }
            if (!n) continue; for (int i = 0; i < n; i++){ touch(ch[i]); miss += (st[ch[i]] != nw[ch[i]]) - (old[i] != nw[ch[i]]); } keep(); redo(); double x = J();
            if (x <= cur || r01() < exp((cur - x) / T)){ cur = x; if (x < bj - 1e-7){ bj = x; memcpy(best, st, sizeof best); } }
            else { for (int i = 0; i < n; i++){ miss -= (st[ch[i]] != nw[ch[i]]) - (old[i] != nw[ch[i]]); st[ch[i]] = old[i]; } back(); }
            if (it % 50000 == 49999){ full(); cur = J(); }              /* 清掉累加的誤差 */
        }
        memcpy(st, best, sizeof best); full(); bj = J();                    /* 收尾：逐張試到沒有更好 */
        for (int go = 1; go;){ go = 0; for (int i = 0; i < nc; i++){ int k = C[i], b = st[k], o0 = b; for (int o = 0; o < no[k]; o++) if (o != b){ st[k] = o; full(); double x = J(); if (x < bj - 1e-6){ bj = x; b = o; go = 1; } } st[k] = b; (void)o0; } full(); }
        fprintf(g, "%.5f %.5f %d", bj, tot[0], miss); for (int k = 0; k < N; k++) fprintf(g, " %d", st[k]); fprintf(g, "\n"); }
    fclose(g); return 0; }

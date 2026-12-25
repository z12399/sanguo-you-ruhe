// sgbatch：探地牢用的批次執行器。沿用 tools/phone-native/sgrun.c 的載入、配置器、冷啟動與單場流程，
// 差別只有兩點：(1) 每行案例是「範本」，亂數帶由手機端依 seed 產生並填進 JSON 的 @TAPE@；
// (2) 結果在手機端彙整，每個範本只輸出一行（逐場勝負以 0/1 字串保留，供同種子比較）。
//
// 用法：sgbatch <libMyGame.so> <設定目錄> <templates.tsv> [-j 平行數]
//   設定目錄：boot.txt、config/*.xml。 templates.tsv 每行：seed0 n <sgrun 的 cases.tsv 欄位>
#define main sgrun_main
#include "../../tools/phone-native/sgrun.c"
#undef main

#define TAPE_LEN 256
static u64 mix(u64 *s) {            /* splitmix64 */
    u64 z = (*s += 0x9E3779B97F4A7C15ULL);
    z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL;
    z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL;
    return z ^ (z >> 31);
}

struct result { int32_t t, k, ok, win, over, round, wall_down, wall_up, left_down, left_up; };

static int g_res_fd;

static void fill_tape(struct kase *k, u64 seed) {
    char *at = strstr(k->json, "@TAPE@");
    if (!at) return;                /* 範本自帶亂數帶（比對舊執行器用） */
    size_t head = (size_t)(at - k->json), tail = strlen(at + 6);
    char *out = malloc(head + tail + TAPE_LEN * 4 + 8), *p = out + head;
    memcpy(out, k->json, head);
    u64 s = seed * 0xD1342543DE82EF95ULL + 0x2545F4914F6CDD1DULL;
    for (int i = 0; i < TAPE_LEN; i++) p += sprintf(p, i ? ",%d" : "%d", (int)(mix(&s) % 100) + 1);
    memcpy(p, at + 6, tail + 1);
    k->json = out;
    k->json_len = strlen(out);
}

/* 與 run_case/run_normal 相同的呼叫順序，只改輸出。 */
static void run_quiet(struct kase *k, struct result *r) {
    g_case_path = k->path; g_case_json = (const u8 *)k->json; g_case_json_len = k->json_len;
    u8 *owner = bump(0xB0);
    CALL1(0xAF6A68, owner);
    u8 *spath = cpp_string(k->path);
    if (!(CALL2(0xAF8674, owner, spath) & 1) || *(u32 *)(owner + 0xA0)) fatal("Original RapidJSON rejected complete Replay JSON");
    u8 *replay = bump(0x150);
    CALL1(0x75DFD4, replay);
    if (!(CALL2(0x9CFBC0, replay, owner + 0x48) & 1)) fatal("Original BattleReplay.parseFromJson rejected inputs");
    for (int side = 0; side < 2; side++) {
        u64 pi = (u64)replay + side * 0x68, begin = rd64(pi + 0x48), end = rd64(pi + 0x50);
        if (end - begin != (u64)k->n[side] * 64) fatal("Original Replay Card vector count/stride differs");
        for (int c = 0; c < k->n[side]; c++) {
            int32_t *f = k->cards[side][c].f;
            if (!CALL2(0xA395DC, g_config, f[0])) fatal("Unknown native card ID");
            if (f[3] && !CALL2(0xA38754, g_config, f[3])) fatal("Unknown native blessing skill ID");
            if (f[4] && !CALL2(0xA38754, g_config, f[4])) fatal("Unknown native blessing skill ID");
            if (f[5] && !CALL2(0xA3C284, g_config, f[5])) fatal("Unknown native skin ID");
            u8 *card = bump(0x40);
            CALL1(0x9D2A7C, card);
            CALL7(0x9D2AA4, card, f[0], f[1], f[2], f[3], f[4], f[5]);
            u64 parsed = begin + (u64)c * 64;
            if (rd32s(parsed + 8) != f[0]) fatal("Original Replay Card did not preserve fields");
            CALL1(0x9D341C, parsed); CALL1(0x9D2BB8, parsed); CALL1(0x9D2DC0, parsed);
        }
    }
    CALL1(0xAF6B18, owner);
    u8 *logic = bump(0x160);
    CALL1(0x9D68DC, logic);
    u64 vec[2];
    for (int side = 0; side < 2; side++) {
        u64 pi = (u64)replay + side * 0x68, begin = rd64(pi + 0x48);
        int cnt = k->n[side];
        u8 *data = bump((u64)cnt * 0x40);
        memcpy(data, (void *)begin, (size_t)cnt * 0x40);
        u64 *v = bump(24);
        v[0] = (u64)data; v[1] = (u64)data + cnt * 0x40; v[2] = v[1];
        vec[side] = (u64)v;
    }
    CALL6(0x9D6C88, logic, vec[0], vec[1], -1, -1, -1);
    for (int side = 0; side < 2; side++)
        CALL2(0xA10570, rd64((u64)logic + side * 8), rd32s((u64)replay + side * 0x68 + 0x24));
    CALL2(0x9D91D8, logic, k->max_turns);
    if (rd32s((u64)logic + 0x38) != k->max_turns) fatal("original_normal_maxTurn_readback");
    CALL2(0x9D7010, logic, replay + 0xD0);
    CALL2(0x9D70E4, logic, replay + 0xF0);
    for (int side = 0; side < 2; side++) {
        u64 pi = (u64)replay + side * 0x68, player = rd64((u64)logic + side * 8);
        if (pointer_deque_size(player + 8) != (u64)k->n[side]) fatal("complete_original_deck_count");
        if ((int32_t)CALL1(0xA0B8AC, player) != rd32s(pi + 0x24)) fatal("normal_wall_hp_readback");
        int32_t sid = rd32s(pi + 0x38);
        if (sid) CALL4(0xA1057C, player, sid, rd32s(pi + 0x3C), rd32s(pi + 0x28));
    }
    CALL3(0x9D6F98, logic, replay, replay + 0x68);
    g_active = 1;
    CALL1(0x9D71D8, logic);
    int steps = 0;
    while (!CALL1(0x9D70A4, logic)) {
        if (++steps > MAX_STEPS) fatal("microstep budget exhausted");
        CALL1(0x9D7424, logic);
    }
    u64 down = rd64((u64)logic), up = rd64((u64)logic + 8);
    r->ok = 1;
    r->win = (int)(CALL1(0x9D70AC, logic) & 1);
    r->over = (int)(CALL1(0x9D70BC, logic) & 1);
    r->round = (rd32s((u64)logic + 0x28) + 1) / 2;
    r->wall_down = (int32_t)CALL1(0xA0B8AC, down);
    r->wall_up = (int32_t)CALL1(0xA0B8AC, up);
    r->left_down = (int)(rd64(down + 0x30) + rd64(down + 0x60) + rd64(down + 0x90));
    r->left_up = (int)(rd64(up + 0x30) + rd64(up + 0x60) + rd64(up + 0x90));
}

/* ---- 常駐模式：開機後的堆積、配置表、程式庫資料段先設唯讀；第一次被寫到的頁存原樣並放行，
   每場結束把這些頁抄回、把本場用掉的堆積清零。等同每場重新 fork，但省掉建行程與換頁。 ---- */
#define PG 4096UL
#define MAXDIRTY 20000
struct span { u64 lo, hi; };
static struct span g_span[16];
static int g_nspan, g_ndirty;
static u64 g_dirty[MAXDIRTY];
static u8 *g_save;
static u64 g_cold;

static int save_page(u64 pg) {
    if (g_ndirty >= MAXDIRTY) return 0;
    memcpy(g_save + (u64)g_ndirty * PG, (void *)pg, PG);
    g_dirty[g_ndirty++] = pg;
    return mprotect((void *)pg, PG, PROT_READ | PROT_WRITE) == 0;
}
static void on_write(int sig, siginfo_t *si, void *ctx) {
    u64 pg = (u64)si->si_addr & ~(PG - 1);
    if (sig == SIGSEGV && si->si_code == SEGV_ACCERR)
        for (int i = 0; i < g_nspan; i++)
            if (pg >= g_span[i].lo && pg < g_span[i].hi) {
                for (int j = 0; j < g_ndirty; j++) if (g_dirty[j] == pg) goto bad;   /* 已放行仍出錯＝真的錯 */
                if (save_page(pg)) return;
            }
bad:
    on_fault(sig, si, ctx);
}
static void add_span(u64 lo, u64 hi) {
    lo &= ~(PG - 1); hi = (hi + PG - 1) & ~(PG - 1);
    if (hi <= lo) return;
    if (mprotect((void *)lo, hi - lo, PROT_READ)) fatal("protect failed");
    g_span[g_nspan++] = (struct span){lo, hi};
}
static void persist_init(const char *lib) {
    g_cold = g_cursor;
    g_save = mmap(NULL, MAXDIRTY * PG, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_NORESERVE, -1, 0);
    u64 split = g_cold & ~(PG - 1);
    add_span((u64)g_heap, split);
    save_page(split);                                     /* 冷啟動尾頁：本場會接著用 */
    u64 sh = (u64)&g_shadow[(g_cold - (u64)g_heap) >> 4];
    add_span((u64)g_shadow, sh & ~(PG - 1));
    save_page(sh & ~(PG - 1));
    size_t size; u8 *raw = read_file(lib, &size);
    const Elf64_Ehdr *eh = (const Elf64_Ehdr *)raw;
    const Elf64_Phdr *ph = (const Elf64_Phdr *)(raw + eh->e_phoff);
    for (int i = 0; i < eh->e_phnum; i++)
        if (ph[i].p_type == PT_LOAD && (ph[i].p_flags & PF_W))
            add_span((u64)B + ph[i].p_vaddr, (u64)B + ph[i].p_vaddr + ph[i].p_memsz);
    free(raw);
}
static void persist_reset(void) {
    u64 end = (g_cursor + PG - 1) & ~(PG - 1), from = (g_cold & ~(PG - 1)) + PG;
    if (end > from) memset((void *)from, 0, end - from);
    u64 s0 = ((u64)&g_shadow[(g_cold - (u64)g_heap) >> 4] & ~(PG - 1)) + PG, s1 = (u64)&g_shadow[(g_cursor - (u64)g_heap) >> 4];
    if (s1 > s0) memset((void *)s0, 0, s1 - s0);
    for (int i = 0; i < g_ndirty; i++) memcpy((void *)g_dirty[i], g_save + (u64)i * PG, PG);
    g_cursor = g_cold;
    g_active = 0; g_primary = NULL; g_primary_freed = 0; g_guard_count = 0;
}

struct agg { u64 seed0; int n, got, win, over; long long round, wd, wu, ld, lu; char *bits; };

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: %s <lib> <config-dir> <templates.tsv> [-j N]\n", argv[0]); return 1; }
    int jobs = 6;
    for (int i = 4; i + 1 < argc; i += 2) if (!strcmp(argv[i], "-j")) jobs = atoi(argv[i + 1]);
    struct sigaction sa = {0};
    sa.sa_sigaction = on_fault; sa.sa_flags = SA_SIGINFO | SA_ONSTACK;
    static u8 altstack[65536];
    stack_t ss = {.ss_sp = altstack, .ss_size = sizeof altstack};
    sigaltstack(&ss, NULL);
    int sigs[] = {SIGSEGV, SIGBUS, SIGILL, SIGFPE, SIGABRT};
    for (int i = 0; i < 5; i++) sigaction(sigs[i], &sa, NULL);
    g_out_fd = 2;                    /* 錯誤一律走 stderr */
    load_library(argv[1]);
    g_orig_receive_damage = (rd_fn)(B + 0x9DD05C);
    void *h = mmap((void *)WANT_HEAP, HEAP_SIZE, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_FIXED_NOREPLACE | MAP_NORESERVE, -1, 0);
    if (h == MAP_FAILED || h != (void *)WANT_HEAP) fatal("heap mmap failed");
    g_heap = h; g_heap_mirrored = 1; g_cursor = (u64)h;
    g_shadow = mmap(NULL, (HEAP_SIZE / 16) * 4, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_NORESERVE, -1, 0);
    g_errno_slot = bump(16);
    u64 *vtable = bump(0x28);
    g_fu_instance = bump(16);
    vtable[4] = (u64)my_get_file_data;
    g_fu_instance[0] = (u64)vtable;
    boot(argv[2]);
    if (!strcmp(argv[3], "conflict")) {   /* sgbatch lib dir conflict pairs.txt：每行 卡id 星 銘文id… → 衝突的銘文 */
        size_t cs_; char *t = (char *)read_file(argv[4], &cs_), *sv = NULL;
        for (char *line = strtok_r(t, "\n", &sv); line; line = strtok_r(NULL, "\n", &sv)) {
            char *s2 = NULL, *w = strtok_r(line, " ", &s2);
            int cid = atoi(w), star = atoi(strtok_r(NULL, " ", &s2));
            printf("%d %d", cid, star);
            while ((w = strtok_r(NULL, " ", &s2)))
                if (CALL5(0xA3B26C, g_config, cid, star, 0, atoi(w)) & 1) printf(" %s", w);
            printf("\n");
        }
        return 0;
    }
    /* 讀範本：前兩欄 seed0、n，其餘交給與 cases.tsv 相同的欄位格式 */
    size_t size;
    char *text = (char *)read_file(argv[3], &size);
    int cap = 1024, m = 0;
    struct kase *ks = calloc((size_t)cap, sizeof *ks);
    struct agg *ag = calloc((size_t)cap, sizeof *ag);
    long long total = 0;
    for (char *line = text; line && *line;) {
        char *nl = strchr(line, '\n');
        if (nl) *nl = 0;
        if (*line) {
            if (m == cap) {
                cap *= 2;
                ks = realloc(ks, (size_t)cap * sizeof *ks); memset(ks + m, 0, (size_t)(cap - m) * sizeof *ks);
                ag = realloc(ag, (size_t)cap * sizeof *ag); memset(ag + m, 0, (size_t)(cap - m) * sizeof *ag);
            }
            char *f[200]; int nf = 0;
            for (char *p = line; nf < 200;) { f[nf++] = p; char *t = strchr(p, '\t'); if (!t) break; *t = 0; p = t + 1; }
            int i = 0;
            if (nf < 11) fatal("bad template line %d", m);
            struct kase *k = &ks[m];
            ag[m].seed0 = strtoull(f[i++], NULL, 10);
            ag[m].n = atoi(f[i++]);
            ag[m].bits = malloc((size_t)ag[m].n + 1);
            memset(ag[m].bits, 'x', (size_t)ag[m].n); ag[m].bits[ag[m].n] = 0;
            k->index = atoi(f[i++]);
            snprintf(k->label, sizeof k->label, "%s", f[i++]);
            snprintf(k->path, sizeof k->path, "%s", f[i++]);
            k->pos = atoi(f[i++]); k->gate = atoi(f[i++]); k->hp = atoi(f[i++]); k->max_turns = atoi(f[i++]);
            for (int s = 0; s < 2; s++) {
                k->n[s] = atoi(f[i++]);
                if (k->n[s] > 32 || i + 6 * k->n[s] > nf) fatal("bad card count");
                for (int c = 0; c < k->n[s]; c++) for (int j = 0; j < 6; j++) k->cards[s][c].f[j] = atoi(f[i++]);
            }
            if (i != nf - 1) fatal("bad template field count");
            k->json = f[i]; k->json_len = strlen(f[i]);
            total += ag[m].n;
            m++;
        }
        line = nl ? nl + 1 : NULL;
    }
    int fork_each = 0;
    for (int i = 4; i < argc; i++) if (!strcmp(argv[i], "-f")) fork_each = 1;
    long long bad = 0;
    struct timespec t0, t1;
    clock_gettime(CLOCK_MONOTONIC, &t0);
    if (!fork_each) {
        long long *first = malloc(((size_t)m + 1) * sizeof *first);
        first[0] = 0;
        for (int i = 0; i < m; i++) first[i + 1] = first[i] + ag[i].n;
        long long *ticket = mmap(NULL, 4096, PROT_READ | PROT_WRITE, MAP_SHARED | MAP_ANONYMOUS, -1, 0);
        int fds[2];
        if (pipe(fds)) fatal("pipe");
        for (int w = 0; w < jobs; w++) {
            pid_t p = fork();
            if (p < 0) fatal("fork failed");
            if (p) continue;
            close(fds[0]);
            struct sigaction sw = {0};
            sw.sa_sigaction = on_write; sw.sa_flags = SA_SIGINFO | SA_ONSTACK;
            sigaction(SIGSEGV, &sw, NULL);
            persist_init(argv[1]);
            struct result out[64]; int no = 0, t = 0;
            for (;;) {
                long long q = __atomic_fetch_add(ticket, 1, __ATOMIC_RELAXED);
                if (q >= total) break;
                while (q >= first[t + 1]) t++;
                struct kase k = ks[t];
                g_case_index = k.index; g_case_label = k.label;
                alarm(60);
                struct result r = {.t = t, .k = (int32_t)(q - first[t])};
                fill_tape(&k, ag[t].seed0 + (u64)r.k);
                run_quiet(&k, &r);
                if (k.json != ks[t].json) free(k.json);
                persist_reset();
                out[no++] = r;
                if (no == 64) { if (write(fds[1], out, sizeof out) != (ssize_t)sizeof out) _exit(4); no = 0; }
            }
            if (no && write(fds[1], out, (size_t)no * sizeof *out) != (ssize_t)((size_t)no * sizeof *out)) _exit(4);
            _exit(0);
        }
        close(fds[1]);
        static u8 buf[64 * sizeof(struct result) * 8];
        size_t have = 0;
        for (;;) {
            ssize_t g = read(fds[0], buf + have, sizeof buf - have);
            if (g < 0 && errno == EINTR) continue;
            if (g <= 0) break;
            have += (size_t)g;
            size_t cnt = have / sizeof(struct result);
            for (size_t i = 0; i < cnt; i++) {
                struct result r; memcpy(&r, buf + i * sizeof r, sizeof r);
                struct agg *a = &ag[r.t];
                a->got++; a->win += r.win; a->over += r.over; a->round += r.round;
                a->wd += r.wall_down > 0 ? r.wall_down : 0; a->wu += r.wall_up > 0 ? r.wall_up : 0;
                a->ld += r.left_down; a->lu += r.left_up;
                a->bits[r.k] = r.win ? '1' : '0';
            }
            have -= cnt * sizeof(struct result);
            memmove(buf, buf + cnt * sizeof(struct result), have);
        }
        int status;
        while (wait(&status) > 0) if (!WIFEXITED(status) || WEXITSTATUS(status)) bad++;
        for (int i = 0; i < m; i++) bad += ag[i].n - ag[i].got;
    } else {
    int fds[2];
    if (pipe(fds)) fatal("pipe");
    g_res_fd = fds[1];
    fcntl(fds[0], F_SETFL, O_NONBLOCK);
    int running = 0, ct = 0, cs = 0;
    long long next = 0, done = 0;
    while (done < total) {
        while (running < jobs && next < total) {
            while (cs >= ag[ct].n) { ct++; cs = 0; }
            pid_t p = fork();
            if (p == 0) {
                close(fds[0]);
                struct kase *k = &ks[ct];
                g_case_index = k->index; g_case_label = k->label;
                alarm(60);
                struct result r = {.t = ct, .k = cs};
                fill_tape(k, ag[ct].seed0 + (u64)cs);
                run_quiet(k, &r);
                if (write(g_res_fd, &r, sizeof r) != (ssize_t)sizeof r) _exit(4);
                _exit(0);
            }
            if (p < 0) fatal("fork failed");
            cs++; next++; running++;
        }
        int status;
        if (waitpid(-1, &status, 0) < 0) fatal("waitpid failed");
        running--; done++;
        if (!WIFEXITED(status) || WEXITSTATUS(status)) bad++;
        struct result r;
        while (read(fds[0], &r, sizeof r) == (ssize_t)sizeof r) {
            struct agg *a = &ag[r.t];
            a->got++; a->win += r.win; a->over += r.over; a->round += r.round;
            a->wd += r.wall_down > 0 ? r.wall_down : 0; a->wu += r.wall_up > 0 ? r.wall_up : 0;
            a->ld += r.left_down; a->lu += r.left_up;
            a->bits[r.k] = r.win ? '1' : '0';
        }
    }
    }
    for (int i = 0; i < m; i++) {
        struct agg *a = &ag[i];
        double g = a->got ? a->got : 1;
        printf("%d\t%s\t%d\t%d\t%d\t%d\t%.2f\t%.0f\t%.0f\t%.2f\t%.2f\t%s\n", ks[i].index, ks[i].label, a->n, a->got, a->win,
               a->over, a->round / g, a->wd / g, a->wu / g, a->ld / g, a->lu / g, a->bits);
    }
    clock_gettime(CLOCK_MONOTONIC, &t1);
    double wall = (t1.tv_sec - t0.tv_sec) + (t1.tv_nsec - t0.tv_nsec) / 1e9;
    fprintf(stderr, "ran %lld fights, %d templates, %lld failed, %.2f s (%.0f/s, %d jobs)\n", total, m, bad, wall, total / wall, jobs);
    return bad ? 5 : 0;
}

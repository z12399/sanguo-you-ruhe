// sgrun：手機原生 ARM64 戰鬥執行器。
//
// 以自寫的 ELF 載入器把 libMyGame.so 映射到與 Python Unicorn 模擬器相同的位址
// （程式庫 0x10000000、堆積 0x20000000），不執行 .init_array 建構子（Unicorn 端也不執行），
// 匯入符號一律綁定到本檔內與 src/sanguo/native_*.py stub 語意相同的實作；
// 未實作的匯入綁定到不可存取的位址，一旦呼叫即以名稱報錯結束（fail closed）。
// 記憶體配置採與 NativeOracle.allocate 相同的遞增配置器（16 位元組對齊、不重複使用），
// 主機端配置（cpp_string、檔案內容、Card 向量…）也依 Python 端相同的順序與大小進行，
// 因此每場戰鬥的堆積位址與 Python 逐一相同。
//
// 用法：sgrun <libMyGame.so> <匯出目錄> [-j 平行數] [-n 只跑前 N 場]
//   匯出目錄需有 boot.txt、cases.tsv、config/*.xml（由 export_cases.py 產生）。
//   每場輸出一行 JSON 到 stdout。
#define _GNU_SOURCE
#include <ctype.h>
#include <elf.h>
#include <errno.h>
#include <fcntl.h>
#include <signal.h>
#include <stdarg.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

#ifndef MAP_FIXED_NOREPLACE
#define MAP_FIXED_NOREPLACE 0x100000
#endif

typedef uint64_t u64;
typedef uint32_t u32;
typedef uint8_t u8;

#define LIB_SHA256 "31ee9c660dfabc1e324d89e23dcdbf4e2c4cb44eb49e5c0cd6c2079c2c0a1e4a"
#define WANT_LIB_BASE 0x10000000UL
#define WANT_HEAP 0x20000000UL
#define HEAP_SIZE 0x08000000UL /* 與 NativeOracle.HEAP_SIZE 相同 */
#define MAX_STEPS 20000        /* 與 budgets.microsteps 相同 */

/* ---------------- 錯誤輸出 ---------------- */
static int g_out_fd = 1;         /* 子程序寫結果用的管道 */
static int g_case_index = -1;
static const char *g_case_label = "";

static void emit_line(const char *s) {
    size_t n = strlen(s), off = 0;
    while (off < n) {
        ssize_t w = write(g_out_fd, s + off, n - off);
        if (w <= 0) break;
        off += (size_t)w;
    }
}

static void fatal(const char *fmt, ...) {
    char msg[512], line[900];
    va_list ap;
    va_start(ap, fmt);
    vsnprintf(msg, sizeof msg, fmt, ap);
    va_end(ap);
    for (char *p = msg; *p; p++) if (*p == '"' || *p == '\\' || (u8)*p < 32) *p = ' ';
    snprintf(line, sizeof line, "{\"index\":%d,\"label\":\"%s\",\"error\":\"%s\"}\n", g_case_index, g_case_label, msg);
    emit_line(line);
    _exit(2);
}

/* ---------------- SHA-256 ---------------- */
static const u32 K256[64] = {
    0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,
    0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,
    0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
    0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2};
#define ROR(x, n) (((x) >> (n)) | ((x) << (32 - (n))))
static void sha256_block(u32 *h, const u8 *p) {
    u32 w[64], a, b, c, d, e, f, g, hh;
    for (int i = 0; i < 16; i++) w[i] = (u32)p[4*i] << 24 | (u32)p[4*i+1] << 16 | (u32)p[4*i+2] << 8 | p[4*i+3];
    for (int i = 16; i < 64; i++) {
        u32 s0 = ROR(w[i-15], 7) ^ ROR(w[i-15], 18) ^ (w[i-15] >> 3);
        u32 s1 = ROR(w[i-2], 17) ^ ROR(w[i-2], 19) ^ (w[i-2] >> 10);
        w[i] = w[i-16] + s0 + w[i-7] + s1;
    }
    a = h[0]; b = h[1]; c = h[2]; d = h[3]; e = h[4]; f = h[5]; g = h[6]; hh = h[7];
    for (int i = 0; i < 64; i++) {
        u32 t1 = hh + (ROR(e, 6) ^ ROR(e, 11) ^ ROR(e, 25)) + ((e & f) ^ (~e & g)) + K256[i] + w[i];
        u32 t2 = (ROR(a, 2) ^ ROR(a, 13) ^ ROR(a, 22)) + ((a & b) ^ (a & c) ^ (b & c));
        hh = g; g = f; f = e; e = d + t1; d = c; c = b; b = a; a = t1 + t2;
    }
    h[0] += a; h[1] += b; h[2] += c; h[3] += d; h[4] += e; h[5] += f; h[6] += g; h[7] += hh;
}
static void sha256_hex(const u8 *data, size_t n, char out[65]) {
    u32 h[8] = {0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19};
    size_t i = 0;
    for (; i + 64 <= n; i += 64) sha256_block(h, data + i);
    u8 tail[128] = {0};
    size_t r = n - i;
    memcpy(tail, data + i, r);
    tail[r] = 0x80;
    size_t tl = r + 1 + 8 <= 64 ? 64 : 128;
    u64 bits = (u64)n * 8;
    for (int k = 0; k < 8; k++) tail[tl - 1 - k] = (u8)(bits >> (8 * k));
    sha256_block(h, tail);
    if (tl == 128) sha256_block(h, tail + 64);
    for (int k = 0; k < 8; k++) sprintf(out + 8 * k, "%08x", h[k]);
}

/* ---------------- 檔案工具 ---------------- */
static u8 *read_file(const char *path, size_t *size) {
    int fd = open(path, O_RDONLY);
    if (fd < 0) fatal("cannot open %s", path);
    struct stat st;
    fstat(fd, &st);
    u8 *buf = malloc((size_t)st.st_size + 1);
    size_t off = 0;
    while (off < (size_t)st.st_size) {
        ssize_t r = read(fd, buf + off, (size_t)st.st_size - off);
        if (r <= 0) fatal("read failed %s", path);
        off += (size_t)r;
    }
    buf[off] = 0;
    close(fd);
    *size = off;
    return buf;
}

/* ---------------- 遞增配置器（鏡像 NativeOracle.allocate） ---------------- */
static u8 *g_heap;           /* 堆積起點 */
static u64 g_cursor;         /* 下一個配置位址 */
static u32 *g_shadow;        /* 每 16 位元組一格：配置大小；最高位元 = 已釋放 */
static int g_heap_mirrored;  /* 堆積是否位於 0x20000000 */
#define FREED_BIT 0x80000000u

static void *bump(u64 size) {
    if (size > HEAP_SIZE) fatal("Oracle heap limit");
    size = size < 16 ? 16 : (size + 15) & ~15ULL;
    u64 p = g_cursor;
    if (p + size > (u64)g_heap + HEAP_SIZE) fatal("Oracle heap limit");
    g_cursor += size;
    g_shadow[(p - (u64)g_heap) >> 4] = (u32)size;
    return (void *)p;
}
static u32 *shadow_of(void *p) {
    u64 a = (u64)p;
    if (a < (u64)g_heap || a >= g_cursor || (a & 15)) return NULL;
    return &g_shadow[(a - (u64)g_heap) >> 4];
}

/* ---------------- 觀察：主角（王）的 receiveDamage ---------------- */
static u8 *g_primary;         /* 開戰前綁定的 up[position] */
static int g_active;          /* 與 observer.state['active'] 相同：bind 之後才計 */
static int g_primary_freed;
static long long g_primary_known;
static long long g_primary_calls;
static long long g_lethal_unverified;
static int32_t g_primary_min = 0x7fffffff;  /* 受傷後觀察到的最低 HP（回血前） */
typedef int32_t (*rd_fn)(void *, int32_t);
static rd_fn g_orig_receive_damage;

/* BattleCard::receiveDamage(int)（0x9dd05c）。所有呼叫者經 PLT，故由 GOT 插入此包裝。
   計算方式與 metrics.measure 的 direct_store_settled_available_HP_loss_candidate 相同：
   - 0xa4>0 或傷害<0：函式不寫 HP，候選 0。
   - 否則 0x9dd0b8 寫入 new=old-dmg；new>0 時立即返回，期間沒有其他呼叫，
     候選 = max(0, max(old,0) - max(new,0))。
   - new<=0（致死路徑）可能經過被動技觸發，需比對中間寫入；本執行器不處理，計入 lethal_unverified。 */
static int32_t my_receive_damage(void *card, int32_t dmg) {
    if (!g_active || card != g_primary || g_primary_freed) return g_orig_receive_damage(card, dmg);
    u8 *c = card;
    int32_t a4 = *(int32_t *)(c + 0xa4), old = *(int32_t *)(c + 0x84);
    g_primary_calls++;
    int32_t ret = g_orig_receive_damage(card, dmg);
    { int32_t h = *(int32_t *)(c + 0x84); if (h < g_primary_min) g_primary_min = h; }
    if (a4 > 0 || dmg < 0) return ret;
    int32_t nw = (int32_t)((u32)old - (u32)dmg);
    if (nw > 0) {
        long long before = old > 0 ? old : 0;
        long long cand = before - nw;
        g_primary_known += cand > 0 ? cand : 0;
    } else {
        g_lethal_unverified++;
    }
    return ret;
}

/* ---------------- libc 邊界（鏡像 native_battle / native_player 的 stub） ---------------- */
static int32_t *g_errno_slot; /* NativeBattle 的 errno_address = allocate(16)，位於堆積第一格 */

static void *my_malloc(size_t n) { return bump(n); }
static void *my_calloc(size_t n, size_t m) {
    if (m && n > HEAP_SIZE / m) fatal("Oracle heap limit");
    return bump((u64)n * m);
}
static void my_free(void *p) {
    if (!p) return;
    u32 *s = shadow_of(p);
    if (!s || !*s) fatal("Free of unknown allocation; native execution is not usable");
    if (*s & FREED_BIT) fatal("Double free; native execution is not usable");
    *s |= FREED_BIT;
    if (p == g_primary) g_primary_freed = 1;
}
static void *my_realloc(void *p, size_t n) {
    if (n > 1000000) fatal("Player JSON realloc exceeds its explicit bound");
    u32 *s = NULL;
    if (p) {
        s = shadow_of(p);
        if (!s || !*s || (*s & FREED_BIT)) fatal("Player JSON realloc received an unknown/freed allocation");
    }
    if (n == 0) {
        if (p) { *s |= FREED_BIT; if (p == g_primary) g_primary_freed = 1; }
        return NULL;
    }
    void *q = bump(n);
    if (p) {
        u32 prev = *s;
        memcpy(q, p, prev < n ? prev : n);
        *s |= FREED_BIT;
        if (p == g_primary) g_primary_freed = 1;
    }
    return q;
}
/* Python 的 memcpy 先讀後寫，等同 memmove */
static void *my_memmove(void *d, const void *s, size_t n) { return memmove(d, s, n); }
static void *my_memset(void *d, int c, size_t n) { return memset(d, c, n); }
static size_t my_strlen(const char *s) { return strlen(s); }
static int my_strcmp(const char *a, const char *b) {
    const u8 *x = (const u8 *)a, *y = (const u8 *)b;
    for (;; x++, y++) {
        if (*x != *y) return (int)*x - (int)*y;
        if (!*x) return 0;
    }
}
static int my_strncmp(const char *a, const char *b, size_t n) {
    const u8 *x = (const u8 *)a, *y = (const u8 *)b;
    for (size_t i = 0; i < n; i++) {
        if (x[i] != y[i]) return (int)x[i] - (int)y[i];
        if (!x[i]) return 0;
    }
    return 0;
}
static int my_memcmp(const void *a, const void *b, size_t n) {
    if (n > 1000000) fatal("Player JSON memcmp exceeds its explicit bound");
    const u8 *x = a, *y = b;
    for (size_t i = 0; i < n; i++) if (x[i] != y[i]) return (int)x[i] - (int)y[i];
    return 0;
}
static void *my_memchr(const void *s, int c, size_t n) {
    if (n > 1000000) fatal("Oracle memchr size limit");
    return memchr(s, c, n);
}
static size_t my_strlen_chk(const char *s, size_t bound) {
    size_t limit = bound < 1000000 ? bound : 1000000;
    for (size_t i = 0; i < limit; i++) if (!s[i]) return i;
    fatal("__strlen_chk: NUL not within bound");
    return 0;
}
static int c_space(int v) { return v == 9 || v == 10 || v == 11 || v == 12 || v == 13 || v == 32; }
static double my_strtod(const char *s, char **end) {
    /* Python stub：只接受有限十進位 ASCII；hex/inf/nan/下溢一律停止 */
    const char *p = s;
    while (c_space((u8)*p)) p++;
    const char *q = p;
    if (*q == '+' || *q == '-') q++;
    if (q[0] == '0' && (q[1] == 'x' || q[1] == 'X')) fatal("Oracle strtod hexadecimal input is unsupported");
    if (!(isdigit((u8)*q) || (*q == '.' && isdigit((u8)q[1])))) fatal("Oracle strtod supports finite ASCII decimal input only");
    int saved = errno;
    errno = 0;
    double v = strtod(s, end);
    if (errno == ERANGE) fatal("Oracle strtod range handling is unsupported");
    errno = saved;
    return v;
}
static long my_strtol(const char *s, char **end, int base) {
    if (base != 10) fatal("Oracle strtol supports base 10 only");
    const char *p = s;
    while (c_space((u8)*p)) p++;
    if (*p == '+' || *p == '-') p++;
    if (!isdigit((u8)*p)) fatal("Oracle strtol requires an ASCII decimal prefix");
    int saved = errno;
    errno = 0;
    long v = strtol(s, end, 10);
    if (errno == ERANGE) *g_errno_slot = 34;
    errno = saved;
    return v;
}
static int my_sscanf(const char *s, const char *fmt, ...) {
    if (strcmp(fmt, "%d") != 0) fatal("Oracle sscanf supports exact %%d only");
    const char *p = s;
    while (c_space((u8)*p)) p++;
    const char *q = p;
    if (*q == '+' || *q == '-') q++;
    if (!isdigit((u8)*q)) return *p ? 0 : -1;
    errno = 0;
    long long v = strtoll(p, NULL, 10);
    if (errno == ERANGE || v < INT32_MIN || v > INT32_MAX) fatal("sscanf %%d out-of-range conversion is unsupported");
    va_list ap;
    va_start(ap, fmt);
    int *out = va_arg(ap, int *);
    va_end(ap);
    *out = (int)v;
    return 1;
}
static int my_isspace(int v) {
    u32 x = (u32)v;
    if (x != 0xFFFFFFFFu && x > 255) fatal("isspace input outside unsigned char / EOF");
    return c_space((int)x) && x != 0xFFFFFFFFu;
}
static int my_isalpha(int v) {
    u32 x = (u32)v;
    if (x != 0xFFFFFFFFu && x > 255) fatal("isalpha input outside unsigned char / EOF");
    return (x >= 65 && x <= 90) || (x >= 97 && x <= 122);
}
static int *my_errno(void) { return g_errno_slot; }
static int my_vsnprintf_chk(char *buf, size_t n, int flags, size_t bound, const char *fmt, va_list ap) {
    (void)flags;
    if (strcmp(fmt, "Error=%s ErrorID=%d (0x%x) Line number=%d") != 0) fatal("Unsupported native formatted diagnostic");
    if (n > bound || n > 1000000) fatal("Native diagnostic buffer bound exceeded");
    return vsnprintf(buf, n, fmt, ap);
}
static int my_cxa_atexit(void (*f)(void *), void *o, void *d) {
    (void)o; (void)d;
    if (!f) fatal("Null C++ destructor registration");
    return 0;
}
/* 單執行緒 C++ 靜態初始化守衛（與 _install_single_thread_cxx 相同語意） */
static u8 *g_guards_in_progress[64];
static int g_guard_count;
static int my_guard_acquire(u8 *g) {
    if (*g & 1) return 0;
    for (int i = 0; i < g_guard_count; i++) if (g_guards_in_progress[i] == g) fatal("Recursive C++ static initialization");
    if (g_guard_count >= 64) fatal("too many nested guards");
    g_guards_in_progress[g_guard_count++] = g;
    return 1;
}
static void my_guard_release(u8 *g) {
    for (int i = 0; i < g_guard_count; i++)
        if (g_guards_in_progress[i] == g) {
            *g = 1;
            g_guards_in_progress[i] = g_guards_in_progress[--g_guard_count];
            return;
        }
    fatal("C++ guard release without acquisition");
}

/* ---------------- FileUtils 注入（_install_file_provider） ---------------- */
struct xmlfile { char name[64]; u8 *data; size_t size; };
static struct xmlfile g_xml[16];
static int g_xml_count;
static const char *g_case_path;   /* attributed/replay/<sha256>.json */
static const u8 *g_case_json;
static size_t g_case_json_len;
static u64 *g_fu_instance;

static void *my_get_file_data(void *self, const char *path, const char *mode, u64 *size) {
    if (self != (void *)g_fu_instance || !size) fatal("Unexpected player FileUtils ABI");
    const u8 *raw = NULL;
    size_t n = 0;
    if (g_case_path && strcmp(path, g_case_path) == 0) {
        if (strcmp(mode, "r") != 0) fatal("Artificial player JSON requires the original text-read mode");
        raw = g_case_json; n = g_case_json_len;
    } else {
        if (strcmp(mode, "rb") != 0) fatal("Unregistered JSON/text path is outside the provider");
        const char *base = path;
        if (strncmp(base, "assets/config/", 14) == 0) base += 14;
        else if (strncmp(base, "config/", 7) == 0) base += 7;
        for (int i = 0; i < g_xml_count; i++)
            if (strcmp(g_xml[i].name, base) == 0) { raw = g_xml[i].data; n = g_xml[i].size; }
        if (!raw || strchr(base, '/')) fatal("Native file request is outside frozen XML allowlist: %s", path);
    }
    u8 *data = bump(n + 1);
    memcpy(data, raw, n);
    data[n] = 0;
    *size = n;
    return data;
}
static void *my_shared_file_utils(void) { return g_fu_instance; }

/* ---------------- ELF 載入 ---------------- */
static u8 *B;                 /* 程式庫載入基址 */
static int g_lib_mirrored;
struct named { const char *name; void *addr; };
static struct named IMPORTS[] = {
    {"malloc", (void *)my_malloc}, {"calloc", (void *)my_calloc}, {"free", (void *)my_free},
    {"realloc", (void *)my_realloc}, {"memcpy", (void *)my_memmove}, {"memmove", (void *)my_memmove},
    {"memset", (void *)my_memset}, {"strlen", (void *)my_strlen}, {"strcmp", (void *)my_strcmp},
    {"strncmp", (void *)my_strncmp}, {"memcmp", (void *)my_memcmp}, {"memchr", (void *)my_memchr},
    {"strtod", (void *)my_strtod}, {"strtol", (void *)my_strtol}, {"sscanf", (void *)my_sscanf},
    {"isspace", (void *)my_isspace}, {"isalpha", (void *)my_isalpha}, {"__errno", (void *)my_errno},
    {"__strlen_chk", (void *)my_strlen_chk}, {"__vsnprintf_chk", (void *)my_vsnprintf_chk},
    {"__cxa_atexit", (void *)my_cxa_atexit}, {NULL, NULL}};
/* 程式庫內已定義、但 Python 端以 override 取代入口的函式 */
static struct named OVERRIDES[] = {
    {"__cxa_guard_acquire", (void *)my_guard_acquire}, {"__cxa_guard_release", (void *)my_guard_release},
    {"_ZN7cocos2d11CCFileUtils15sharedFileUtilsEv", (void *)my_shared_file_utils},
    {"_ZN10BattleCard13receiveDamageEi", (void *)my_receive_damage}, {NULL, NULL}};
static u64 g_stack_chk_guard = 0x64D38B219AF07500ULL;

#define TRAP_SLOTS 4096
static u8 *g_trap;            /* PROT_NONE：未實作匯入的落點 */
static const char *g_trap_names[TRAP_SLOTS];
static int g_trap_count;

static const Elf64_Sym *g_dynsym;
static const char *g_dynstr;
static size_t g_nsyms;

static void *lookup_defined(const char *name) {
    for (size_t i = 0; i < g_nsyms; i++)
        if (g_dynsym[i].st_shndx != SHN_UNDEF && g_dynsym[i].st_name && strcmp(g_dynstr + g_dynsym[i].st_name, name) == 0)
            return B + g_dynsym[i].st_value;
    fatal("symbol not found %s", name);
    return NULL;
}

static void on_fault(int sig, siginfo_t *si, void *ctx) {
    (void)ctx;
    u64 a = (u64)si->si_addr;
    char line[400];
    const char *what = "unknown";
    if (g_trap && a >= (u64)g_trap && a < (u64)g_trap + TRAP_SLOTS * 16) {
        int i = (int)((a - (u64)g_trap) / 16);
        if (i < g_trap_count) what = g_trap_names[i];
        snprintf(line, sizeof line, "{\"index\":%d,\"label\":\"%s\",\"error\":\"Unimplemented native import %s; no result accepted\"}\n",
                 g_case_index, g_case_label, what);
    } else {
        snprintf(line, sizeof line, "{\"index\":%d,\"label\":\"%s\",\"error\":\"signal %d at %#lx (lib+%#lx)\"}\n",
                 g_case_index, g_case_label, sig, (unsigned long)a, (unsigned long)(a - (u64)B));
    }
    emit_line(line);
    _exit(3);
}

static void load_library(const char *path) {
    size_t size;
    u8 *raw = read_file(path, &size);
    char hex[65];
    sha256_hex(raw, size, hex);
    if (strcmp(hex, LIB_SHA256) != 0) fatal("Native library differs from frozen evidence");
    const Elf64_Ehdr *eh = (const Elf64_Ehdr *)raw;
    if (eh->e_machine != EM_AARCH64 || eh->e_ident[EI_CLASS] != ELFCLASS64) fatal("Expected ELF64 AArch64");
    const Elf64_Phdr *ph = (const Elf64_Phdr *)(raw + eh->e_phoff);
    u64 end = 0;
    for (int i = 0; i < eh->e_phnum; i++)
        if (ph[i].p_type == PT_LOAD && ph[i].p_vaddr + ph[i].p_memsz > end) end = ph[i].p_vaddr + ph[i].p_memsz;
    end = (end + 0xFFF) & ~0xFFFULL;
    void *want = (void *)WANT_LIB_BASE;
    void *m = mmap(want, end, PROT_NONE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_FIXED_NOREPLACE, -1, 0);
    if (m == MAP_FAILED || m != want) {
        if (m != MAP_FAILED) munmap(m, end);
        m = mmap(NULL, end, PROT_NONE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
        if (m == MAP_FAILED) fatal("reserve failed");
    }
    B = m;
    g_lib_mirrored = (m == want);
    int fd = open(path, O_RDONLY);
    for (int i = 0; i < eh->e_phnum; i++) {
        if (ph[i].p_type != PT_LOAD) continue;
        u64 start = ph[i].p_vaddr & ~0xFFFULL, fin = (ph[i].p_vaddr + ph[i].p_memsz + 0xFFF) & ~0xFFFULL;
        if (ph[i].p_flags & PF_W) {
            if (mprotect(B + start, fin - start, PROT_READ | PROT_WRITE)) fatal("mprotect rw");
            memcpy(B + ph[i].p_vaddr, raw + ph[i].p_offset, ph[i].p_filesz);
        } else {
            if (ph[i].p_offset != ph[i].p_vaddr) fatal("unexpected text layout");
            void *t = mmap(B + start, fin - start, PROT_READ | PROT_EXEC, MAP_PRIVATE | MAP_FIXED, fd, (off_t)start);
            if (t == MAP_FAILED) fatal("text mmap failed errno=%d", errno);
        }
    }
    close(fd);
    /* 未實作匯入的陷阱區 */
    g_trap = mmap(NULL, TRAP_SLOTS * 16, PROT_NONE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    const Elf64_Shdr *sh = (const Elf64_Shdr *)(raw + eh->e_shoff);
    for (int i = 0; i < eh->e_shnum; i++)
        if (sh[i].sh_type == SHT_DYNSYM) {
            g_dynsym = (const Elf64_Sym *)(raw + sh[i].sh_offset);
            g_nsyms = sh[i].sh_size / sizeof(Elf64_Sym);
            g_dynstr = (const char *)(raw + sh[sh[i].sh_link].sh_offset);
        }
    for (int i = 0; i < eh->e_shnum; i++) {
        if (sh[i].sh_type != SHT_RELA) continue;
        const Elf64_Rela *r = (const Elf64_Rela *)(raw + sh[i].sh_offset);
        size_t n = sh[i].sh_size / sizeof(Elf64_Rela);
        for (size_t k = 0; k < n; k++) {
            u32 type = ELF64_R_TYPE(r[k].r_info);
            u64 value = 0;
            if (type == R_AARCH64_RELATIVE) {
                value = (u64)B + (u64)r[k].r_addend;
            } else if (type == R_AARCH64_ABS64 || type == R_AARCH64_GLOB_DAT || type == R_AARCH64_JUMP_SLOT) {
                const Elf64_Sym *s = &g_dynsym[ELF64_R_SYM(r[k].r_info)];
                const char *name = g_dynstr + s->st_name;
                void *addr = NULL;
                if (s->st_shndx == SHN_UNDEF) {
                    for (int j = 0; IMPORTS[j].name; j++) if (strcmp(IMPORTS[j].name, name) == 0) addr = IMPORTS[j].addr;
                    if (!addr && strcmp(name, "__stack_chk_guard") == 0) addr = &g_stack_chk_guard;
                    if (!addr) {
                        int slot = -1;
                        for (int j = 0; j < g_trap_count; j++) if (strcmp(g_trap_names[j], name) == 0) slot = j;
                        if (slot < 0) {
                            if (g_trap_count >= TRAP_SLOTS) fatal("trap table full");
                            slot = g_trap_count++;
                            g_trap_names[slot] = name;
                        }
                        addr = g_trap + slot * 16;
                    }
                } else {
                    addr = B + s->st_value;
                    for (int j = 0; OVERRIDES[j].name; j++) if (strcmp(OVERRIDES[j].name, name) == 0) addr = OVERRIDES[j].addr;
                }
                value = (u64)addr + (u64)r[k].r_addend;
            } else {
                fatal("Unsupported ELF relocation %u", type);
            }
            *(u64 *)(B + r[k].r_offset) = value;
        }
    }
    /* raw 保留：g_dynsym/g_dynstr 指向它 */
}

/* ---------------- 原生呼叫 ---------------- */
typedef u64 (*F8)(u64, u64, u64, u64, u64, u64, u64, u64);
static u64 callv(u64 va, u64 a0, u64 a1, u64 a2, u64 a3, u64 a4, u64 a5, u64 a6) {
    return ((F8)(B + va))(a0, a1, a2, a3, a4, a5, a6, 0);
}
#define CALL0(va) callv(va, 0, 0, 0, 0, 0, 0, 0)
#define CALL1(va, a) callv(va, (u64)(a), 0, 0, 0, 0, 0, 0)
#define CALL2(va, a, b) callv(va, (u64)(a), (u64)(b), 0, 0, 0, 0, 0)
#define CALL3(va, a, b, c) callv(va, (u64)(a), (u64)(b), (u64)(c), 0, 0, 0, 0)
#define CALL4(va, a, b, c, d) callv(va, (u64)(a), (u64)(b), (u64)(c), (u64)(d), 0, 0, 0)
#define CALL5(va, a, b, c, d, e) callv(va, (u64)(a), (u64)(b), (u64)(c), (u64)(d), (u64)(e), 0, 0)
#define CALL6(va, a, b, c, d, e, f) callv(va, (u64)(a), (u64)(b), (u64)(c), (u64)(d), (u64)(e), (u64)(f), 0)
#define CALL7(va, a, b, c, d, e, f, g) callv(va, (u64)(a), (u64)(b), (u64)(c), (u64)(d), (u64)(e), (u64)(f), (u64)(g))
struct vec3 { u64 a, b, c; };
typedef struct vec3 (*FSRET)(u64, u64);

static u64 rd64(u64 a) { return *(u64 *)a; }
static int32_t rd32s(u64 a) { return *(int32_t *)a; }

/* NativeOracle.cpp_string：libc++ 24 位元組字串 */
static u8 *cpp_string(const char *s) {
    size_t n = strlen(s);
    u8 *obj = bump(24);
    if (n <= 22) {
        obj[0] = (u8)(n << 1);
        memcpy(obj + 1, s, n);
        obj[1 + n] = 0;
    } else {
        u8 *data = bump(n + 1);
        memcpy(data, s, n);
        data[n] = 0;
        *(u64 *)obj = (u64)*shadow_of(data) | 1;
        *(u64 *)(obj + 8) = n;
        *(u64 *)(obj + 16) = (u64)data;
    }
    return obj;
}

static u64 pointer_deque_at(u64 base, u64 index) {
    u64 start = rd64(base + 0x20), size = rd64(base + 0x28), map = rd64(base + 8);
    if (index >= size) fatal("deque index");
    u64 i = start + index;
    return rd64(rd64(map + (i / 512) * 8) + (i % 512) * 8);
}
static u64 pointer_deque_size(u64 base) { return rd64(base + 0x28); }

/* ---------------- 冷啟動（鏡像 load_combat_config 與全部驗證呼叫） ---------------- */
static u64 g_config, g_cardpool;
struct strat { u64 config_ptr; int id; int param; };
static struct strat g_strats[256];
static int g_nstrats;

static const struct { const char *file; u64 loader; } LOADERS[] = {
    {"CardBaseInfo.xml", 0xA31DB4}, {"CardSkill.xml", 0xA3416C}, {"Skin.xml", 0xA35E54},
    {"Strategy.xml", 0xA361A4}, {"StrategyExpConfig.xml", 0xA3699C}, {"NumberConfig.xml", 0xA366E8},
    {"CardPool.xml", 0x9D5280}, {"Inscription.xml", 0xA35254}, {NULL, 0}};

static void boot(const char *dir) {
    char path[600];
    snprintf(path, sizeof path, "%s/boot.txt", dir);
    size_t n;
    char *text = (char *)read_file(path, &n);
    for (char *line = strtok(text, "\n"); line; line = strtok(NULL, "\n")) {
        char op[16], a[128];
        long long v[6] = {0};
        unsigned long long va = 0;
        if (line[0] == '#' || !line[0]) continue;
        if (sscanf(line, "%15s", op) != 1) continue;
        if (!strcmp(op, "XML")) {          /* XML 檔名 位元組數 sha256 */
            char sha[80];
            unsigned long long bytes;
            if (sscanf(line, "XML %127s %llu %79s", a, &bytes, sha) != 3) fatal("bad XML line");
            snprintf(path, sizeof path, "%s/config/%s", dir, a);
            struct xmlfile *x = &g_xml[g_xml_count++];
            snprintf(x->name, sizeof x->name, "%s", a);
            x->data = read_file(path, &x->size);
            char hex[65];
            sha256_hex(x->data, x->size, hex);
            if (x->size != bytes || strcmp(hex, sha)) fatal("Frozen XML differs from its manifest: %s", a);
        } else if (!strcmp(op, "INIT")) {  /* initialize_config */
            g_config = (u64)lookup_defined("_ZZN13ConfigManager8instanceEvE9_instance");
            CALL1(0xA2FC54, g_config);
            *(u8 *)lookup_defined("_ZGVZN13ConfigManager8instanceEvE9_instance") = 1;
        } else if (!strcmp(op, "LOAD")) {  /* load_config */
            if (sscanf(line, "LOAD %127s", a) != 1) fatal("bad LOAD");
            char cfg[160];
            snprintf(cfg, sizeof cfg, "config/%s", a);
            u8 *s = cpp_string(cfg);
            u64 target = g_config, loader = 0;
            for (int i = 0; LOADERS[i].file; i++) if (!strcmp(LOADERS[i].file, a)) loader = LOADERS[i].loader;
            if (!loader) fatal("Unsupported native configuration load %s", a);
            if (!strcmp(a, "CardPool.xml")) {
                g_cardpool = (u64)lookup_defined("_ZZN8CardPool8instanceEvE9_instance");
                CALL1(0x9D51D0, g_cardpool);
                *(u8 *)lookup_defined("_ZGVZN8CardPool8instanceEvE9_instance") = 1;
                target = g_cardpool;
            }
            u64 outcome = CALL2(loader, target, s);
            if (!strcmp(a, "CardPool.xml") && outcome != 1) fatal("Native CardPool XML loader did not report success");
        } else if (!strcmp(op, "CG")) {    /* va(config, 參數...) */
            int k = sscanf(line, "CG %llx %lld %lld %lld %lld %lld", &va, &v[0], &v[1], &v[2], &v[3], &v[4]);
            if (k < 2) fatal("bad CG");
            u64 r = CALL6(va, g_config, v[0], v[1], v[2], v[3], v[4]);
            (void)r;
        } else if (!strcmp(op, "CGNZ")) {  /* 同 CG，結果必須非零（get_config 查得到） */
            if (sscanf(line, "CGNZ %llx %lld", &va, &v[0]) != 2) fatal("bad CGNZ");
            if (!CALL2(va, g_config, v[0])) fatal("Native parser omitted manifest record %lld", v[0]);
        } else if (!strcmp(op, "SG")) {    /* Strategy get_config 並記錄 config 指標 -> param */
            if (sscanf(line, "SG %lld %lld", &v[0], &v[1]) != 2) fatal("bad SG");
            u64 p = CALL2(0xA3C450, g_config, v[0]);
            if (!p) fatal("strategy config missing");
            g_strats[g_nstrats++] = (struct strat){p, (int)v[0], (int)v[1]};
        } else if (!strcmp(op, "POOL")) {  /* pool_cards */
            if (sscanf(line, "POOL %llx %lld", &va, &v[0]) != 2) fatal("bad POOL");
            u64 *vector = bump(24);
            struct vec3 r = ((FSRET)(B + va))(g_cardpool, (u64)v[0]);
            vector[0] = r.a; vector[1] = r.b; vector[2] = r.c;
            if (vector[0]) CALL1(0x685C50, vector[0]);
        } else if (!strcmp(op, "PC")) {   /* cardpool contains */
            if (sscanf(line, "PC %llx %lld %lld", &va, &v[0], &v[1]) != 3) fatal("bad PC");
            if ((CALL2(va, g_cardpool, v[0]) & 0xFF) != (u64)v[1]) fatal("Native CardPool membership differs from XML");
        } else {
            fatal("unknown boot op %s", op);
        }
    }
}

/* ---------------- 爭鋒延續血量（sgrun_zf 新增） ----------------
   pos=-2：改呼叫原生 BattleLogic::initPlayersExpedition 0x9D6D84（兩方 BattleCard 以 true-stats 建構，
   current AT／HP 取 Replay JSON 的 attack／hp；第一次抽牌 resetAttribute(false) 不回填，見 docs/native-expedition-replay.md）。
   JSON attack／hp 寫 0 代表「滿值」：初始化後把該欄補成原生 ATBase(+0x7C)／HPBase(+0x88)。
   戰後輸出我方每張卡 [id, current HP(+0x84), maxHP(+0x8C), HPBase(+0x88), current AT(+0x78), ATBase(+0x7C), 狀態(+0x94), 已釋放]。 */
#define ZF_MAXC 16
static u64 g_zf_inst[2][ZF_MAXC];
static int g_zf_n[2];
static int zf_freed(u64 p) { u32 *s = shadow_of((void *)p); return s && (*s & FREED_BIT); }
static void zf_fill(u8 *logic) {
    for (int side = 0; side < 2; side++) {
        u64 player = rd64((u64)logic + side * 8), deck = player + 8, cnt = pointer_deque_size(deck);
        g_zf_n[side] = (int)(cnt > ZF_MAXC ? ZF_MAXC : cnt);
        for (u64 i = 0; i < cnt && i < ZF_MAXC; i++) {
            u64 inst = pointer_deque_at(deck, i);
            g_zf_inst[side][i] = inst;
            if (rd32s(inst + 0x84) == 0) *(int32_t *)(inst + 0x84) = rd32s(inst + 0x88);
            if (rd32s(inst + 0x78) == 0) *(int32_t *)(inst + 0x78) = rd32s(inst + 0x7C);
        }
    }
}
static void zf_cards_json(char *out, size_t cap) {
    size_t o = 0;
    o += snprintf(out + o, cap - o, "\"cards\":[");
    for (int i = 0; i < g_zf_n[0]; i++) {
        u64 c = g_zf_inst[0][i];
        o += snprintf(out + o, cap - o, "%s[%d,%d,%d,%d,%d,%d,%d,%d]", i ? "," : "", rd32s(c + 0x48), rd32s(c + 0x84),
                      rd32s(c + 0x8C), rd32s(c + 0x88), rd32s(c + 0x78), rd32s(c + 0x7C), rd32s(c + 0x94), zf_freed(c));
        if (o >= cap) fatal("zf json overflow");
    }
    snprintf(out + o, cap - o, "],");
}

/* ---------------- 每場 ---------------- */
struct card6 { int32_t f[6]; };
struct kase {
    int index;
    char label[160];
    char path[200];
    int32_t pos, gate, hp, max_turns;
    int n[2];
    struct card6 cards[2][16];
    char *json;
    size_t json_len;
};

static int strategy_param(u64 config_ptr) {
    for (int i = 0; i < g_nstrats; i++) if (g_strats[i].config_ptr == config_ptr) return g_strats[i].param;
    fatal("Native strategy points outside loaded configuration vector");
    return 0;
}

/* 一般對戰（闖天關等 smash_start／battle_start 路線，pos<0）：鏡像 NativeReplayBattle.initialize_from_replay
   不帶魔王 tuple 時的原生呼叫順序（native_battle.initialize_battle + replay 的 start 前 initPlayerInfos）：
   initPlayers(-1,-1,-1) → 兩方城牆 setter → setMaxTurn → setCardBattleRandInfo → SpecialInfo 套用 →
   兩方兵法 setter → start 前 initPlayerInfos → start。輸出原生 isDownWin／isTimeOver 與雙方城牆。 */
static void run_normal(struct kase *k, u8 *logic, u64 *vec, u8 *replay) {
    struct timespec t0, t1;
    clock_gettime(CLOCK_MONOTONIC, &t0);
    if (k->pos == -2) { CALL3(0x9D6D84, logic, vec[0], vec[1]); zf_fill(logic); }
    else CALL6(0x9D6C88, logic, vec[0], vec[1], -1, -1, -1);
    for (int side = 0; side < 2; side++) {
        u64 pi = (u64)replay + side * 0x68;
        CALL2(0xA10570, rd64((u64)logic + side * 8), rd32s(pi + 0x24));
    }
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
    CALL1(0x9D71D8, logic);             /* original start */
    int steps = 0;
    while (!CALL1(0x9D70A4, logic)) {
        if (++steps > MAX_STEPS) fatal("microstep budget exhausted");
        CALL1(0x9D7424, logic);
    }
    clock_gettime(CLOCK_MONOTONIC, &t1);
    int32_t turn = rd32s((u64)logic + 0x28);
    u64 down = rd64((u64)logic), up = rd64((u64)logic + 8);
    char zf[1800] = "";
    if (k->pos == -2) zf_cards_json(zf, sizeof zf);
    char line[3000];
    snprintf(line, sizeof line,
             "{\"index\":%d,\"label\":\"%s\",%s\"mode\":\"normal\",\"down_win\":%d,\"time_over\":%d,\"ui_round\":%d,"
             "\"steps\":%d,\"final_turn\":%d,\"wall_down\":%d,\"wall_up\":%d,\"logic\":\"%#lx\",\"cursor\":\"%#lx\","
             "\"address_mirrored\":%s,\"ms\":%.2f}\n",
             k->index, k->label, zf, (int)(CALL1(0x9D70AC, logic) & 1), (int)(CALL1(0x9D70BC, logic) & 1),
             (turn + 1) / 2, steps, turn, (int32_t)CALL1(0xA0B8AC, down), (int32_t)CALL1(0xA0B8AC, up),
             (unsigned long)logic, (unsigned long)g_cursor,
             (g_lib_mirrored && g_heap_mirrored) ? "true" : "false",
             (t1.tv_sec - t0.tv_sec) * 1e3 + (t1.tv_nsec - t0.tv_nsec) / 1e6);
    emit_line(line);
}

static void run_case(struct kase *k) {
    struct timespec t0, t1;
    clock_gettime(CLOCK_MONOTONIC, &t0);
    g_case_path = k->path;
    g_case_json = (const u8 *)k->json;
    g_case_json_len = k->json_len;
    /* parse_replay_json */
    u8 *owner = bump(0xB0);
    CALL1(0xAF6A68, owner);
    u8 *spath = cpp_string(k->path);
    if (!(CALL2(0xAF8674, owner, spath) & 1) || *(u32 *)(owner + 0xA0)) fatal("Original RapidJSON rejected complete Replay JSON");
    u8 *replay = bump(0x150);
    CALL1(0x75DFD4, replay);
    if (!(CALL2(0x9CFBC0, replay, owner + 0x48) & 1)) fatal("Original BattleReplay.parseFromJson rejected inputs");
    for (int side = 0; side < 2; side++) {
        u64 pi = (u64)replay + side * 0x68;
        u64 begin = rd64(pi + 0x48), end = rd64(pi + 0x50);
        if (end - begin != (u64)k->n[side] * 64) fatal("Original Replay Card vector count/stride differs");
        for (int c = 0; c < k->n[side]; c++) {
            int32_t *f = k->cards[side][c].f; /* id level stars inscription rune skin */
            if (!CALL2(0xA395DC, g_config, f[0])) fatal("Unknown native card ID");
            if (f[3] && !CALL2(0xA38754, g_config, f[3])) fatal("Unknown native blessing skill ID");
            if (f[4] && !CALL2(0xA38754, g_config, f[4])) fatal("Unknown native blessing skill ID");
            if (f[5] && !CALL2(0xA3C284, g_config, f[5])) fatal("Unknown native skin ID");
            u8 *card = bump(0x40);
            CALL1(0x9D2A7C, card);
            CALL7(0x9D2AA4, card, f[0], f[1], f[2], f[3], f[4], f[5]);
            u64 parsed = begin + (u64)c * 64;
            if (rd32s(parsed + 8) != f[0]) fatal("Original Replay Card did not preserve fields");
            CALL1(0x9D341C, parsed);
            CALL1(0x9D2BB8, parsed);
            CALL1(0x9D2DC0, parsed);
        }
    }
    CALL1(0xAF6B18, owner);
    /* initialize_started_battle */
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
    if (k->pos < 0) { run_normal(k, logic, vec, replay); return; }
    CALL6(0x9D6C88, logic, vec[0], vec[1], k->pos, k->gate, k->hp);
    CALL2(0x9D91D8, logic, k->max_turns);
    if (rd32s((u64)logic + 0x38) != k->max_turns) fatal("original_rotation_maxTurn_readback");
    CALL3(0x9D6F98, logic, replay, replay + 0x68);
    CALL2(0x9D7010, logic, replay + 0xD0);
    /* 開戰前讀回（runner.initialize_started_battle 的原生 getter 呼叫，依同順序） */
    for (int side = 0; side < 2; side++) {
        u64 player = rd64((u64)logic + side * 8);
        u64 deck = player + 8, cnt = pointer_deque_size(deck);
        if (cnt != (u64)k->n[side]) fatal("complete_original_deck_count");
        for (u64 i = 0; i < cnt; i++) {
            u64 inst = pointer_deque_at(deck, i);
            CALL1(0x9DB25C, inst); CALL1(0x9DB274, inst); CALL1(0x9DB284, inst); CALL1(0x9DB28C, inst);
            CALL1(0x9DB27C, inst); CALL1(0x9DB26C, inst);
        }
        u64 sp = rd64(player + 0x168);
        if (sp) {
            int param = strategy_param(rd64(sp + 0x20));
            CALL3(0xA3C7F0, g_config, param, rd32s(sp + 0x14));
            CALL1(0x9E0E38, sp);
        }
        CALL1(0xA0B8AC, player);
    }
    u64 up = rd64((u64)logic + 8);
    g_primary = (u8 *)pointer_deque_at(up + 8, (u64)k->pos);
    if (rd32s((u64)g_primary + 0x84) != k->hp || rd32s((u64)g_primary + 0x88) != k->hp) fatal("original_Guild_birth_HP_tuple_override_readback");
    g_active = 1;                       /* observer.bind_originals */
    CALL1(0x9D71D8, logic);             /* original start */
    int steps = 0;
    while (!CALL1(0x9D70A4, logic)) {
        if (++steps > MAX_STEPS) fatal("microstep budget exhausted");
        CALL1(0x9D7424, logic);
    }
    clock_gettime(CLOCK_MONOTONIC, &t1);
    int32_t turn = rd32s((u64)logic + 0x28);
    char line[1000];
    snprintf(line, sizeof line,
             "{\"index\":%d,\"label\":\"%s\",\"primary_known\":%lld,\"ui_round\":%d,\"steps\":%d,\"final_turn\":%d,"
             "\"primary_calls\":%lld,\"lethal_unverified\":%lld,\"primary_freed\":%d,\"logic\":\"%#lx\",\"cursor\":\"%#lx\","
             "\"address_mirrored\":%s,\"primary_hp_end\":%d,\"primary_hp_min\":%d,\"ms\":%.2f}\n",
             k->index, k->label, g_primary_known, (turn + 1) / 2, steps, turn, g_primary_calls, g_lethal_unverified,
             g_primary_freed, (unsigned long)logic, (unsigned long)g_cursor,
             (g_lib_mirrored && g_heap_mirrored) ? "true" : "false",
             g_primary_freed ? -1 : rd32s((u64)g_primary + 0x84), g_primary_min,
             (t1.tv_sec - t0.tv_sec) * 1e3 + (t1.tv_nsec - t0.tv_nsec) / 1e6);
    emit_line(line);
}

/* cases.tsv：index label path pos gate hp max_turns n_down 6*n n_up 6*n json */
static struct kase *read_cases(const char *dir, int *count) {
    char path[600];
    snprintf(path, sizeof path, "%s/cases.tsv", dir);
    size_t n;
    char *text = (char *)read_file(path, &n);
    int cap = 64, m = 0;
    struct kase *ks = calloc((size_t)cap, sizeof *ks);
    char *save = NULL;
    for (char *line = strtok_r(text, "\n", &save); line; line = strtok_r(NULL, "\n", &save)) {
        if (!*line || *line == '#') continue;
        if (m == cap) { cap *= 2; ks = realloc(ks, (size_t)cap * sizeof *ks); memset(ks + m, 0, (size_t)(cap - m) * sizeof *ks); }
        struct kase *k = &ks[m];
        char *f[200];
        int nf = 0;
        for (char *p = line; nf < 200;) {
            f[nf++] = p;
            char *t = strchr(p, '\t');
            if (!t) break;
            *t = 0;
            p = t + 1;
        }
        int i = 0;
        if (nf < 9) fatal("bad case line");
        k->index = atoi(f[i++]);
        snprintf(k->label, sizeof k->label, "%s", f[i++]);
        snprintf(k->path, sizeof k->path, "%s", f[i++]);
        k->pos = atoi(f[i++]); k->gate = atoi(f[i++]); k->hp = atoi(f[i++]); k->max_turns = atoi(f[i++]);
        for (int s = 0; s < 2; s++) {
            k->n[s] = atoi(f[i++]);
            if (k->n[s] > 16 || i + 6 * k->n[s] > nf) fatal("bad card count");
            for (int c = 0; c < k->n[s]; c++) for (int j = 0; j < 6; j++) k->cards[s][c].f[j] = atoi(f[i++]);
        }
        if (i != nf - 1) fatal("bad case field count");
        k->json = f[i];
        k->json_len = strlen(f[i]);
        m++;
    }
    *count = m;
    return ks;
}

int main(int argc, char **argv) {
    if (argc < 3) {
        fprintf(stderr, "usage: %s <libMyGame.so> <export-dir> [-j N] [-n N]\n", argv[0]);
        return 1;
    }
    int jobs = 1, limit = -1;
    for (int i = 3; i + 1 < argc; i += 2) {
        if (!strcmp(argv[i], "-j")) jobs = atoi(argv[i + 1]);
        else if (!strcmp(argv[i], "-n")) limit = atoi(argv[i + 1]);
    }
    struct sigaction sa = {0};
    sa.sa_sigaction = on_fault;
    sa.sa_flags = SA_SIGINFO | SA_ONSTACK;
    static u8 altstack[65536];
    stack_t ss = {.ss_sp = altstack, .ss_size = sizeof altstack};
    sigaltstack(&ss, NULL);
    sigaction(SIGSEGV, &sa, NULL);
    sigaction(SIGBUS, &sa, NULL);
    sigaction(SIGILL, &sa, NULL);
    sigaction(SIGFPE, &sa, NULL);
    sigaction(SIGABRT, &sa, NULL);
    struct timespec t0, t1;
    clock_gettime(CLOCK_MONOTONIC, &t0);
    load_library(argv[1]);
    g_orig_receive_damage = (rd_fn)(B + 0x9DD05C);
    void *h = mmap((void *)WANT_HEAP, HEAP_SIZE, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_FIXED_NOREPLACE | MAP_NORESERVE, -1, 0);
    if (h == MAP_FAILED || h != (void *)WANT_HEAP) {
        if (h != MAP_FAILED) munmap(h, HEAP_SIZE);
        h = mmap(NULL, HEAP_SIZE, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_NORESERVE, -1, 0);
        if (h == MAP_FAILED) fatal("heap mmap failed");
    }
    g_heap = h;
    g_heap_mirrored = (h == (void *)WANT_HEAP);
    g_cursor = (u64)h;
    g_shadow = mmap(NULL, (HEAP_SIZE / 16) * 4, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_NORESERVE, -1, 0);
    /* NativeBattle.__init__ 的主機配置順序：errno(16)、FileUtils vtable(0x28)、instance(16) */
    g_errno_slot = bump(16);
    u64 *vtable = bump(0x28);
    g_fu_instance = bump(16);
    vtable[4] = (u64)my_get_file_data;
    g_fu_instance[0] = (u64)vtable;
    boot(argv[2]);
    int count;
    struct kase *ks = read_cases(argv[2], &count);
    if (limit >= 0 && limit < count) count = limit;
    clock_gettime(CLOCK_MONOTONIC, &t1);
    fprintf(stderr, "boot %.3f s, cold cursor %#lx, lib %s, heap %s, cases %d, jobs %d\n",
            (t1.tv_sec - t0.tv_sec) + (t1.tv_nsec - t0.tv_nsec) / 1e9, (unsigned long)g_cursor,
            g_lib_mirrored ? "0x10000000" : "relocated", g_heap_mirrored ? "0x20000000" : "relocated", count, jobs);
    fflush(stdout);
    /* 每場 fork 一個子程序：子程序繼承冷啟動後的完整狀態（等同 Python 的 restore(cold_checkpoint)），
       跑完即丟棄，場與場之間不共用任何可變狀態。結果經共用管道回傳（單行 < PIPE_BUF，寫入不交錯）。 */
    int fds[2];
    if (pipe(fds)) fatal("pipe");
    fcntl(fds[0], F_SETFL, O_NONBLOCK);
    pid_t *pids = calloc((size_t)count, sizeof *pids);
    int next = 0, running = 0, done = 0;
    char buf[16384];
    size_t have = 0;
    clock_gettime(CLOCK_MONOTONIC, &t0);
    while (done < count) {
        while (running < jobs && next < count) {
            pid_t p = fork();
            if (p == 0) {
                close(fds[0]);
                g_out_fd = fds[1];
                g_case_index = ks[next].index;
                g_case_label = ks[next].label;
                alarm(120); /* 單場時間上限（Python 端 wall_seconds 600 為整批上限） */
                run_case(&ks[next]);
                _exit(0);
            }
            if (p < 0) fatal("fork failed");
            pids[next++] = p;
            running++;
        }
        int status;
        pid_t p = waitpid(-1, &status, 0);
        if (p < 0) fatal("waitpid failed");
        running--;
        done++;
        int code = WIFEXITED(status) ? WEXITSTATUS(status) : -1;
        if (code != 0 && code != 2 && code != 3) {
            for (int i = 0; i < next; i++)
                if (pids[i] == p)
                    printf("{\"index\":%d,\"label\":\"%s\",\"error\":\"child terminated status %d\"}\n", ks[i].index, ks[i].label, status);
        }
        for (;;) { /* 子程序結束前已寫完結果，這裡把管道讀空 */
            ssize_t r = read(fds[0], buf + have, sizeof buf - have - 1);
            if (r <= 0) break;
            have += (size_t)r;
            char *nl;
            while ((nl = memchr(buf, '\n', have))) {
                fwrite(buf, 1, (size_t)(nl - buf + 1), stdout);
                have -= (size_t)(nl - buf + 1);
                memmove(buf, nl + 1, have);
            }
        }
    }
    fflush(stdout);
    close(fds[1]);
    if (have) fwrite(buf, 1, have, stdout);
    clock_gettime(CLOCK_MONOTONIC, &t1);
    double wall = (t1.tv_sec - t0.tv_sec) + (t1.tv_nsec - t0.tv_nsec) / 1e9;
    fprintf(stderr, "ran %d cases in %.3f s (%.1f cases/s, %d jobs)\n", count, wall, count / wall, jobs);
    return 0;
}

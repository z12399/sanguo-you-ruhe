/* Fixed-package, read-only /proc memory transport. No ptrace or game writes.
 * stdin: repeated LE {uint64 address, uint32 count}; stdout: SGR1 then
 * LE {int32 positive_errno_or_zero, uint32 returned_count} + returned bytes.
 */
#define _FILE_OFFSET_BITS 64
#define _POSIX_C_SOURCE 200809L
#include <errno.h>
#include <fcntl.h>
#include <limits.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#define MAX_READ (1024U * 1024U)
static const char PACKAGE[] = "org.longs.cardgame.google";

static int read_all(int fd, unsigned char *buffer, size_t size) {
    size_t used = 0;
    while (used < size) {
        ssize_t got = read(fd, buffer + used, size - used);
        if (got < 0 && errno == EINTR) continue;
        if (got < 0) return -1;
        if (got == 0) return used == 0 ? 0 : -1;
        used += (size_t)got;
    }
    return 1;
}

static int write_all(int fd, const unsigned char *buffer, size_t size) {
    size_t used = 0;
    while (used < size) {
        ssize_t wrote = write(fd, buffer + used, size - used);
        if (wrote < 0 && errno == EINTR) continue;
        if (wrote <= 0) return -1;
        used += (size_t)wrote;
    }
    return 0;
}

static uint32_t le32(const unsigned char *p) {
    return (uint32_t)p[0] | (uint32_t)p[1] << 8 | (uint32_t)p[2] << 16 | (uint32_t)p[3] << 24;
}

static uint64_t le64(const unsigned char *p) {
    return (uint64_t)le32(p) | (uint64_t)le32(p + 4) << 32;
}

static void put32(unsigned char *p, uint32_t value) {
    for (unsigned i = 0; i < 4; ++i) p[i] = (unsigned char)(value >> (i * 8));
}

static int reply(int error, const unsigned char *buffer, uint32_t count) {
    unsigned char header[8];
    put32(header, (uint32_t)error);
    put32(header + 4, count);
    if (write_all(STDOUT_FILENO, header, sizeof(header)) < 0) return -1;
    return count ? write_all(STDOUT_FILENO, buffer, count) : 0;
}

static int read_proc(const char *path, char *buffer, size_t capacity, ssize_t *length) {
    int fd = open(path, O_RDONLY | O_CLOEXEC);
    if (fd < 0) return errno;
    ssize_t size;
    do { size = read(fd, buffer, capacity - 1); } while (size < 0 && errno == EINTR);
    int error = size < 0 ? errno : 0;
    close(fd);
    if (error) return error;
    if (size == 0 || (size_t)size == capacity - 1) return EINVAL;
    buffer[size] = 0;
    *length = size;
    return 0;
}

/* starttime binds a PID incarnation, even when the same PID is later reused. */
static int identity(int pid, uint64_t *starttime) {
    char path[64], buffer[4096];
    ssize_t length;
    snprintf(path, sizeof(path), "/proc/%d/cmdline", pid);
    int error = read_proc(path, buffer, sizeof(buffer), &length);
    if (error) return error;
    if ((size_t)length <= strlen(PACKAGE) ||
        memcmp(buffer, PACKAGE, sizeof(PACKAGE)) != 0) return EPERM;
    snprintf(path, sizeof(path), "/proc/%d/stat", pid);
    error = read_proc(path, buffer, sizeof(buffer), &length);
    if (error) return error;
    char *cursor = strrchr(buffer, ')');
    if (!cursor || cursor[1] != ' ') return EINVAL;
    cursor += 2; /* field3 starts after comm's final close parenthesis. */
    for (int field = 3; field <= 22; ++field) {
        while (*cursor == ' ') ++cursor;
        if (!*cursor) return EINVAL;
        char *end = cursor;
        while (*end && *end != ' ' && *end != '\n') ++end;
        if (field == 22) {
            if (cursor == end) return EINVAL;
            for (char *digit = cursor; digit != end; ++digit)
                if (*digit < '0' || *digit > '9') return EINVAL;
            char saved = *end, *parsed;
            *end = 0;
            errno = 0;
            unsigned long long value = strtoull(cursor, &parsed, 10);
            int invalid = errno || parsed != end;
            *end = saved;
            if (invalid) return EINVAL;
            *starttime = (uint64_t)value;
            return 0;
        }
        cursor = end;
    }
    return EINVAL;
}

int main(int argc, char **argv) {
    if (argc != 2 || !argv[1][0]) return 64;
    for (const char *c = argv[1]; *c; ++c) if (*c < '0' || *c > '9') return 64;
    errno = 0;
    unsigned long parsed = strtoul(argv[1], NULL, 10);
    if (errno || parsed < 1 || parsed > INT_MAX) return 64;
    int pid = (int)parsed;
    uint64_t original_start, current_start;
    int error = identity(pid, &original_start);
    if (error) return 65;
    char path[64];
    snprintf(path, sizeof(path), "/proc/%d/mem", pid);
    int mem = open(path, O_RDONLY | O_CLOEXEC);
    if (mem < 0) return 66;
    error = identity(pid, &current_start);
    if (error || current_start != original_start) { close(mem); return 67; }
    unsigned char *buffer = malloc(MAX_READ);
    if (!buffer) { close(mem); return 68; }
    if (write_all(STDOUT_FILENO, (const unsigned char *)"SGR1", 4) < 0) {
        free(buffer); close(mem); return 69;
    }
    unsigned char request[12];
    int result;
    while ((result = read_all(STDIN_FILENO, request, sizeof(request))) > 0) {
        uint64_t address = le64(request);
        uint32_t count = le32(request + 8);
        error = 0;
        if (!count || count > MAX_READ || address > (uint64_t)INT64_MAX - count)
            error = EINVAL;
        if (!error) {
            error = identity(pid, &current_start);
            if (!error && current_start != original_start) error = ESRCH;
        }
        if (error) {
            if (reply(error, NULL, 0) < 0) break;
            continue;
        }
        ssize_t got;
        do { got = pread(mem, buffer, count, (off_t)address); } while (got < 0 && errno == EINTR);
        error = got < 0 ? errno : ((uint32_t)got != count ? EIO : 0);
        int identity_error = identity(pid, &current_start);
        if (identity_error || current_start != original_start) error = ESRCH;
        if (reply(error, error ? NULL : buffer, error ? 0 : count) < 0) break;
    }
    free(buffer);
    close(mem);
    return result < 0 ? 70 : 0;
}

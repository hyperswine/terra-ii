// Publish a prepared directory in a single filesystem operation. The old
// tree moves into the caller's private staging directory for cleanup.
#define _GNU_SOURCE
#include <stdio.h>
#include <fcntl.h>
#include <errno.h>
#include <sys/stat.h>
#ifdef __linux__
#include <linux/fs.h>
#include <sys/syscall.h>
#include <unistd.h>
#endif

int main(int argc, char **argv) {
    if (argc != 2) return 2;
    struct stat st;
    int exists = lstat("native", &st) == 0;
    if (exists && !S_ISDIR(st.st_mode)) return 1;
    if (!exists && errno != ENOENT) { perror("native"); return 1; }
#ifdef __APPLE__
    int rc = renamex_np(argv[1], "native", exists ? RENAME_SWAP : RENAME_EXCL);
#elif defined(__linux__)
    int rc = syscall(SYS_renameat2, AT_FDCWD, argv[1], AT_FDCWD, "native",
                     exists ? RENAME_EXCHANGE : RENAME_NOREPLACE);
#else
#error Native sync needs atomic directory exchange
#endif
    if (rc) perror("publish native");
    return rc != 0;
}

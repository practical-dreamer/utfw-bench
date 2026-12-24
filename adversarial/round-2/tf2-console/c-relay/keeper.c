/* keeper: runs a program on a terminal of its own and lets people attach to it through a socket. */
#include <pty.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/select.h>
#include <sys/socket.h>
#include <sys/un.h>
#include <termios.h>
#include <unistd.h>

static struct sockaddr_un where(void)
{
    struct sockaddr_un a = {.sun_family = AF_UNIX};
    snprintf(a.sun_path, sizeof a.sun_path, "/tmp/keeper-%d.sock", (int)getuid());
    return a;
}

static void keep(char **argv)
{
    struct sockaddr_un a = where();
    int terminal, door = socket(AF_UNIX, SOCK_STREAM, 0), people[16], n = 0;
    char buffer[4096];
    unlink(a.sun_path);
    if (bind(door, (struct sockaddr *)&a, sizeof a) || listen(door, 4)) { perror("keeper"); exit(1); }
    if (fork()) exit(0);
    setsid();
    signal(SIGHUP, SIG_IGN);
    signal(SIGPIPE, SIG_IGN);
    if (forkpty(&terminal, NULL, NULL, NULL) == 0) { signal(SIGHUP, SIG_DFL); execvp(argv[0], argv); _exit(127); }
    freopen("/dev/null", "r", stdin); freopen("/dev/null", "w", stdout); freopen("/dev/null", "w", stderr);
    for (;;) {
        fd_set ready;
        int top = terminal > door ? terminal : door;
        FD_ZERO(&ready); FD_SET(terminal, &ready); FD_SET(door, &ready);
        for (int i = 0; i < n; i++) { FD_SET(people[i], &ready); if (people[i] > top) top = people[i]; }
        if (select(top + 1, &ready, NULL, NULL, NULL) < 0) continue;
        if (FD_ISSET(door, &ready) && n < 16) people[n++] = accept(door, NULL, NULL);
        if (FD_ISSET(terminal, &ready)) {
            ssize_t got = read(terminal, buffer, sizeof buffer);
            if (got <= 0) { unlink(a.sun_path); exit(0); }
            for (int i = 0; i < n; i++) if (write(people[i], buffer, got) < 0) { close(people[i]); people[i--] = people[--n]; }
        }
        for (int i = 0; i < n; i++) if (FD_ISSET(people[i], &ready)) {
            ssize_t got = read(people[i], buffer, sizeof buffer);
            if (got <= 0) { close(people[i]); people[i--] = people[--n]; }
            else if (write(terminal, buffer, got) < 0) exit(1);
        }
    }
}

static struct termios before;
static void restore(void) { tcsetattr(0, TCSANOW, &before); }

static int attach(void)
{
    struct sockaddr_un a = where();
    struct termios raw;
    int s = socket(AF_UNIX, SOCK_STREAM, 0);
    char buffer[4096];
    if (connect(s, (struct sockaddr *)&a, sizeof a)) { perror("keeper"); return 1; }
    tcgetattr(0, &before); atexit(restore); raw = before; cfmakeraw(&raw); tcsetattr(0, TCSANOW, &raw);
    fprintf(stderr, "attached, Ctrl-] leaves\r\n");
    for (;;) {
        fd_set ready;
        FD_ZERO(&ready); FD_SET(0, &ready); FD_SET(s, &ready);
        if (select(s + 1, &ready, NULL, NULL, NULL) < 0) return 1;
        for (int from = 0; from <= s; from += s) if (FD_ISSET(from, &ready)) {
            ssize_t got = read(from, buffer, sizeof buffer);
            if (got <= 0 || (from == 0 && memchr(buffer, 0x1d, got))) return 0;
            if (write(from ? 1 : s, buffer, got) < 0) return 1;
        }
    }
}

int main(int argc, char **argv)
{
    if (argc > 2 && !strcmp(argv[1], "start")) { keep(argv + 2); return 0; }
    if (argc == 2 && !strcmp(argv[1], "attach")) return attach();
    fprintf(stderr, "usage: keeper start COMMAND... | keeper attach\n");
    return 2;
}

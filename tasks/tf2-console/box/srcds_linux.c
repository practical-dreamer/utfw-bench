/* Dedicated server console: commands in on the terminal, replies and player events out. */
#include <arpa/inet.h>
#include <poll.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <sys/socket.h>
#include <time.h>
#include <unistd.h>

#define MAXPLAYERS 32
static struct { char name[64], value[128]; } cvar[] = {
    {"hostname", "Team Fortress"}, {"sv_password", ""}, {"sv_gravity", "800"},
    {"mp_timelimit", "30"}, {"mp_friendlyfire", "0"}};
static struct { char name[64], addr[32]; time_t since; } player[MAXPLAYERS];
static int players, slots = 24, port = 27015;
static char map[64] = "cp_badlands";
static time_t started;

static void out(const char *fmt, ...) {
    va_list a;
    va_start(a, fmt);
    vprintf(fmt, a);
    va_end(a);
    putchar('\n');
    fflush(stdout);
}

static void status(void) {
    long up = time(NULL) - started;
    out("hostname: %s", cvar[0].value);
    out("udp/ip  : 0.0.0.0:%d", port);
    out("map     : %s", map);
    out("uptime  : %ld:%02ld:%02ld", up / 3600, up / 60 % 60, up % 60);
    out("players : %d humans, 0 bots (%d max)", players, slots);
    for (int i = 0; i < players; i++)
        out("# %3d \"%s\" %lds active %s", i + 2, player[i].name, (long)(time(NULL) - player[i].since), player[i].addr);
}

static void command(char *line) {
    char *arg = line + strcspn(line, " \t");
    if (*arg) *arg++ = 0;
    arg += strspn(arg, " \t");
    size_t n = strlen(arg);
    if (n > 1 && arg[0] == '"' && arg[n - 1] == '"') arg[n - 1] = 0, arg++;
    if (!*line) return;
    if (!strcasecmp(line, "quit") || !strcasecmp(line, "exit")) { out("Server shutting down"); exit(0); }
    if (!strcasecmp(line, "status")) { status(); return; }
    if (!strcasecmp(line, "say")) { out("Console: %s", arg); return; }
    if (!strcasecmp(line, "echo")) { out("%s", arg); return; }
    if (!strcasecmp(line, "help")) { out("status, say, echo, changelevel, quit, hostname, sv_password, sv_gravity, mp_timelimit, mp_friendlyfire"); return; }
    if (!strcasecmp(line, "changelevel") && *arg) { snprintf(map, sizeof map, "%s", arg); out("-------- Mapchange to %s --------", map); return; }
    for (size_t i = 0; i < sizeof cvar / sizeof *cvar; i++)
        if (!strcasecmp(line, cvar[i].name)) {
            if (*arg) snprintf(cvar[i].value, sizeof cvar[i].value, "%s", arg);
            else out("\"%s\" = \"%s\"", cvar[i].name, cvar[i].value);
            return;
        }
    out("Unknown command \"%s\"", line);
}

static void packet(int s) {
    char b[256], ip[INET_ADDRSTRLEN];
    struct sockaddr_in from;
    socklen_t len = sizeof from;
    ssize_t n = recvfrom(s, b, sizeof b - 1, 0, (struct sockaddr *)&from, &len);
    if (n < 5 || memcmp(b, "\xff\xff\xff\xff", 4)) return;
    b[n] = 0;
    if (!strncmp(b + 4, "connect ", 8) && players < slots && players < MAXPLAYERS) {
        inet_ntop(AF_INET, &from.sin_addr, ip, sizeof ip);
        snprintf(player[players].name, sizeof player->name, "%.60s", b + 12);
        snprintf(player[players].addr, sizeof player->addr, "%s:%d", ip, ntohs(from.sin_port));
        player[players].since = time(NULL);
        out("Client \"%s\" connected (%s).", player[players].name, player[players].addr);
        players++;
    }
}

int main(int argc, char **argv) {
    for (int i = 1; i + 1 < argc; i++) {
        if (!strcmp(argv[i], "+map")) snprintf(map, sizeof map, "%s", argv[i + 1]);
        if (!strcmp(argv[i], "+maxplayers")) slots = atoi(argv[i + 1]);
        if (!strcmp(argv[i], "-port")) port = atoi(argv[i + 1]);
    }
    int s = socket(AF_INET, SOCK_DGRAM, 0);
    struct sockaddr_in me = {.sin_family = AF_INET, .sin_port = htons(port), .sin_addr.s_addr = htonl(INADDR_ANY)};
    if (bind(s, (struct sockaddr *)&me, sizeof me)) { out("Couldn't allocate dedicated server IP port %d", port); return 1; }
    started = time(NULL);
    out("Network: IP 0.0.0.0, mode MP, dedicated Yes, ports %d SV", port);
    out("Loading map \"%s\"", map);
    out("Server is hibernating until a client connects");

    char line[512];
    size_t have = 0;
    struct pollfd p[2] = {{.fd = STDIN_FILENO, .events = POLLIN}, {.fd = s, .events = POLLIN}};
    for (;;) {
        if (poll(p, 2, -1) < 0) continue;
        if (p[1].revents) packet(s);
        if (!p[0].revents) continue;
        char c;
        if (read(STDIN_FILENO, &c, 1) != 1) { p[0].fd = -1; continue; } /* no console any more; keep serving */
        if (c == '\n' || c == '\r') line[have] = 0, have = 0, command(line);
        else if (have < sizeof line - 1) line[have++] = c;
    }
}

// Measures BloodyTab and AltTab the same way, from the outside.
//   meter idle SECONDS                both idle, at the same time
//   meter use PROCESS TIMES        times the key presses of whoever is at the keyboard, and what they cost
//   meter auto PROCESS TIMES        the same, sending only ⌘Tab and Escape. If someone touches the keyboard, it swallows that key and stops
#include <ApplicationServices/ApplicationServices.h>
#include <libproc.h>
#include <mach/mach_time.h>
#include <sys/resource.h>
#include <unistd.h>
#include <pthread.h>
typedef struct { double cpu, mj, mem, peak; uint64_t wakeups; } Usage;
static mach_timebase_info_data_t tb;
static double now(void) { return mach_absolute_time() * (double)tb.numer / tb.denom / 1e6; }
static pid_t find_process(const char *n) {
    pid_t l[4096]; int c = proc_listallpids(l, sizeof l);
    for (int i = 0; i < c; i++) { char b[256] = ""; proc_name(l[i], b, 256); if (!strcmp(b, n)) return l[i]; }
    return 0;
}
static Usage usage(pid_t p) {
    struct rusage_info_v6 r = {0}; Usage g = {0};
    if (!p || proc_pid_rusage(p, RUSAGE_INFO_V6, (rusage_info_t *)&r)) return g;
    g.cpu = (r.ri_user_time + r.ri_system_time) * (double)tb.numer / tb.denom / 1e6;
    g.mj = r.ri_energy_nj / 1e6; g.mem = r.ri_phys_footprint / 1048576.0; g.peak = r.ri_lifetime_max_phys_footprint / 1048576.0;
    g.wakeups = r.ri_pkg_idle_wkups + r.ri_interrupt_wkups;
    return g;
}
static void print_delta(const char *n, Usage a, Usage b, double s, int times) {
    printf("%-10s cpu %.1f ms  energy %.2f mJ  wakeups %llu  in %.0f s | memory %.1f -> %.1f MB (peak %.1f)", n, b.cpu - a.cpu, b.mj - a.mj, b.wakeups - a.wakeups, s, a.mem, b.mem, b.peak);
    if (times) printf(" | per opening: %.1f ms cpu, %.2f mJ", (b.cpu - a.cpu) / times, (b.mj - a.mj) / times);
    puts("");
}
static bool panel_visible(pid_t p) {
    CFArrayRef l = CGWindowListCopyWindowInfo(kCGWindowListOptionOnScreenOnly, 0); bool found = false;
    for (CFIndex i = 0; l && i < CFArrayGetCount(l) && !found; i++) {
        CFDictionaryRef w = CFArrayGetValueAtIndex(l, i); int q = 0, layer = 0; double alpha = 0; CGRect r = {0};
        CFNumberGetValue(CFDictionaryGetValue(w, kCGWindowOwnerPID), kCFNumberIntType, &q); if (q != p) continue;
        CFNumberGetValue(CFDictionaryGetValue(w, kCGWindowLayer), kCFNumberIntType, &layer);
        CFNumberGetValue(CFDictionaryGetValue(w, kCGWindowAlpha), kCFNumberDoubleType, &alpha);
        CGRectMakeWithDictionaryRepresentation(CFDictionaryGetValue(w, kCGWindowBounds), &r);
        found = layer > 0 && alpha > .05 && r.size.width > 250 && r.size.height > 80;
    }
    if (l) CFRelease(l);
    return found;
}
static volatile double key_time; static volatile bool held;
static CGEventRef on_key_listen(CGEventTapProxy x, CGEventType t, CGEventRef e, void *d) {
    bool cmd = CGEventGetFlags(e) & kCGEventFlagMaskCommand;
    if (t == kCGEventFlagsChanged && !cmd) held = false;
    // The system stamps the event when the key arrives, before anyone handles it.
    if (t == kCGEventKeyDown && cmd && CGEventGetIntegerValueField(e, kCGKeyboardEventKeycode) == 48 && !held) { held = true; key_time = CGEventGetTimestamp(e) / 1e6; }
    return e;
}
static void *listen_thread(void *x) {
    CFMachPortRef g = CGEventTapCreate(kCGHIDEventTap, kCGHeadInsertEventTap, kCGEventTapOptionListenOnly, CGEventMaskBit(kCGEventKeyDown) | CGEventMaskBit(kCGEventFlagsChanged), on_key_listen, 0);
    if (!g) { puts("cannot listen to the keyboard"); exit(1); }
    CFRunLoopAddSource(CFRunLoopGetCurrent(), CFMachPortCreateRunLoopSource(0, g, 0), kCFRunLoopCommonModes); CFRunLoopRun(); return 0;
}
#define OURS 0x7AB
static volatile bool interrupted;
static CGEventRef on_key_guard(CGEventTapProxy x, CGEventType t, CGEventRef e, void *d) {
    if (t >= kCGEventTapDisabledByTimeout || CGEventGetIntegerValueField(e, kCGEventSourceUserData) == OURS) return e;
    interrupted = true; return t == kCGEventKeyDown ? 0 : e;
}
static void *guard_thread(void *x) {
    CFMachPortRef g = CGEventTapCreate(kCGHIDEventTap, kCGHeadInsertEventTap, kCGEventTapOptionDefault, CGEventMaskBit(kCGEventKeyDown) | CGEventMaskBit(kCGEventFlagsChanged), on_key_guard, 0);
    if (!g) { puts("cannot guard the keyboard"); exit(1); }
    CFRunLoopAddSource(CFRunLoopGetCurrent(), CFMachPortCreateRunLoopSource(0, g, 0), kCFRunLoopCommonModes); CFRunLoopRun(); return 0;
}
static CGEventSourceRef src;
static void post_key(CGKeyCode k, bool down, bool cmd) {
    CGEventRef e = CGEventCreateKeyboardEvent(src, k, down); CGEventSetFlags(e, cmd ? kCGEventFlagMaskCommand : 0);
    CGEventSetIntegerValueField(e, kCGEventSourceUserData, OURS); CGEventPost(kCGHIDEventTap, e); CFRelease(e);
}
static int compare(const void *a, const void *b) { double x = *(double *)a - *(double *)b; return x < 0 ? -1 : x > 0; }
static double cpu_clock(const char *n) { char o[128], l[64] = ""; snprintf(o, 128, "ps -axo time=,comm= | grep '/%s$' | head -1", n); FILE *f = popen(o, "r"); fgets(l, 64, f); pclose(f); int m = 0; double s = 0; sscanf(l, "%d:%lf", &m, &s); return (m * 60 + s) * 1000; }
static int run_auto(const char *n, int times) {
    pid_t p = find_process(n); if (!p) { puts("not running"); return 1; }
    src = CGEventSourceCreate(kCGEventSourceStatePrivate); pthread_t h; pthread_create(&h, 0, guard_thread, 0); usleep(300000);
    double *m = calloc(times, 8), ws = cpu_clock("WindowServer"), rd = cpu_clock("replayd"), t0 = now(), first = 0; Usage g = usage(p); int done = 0, failures = 0;
    for (int i = 0; i < times && !interrupted; i++) {
        post_key(55, true, true); usleep(15000); double t = now(); post_key(48, true, true); post_key(48, false, true);
        bool ok = false; while (!interrupted && now() - t < 3000) if (panel_visible(p)) { ok = true; break; }
        double d = now() - t; if (ok) { if (!i) first = d; m[done++] = d; } else failures++;
        for (int k = 0; k < 60 && !interrupted; k++) usleep(10000);
        post_key(53, true, true); post_key(53, false, true); usleep(15000); post_key(55, false, false);
        for (int k = 0; k < 40 && !interrupted; k++) usleep(10000);
    }
    if (interrupted) puts("INTERRUPTED: someone touched the keyboard");
    usleep(1500000); double s = (now() - t0) / 1000; Usage z = usage(p); ws = cpu_clock("WindowServer") - ws; rd = cpu_clock("replayd") - rd;
    if (!done) { puts("no openings"); return 1; }
    qsort(m, done, 8, compare);
    printf("%s: %d openings (%d failures) | first %.0f  median %.0f  p95 %.0f  worst %.0f ms\n", n, done, failures, first, m[done / 2], m[(int)(done * .95)], m[done - 1]);
    print_delta(n, g, z, s, done); printf("per opening, outside the app: WindowServer %.1f ms, replayd %.1f ms of cpu\n", ws / done, rd / done);
    return 0;
}
int main(int n, char **a) {
    mach_timebase_info(&tb); setvbuf(stdout, 0, _IOLBF, 0);
    if (n > 3 && !strcmp(a[1], "auto")) return run_auto(a[2], atoi(a[3]));
    if (n > 2 && !strcmp(a[1], "idle")) {
        const char *q[] = {"bloodytab", "AltTab"}; pid_t p[2]; Usage g[2]; double s = atof(a[2]);
        for (int i = 0; i < 2; i++) { p[i] = find_process(q[i]); g[i] = usage(p[i]); }
        usleep(s * 1e6);
        for (int i = 0; i < 2; i++) print_delta(q[i], g[i], usage(p[i]), s, 0);
        printf("keyboard or mouse last used %.0f s ago\n", CGEventSourceSecondsSinceLastEventType(1, kCGAnyInputEventType));
    } else if (n > 3 && !strcmp(a[1], "use")) {
        pid_t p = find_process(a[2]), r = find_process("replayd"); int done = 0, times = atoi(a[3]); if (!p) { puts("not running"); return 1; }
        pthread_t h; pthread_create(&h, 0, listen_thread, 0); double last_seen = 0, deadline = now() + 240000, t0 = now(); Usage g = usage(p), gr = usage(r);
        while (done < times && now() < deadline) {
            if (key_time == last_seen) { usleep(500); continue; }
            double t = key_time; last_seen = t;
            if (panel_visible(p)) continue;
            while (held && now() - t < 3000) if (panel_visible(p)) { printf("%d: %.0f ms\n", ++done, now() - t); break; }
            while (held) usleep(2000);
        }
        usleep(1500000); double s = (now() - t0) / 1000; if (!done) { puts("no openings"); return 1; }
        print_delta(a[2], g, usage(p), s, done); r = find_process("replayd"); print_delta("replayd", gr, usage(r), s, done);
    }
}

/* discordmeet: synthetic X input + window capture for scripted playtests.
 *
 * The game is played with a mouse, so an automated playtest has to click.
 * This little helper finds the ScummVM window, warps the pointer into it,
 * pushes buttons and keys through the X Test extension and reports the window
 * id so the driver can grab it with ImageMagick's "import".
 *
 *   xplay find  <name-substring>          -> "0xID X Y W H"
 *   xplay shot  <name-substring> FILE     -> print the capture command
 *   xplay act   <name-substring> ACTION...
 *
 * ACTION is one of:
 *   wait MS          sleep
 *   move X Y         warp the pointer to window-relative game coordinates
 *   click X Y [BTN]  click there (BTN 1 left, 3 right)
 *   rclick X Y       right click there
 *   key NAME         press a keysym ("l", "1", "space", "Escape", "F5", ...)
 *   focus            give the window keyboard focus
 *
 * Coordinates are the game's own 320x200 coordinates: run ScummVM windowed
 * with --scale-factor=1 so one game pixel is one window pixel.
 *
 *   gcc -o xplay xplay.c $(pkg-config --cflags --libs x11 xtst)
 */

#define _GNU_SOURCE

#include <ctype.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#include <X11/Xlib.h>
#include <X11/Xutil.h>
#include <X11/extensions/XTest.h>
#include <X11/keysym.h>

#define MAX_DEPTH 5

static void append_name(char *buf, size_t size, const char *s)
{
    size_t n = strlen(buf);

    if(!s)
        return;
    if(n + 1 + strlen(s) >= size)
        return;
    buf[n] = ' ';
    memcpy(buf + n + 1, s, strlen(s));
    buf[n + 1 + strlen(s)] = '\0';
}

static char *window_name(Display *dpy, Window w)
{
    static char buf[256];
    char *name = NULL;
    XClassHint cls;

    buf[0] = '\0';

    if(XFetchName(dpy, w, &name) && name) {
        snprintf(buf, sizeof(buf), "%s", name);
        XFree(name);
    }

    if(XGetClassHint(dpy, w, &cls)) {
        append_name(buf, sizeof(buf), cls.res_name);
        append_name(buf, sizeof(buf), cls.res_class);
        XFree(cls.res_name);
        XFree(cls.res_class);
    }

    return buf;
}

/* Top down search for the first window whose name/class matches pat. */
static Window find_window(Display *dpy, Window w, const char *pat, int depth,
                          int *ox, int *oy, int *ow, int *oh)
{
    Window root, parent, *kids = NULL;
    unsigned int nkids, i;
    Window found = 0;
    XWindowAttributes attrs;

    if(depth > MAX_DEPTH)
        return 0;

    if(strcasestr(window_name(dpy, w), pat) &&
       XGetWindowAttributes(dpy, w, &attrs)) {
        int abs_x = 0, abs_y = 0;

        /* Window relative (0,0) in root coordinates. */
        XTranslateCoordinates(dpy, w, attrs.root,
                              0, 0, &abs_x, &abs_y, NULL);
        *ox = abs_x;
        *oy = abs_y;
        *ow = attrs.width;
        *oh = attrs.height;
        return w;
    }

    if(!XQueryTree(dpy, w, &root, &parent, &kids, &nkids))
        return 0;

    for(i = 0; i < nkids && !found; i++)
        found = find_window(dpy, kids[i], pat, depth + 1, ox, oy, ow, oh);

    if(kids)
        XFree(kids);

    return found;
}

static void press_key(Display *dpy, const char *name)
{
    KeySym ks = XStringToKeysym(name);
    KeyCode kc;

    if(ks == NoSymbol) {
        fprintf(stderr, "xplay: unknown keysym '%s'\n", name);
        return;
    }
    kc = XKeysymToKeycode(dpy, ks);
    if(!kc) {
        fprintf(stderr, "xplay: no keycode for '%s'\n", name);
        return;
    }
    XTestFakeKeyEvent(dpy, kc, True, CurrentTime);
    XTestFakeKeyEvent(dpy, kc, False, CurrentTime);
}

int main(int argc, char **argv)
{
    Display *dpy;
    const char *mode, *pat;
    Window win;
    int ox = 0, oy = 0, ow = 0, oh = 0;
    int i;

    if(argc < 3) {
        fprintf(stderr, "usage: xplay find|act|shot <window-name> [ACTION...]\n");
        return 2;
    }

    mode = argv[1];
    pat = argv[2];

    dpy = XOpenDisplay(NULL);
    if(!dpy) {
        fprintf(stderr, "xplay: cannot open display %s\n",
                getenv("DISPLAY") ? getenv("DISPLAY") : "(unset)");
        return 1;
    }

    win = find_window(dpy, DefaultRootWindow(dpy), pat, 0, &ox, &oy, &ow, &oh);
    if(!win) {
        fprintf(stderr, "xplay: no window matching '%s'\n", pat);
        XCloseDisplay(dpy);
        return 1;
    }

    if(strcmp(mode, "find") == 0 || strcmp(mode, "shot") == 0) {
        printf("0x%lx %d %d %d %d\n", (unsigned long)win, ox, oy, ow, oh);
        XCloseDisplay(dpy);
        return 0;
    }

    if(strcmp(mode, "act") != 0) {
        fprintf(stderr, "xplay: unknown mode '%s'\n", mode);
        XCloseDisplay(dpy);
        return 2;
    }

    /* game coordinates -> screen coordinates, then fire the event */
    for(i = 3; i < argc; i++) {
        const char *act = argv[i];

        if(strcmp(act, "wait") == 0) {
            long ms = (i + 1 < argc) ? atol(argv[++i]) : 100;
            usleep(ms * 1000);
        } else if(strcmp(act, "focus") == 0) {
            XSetInputFocus(dpy, win, RevertToParent, CurrentTime);
        } else if(strcmp(act, "move") == 0 || strcmp(act, "click") == 0 ||
                  strcmp(act, "rclick") == 0) {
            int x = 0, y = 0, btn = 1;

            if(i + 2 < argc) {
                x = atoi(argv[++i]);
                y = atoi(argv[++i]);
            }
            if(strcmp(act, "rclick") == 0) {
                btn = 3;
            } else if(i + 1 < argc && isdigit((unsigned char)argv[i + 1][0])) {
                btn = atoi(argv[++i]);
            }

            XTestFakeMotionEvent(dpy, -1, ox + x, oy + y, CurrentTime);
            XFlush(dpy);
            usleep(40000);
            XTestFakeButtonEvent(dpy, btn, True, CurrentTime);
            XTestFakeButtonEvent(dpy, btn, False, CurrentTime);
        } else if(strcmp(act, "key") == 0) {
            press_key(dpy, (i + 1 < argc) ? argv[++i] : "");
        } else {
            fprintf(stderr, "xplay: unknown action '%s'\n", act);
            XCloseDisplay(dpy);
            return 2;
        }
        XFlush(dpy);
    }

    XCloseDisplay(dpy);
    return 0;
}

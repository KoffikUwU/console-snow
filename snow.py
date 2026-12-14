#!/usr/bin/env python3
"""console-snow — a cozy snowfall animation for your terminal (like cmatrix, but snow).

Zero external dependencies (Python 3 stdlib only).
Quit: q / Esc / Ctrl+C
"""
import argparse
import curses
import locale
import random
import sys

UNICODE_KINDS = [
    ("*", 0.45, 0.80, True),
    ("+", 0.35, 0.60, False),
    ("•", 0.25, 0.45, False),
    ("·", 0.15, 0.30, False),
    (".", 0.10, 0.22, False),
]

ASCII_KINDS = [
    ("*", 0.45, 0.80, True),
    ("+", 0.35, 0.60, False),
    ("o", 0.25, 0.45, False),
    (".", 0.15, 0.30, False),
    (",", 0.10, 0.22, False),
]

PALETTES = {
    "default": (1, 1, 2),          # white + cyan accents
    "white":   (1,),
    "cyan":    (2,),
    "magenta": (3, 3, 1),          # NilixOS magenta + white
    "blue":    (4, 4, 2),
    "green":   (5,),
    "rainbow": (1, 2, 3, 4, 5, 6),
}
PALETTE_ORDER = list(PALETTES.keys())

PILE_CHARS = (" ", ".", "_", "▄", "█")
PILE_CHARS_ASCII = (" ", ".", "_", "=", "#")


def init_colors():
    curses.start_color()
    try:
        curses.use_default_colors()
        bg = -1
    except curses.error:
        bg = curses.COLOR_BLACK

    curses.init_pair(1, curses.COLOR_WHITE, bg)
    curses.init_pair(2, curses.COLOR_CYAN, bg)
    curses.init_pair(3, curses.COLOR_MAGENTA, bg)
    curses.init_pair(4, curses.COLOR_BLUE, bg)
    curses.init_pair(5, curses.COLOR_GREEN, bg)
    curses.init_pair(6, curses.COLOR_YELLOW, bg)


def parse_args(argv=None):
    ap = argparse.ArgumentParser(
        prog="console-snow",
        description="A cozy snowfall animation for the Linux terminal (zero dependencies).",
    )
    ap.add_argument(
        "-c", "--color",
        choices=PALETTE_ORDER,
        default="default",
        help="Snow color palette (default: %(default)s)",
    )
    ap.add_argument(
        "-s", "--speed",
        type=float,
        default=1.0,
        help="Fall speed multiplier (default: 1.0)",
    )
    ap.add_argument(
        "-d", "--density",
        type=float,
        default=1.0,
        help="Snowflake density multiplier (default: 1.0)",
    )
    ap.add_argument(
        "-f", "--fps",
        type=int,
        default=20,
        help="Frames per second (default: 20)",
    )
    ap.add_argument(
        "-p", "--pile",
        action="store_true",
        help="Accumulate soft snowdrifts at the bottom of the screen",
    )
    ap.add_argument(
        "--ascii",
        action="store_true",
        help="Use pure ASCII characters (best for bare TTY fonts without Unicode)",
    )
    return ap.parse_args(argv)


def run(stdscr, args):
    try:
        curses.curs_set(0)
    except curses.error:
        pass
    fps = max(5, min(60, args.fps))
    stdscr.timeout(max(16, int(1000 / fps)))
    init_colors()

    kinds = ASCII_KINDS if args.ascii else UNICODE_KINDS
    pile_glyphs = PILE_CHARS_ASCII if args.ascii else PILE_CHARS
    palette_idx = PALETTE_ORDER.index(args.color)
    speed_mul = max(0.2, min(4.0, args.speed))
    density_mul = max(0.2, min(4.0, args.density))
    pile_on = args.pile
    paused = False

    h, w = stdscr.getmaxyx()
    flakes = []  # [x, y, speed, char, pair_id, bold]
    pile = [0.0] * max(1, w)
    wind = 0.0

    while True:
        key = stdscr.getch()
        if key in (ord("q"), ord("Q"), 27):
            break
        elif key == curses.KEY_LEFT:
            wind = max(-1.2, wind - 0.2)
        elif key == curses.KEY_RIGHT:
            wind = min(1.2, wind + 0.2)
        elif key == curses.KEY_UP:
            speed_mul = min(4.0, speed_mul + 0.15)
        elif key == curses.KEY_DOWN:
            speed_mul = max(0.2, speed_mul - 0.15)
        elif key in (ord("+"), ord("=")):
            density_mul = min(4.0, density_mul + 0.2)
        elif key in (ord("-"), ord("_")):
            density_mul = max(0.2, density_mul - 0.2)
        elif key in (ord("c"), ord("C")):
            palette_idx = (palette_idx + 1) % len(PALETTE_ORDER)
            pal = PALETTES[PALETTE_ORDER[palette_idx]]
            for f in flakes:
                f[4] = random.choice(pal)
        elif key in (ord("p"), ord("P")):
            pile_on = not pile_on
            if not pile_on:
                pile = [0.0] * max(1, w)
        elif key == ord(" "):
            paused = not paused
        elif key in (ord("r"), ord("R")):
            wind = 0.0
            speed_mul = 1.0
            density_mul = 1.0
            pile = [0.0] * max(1, w)
        elif key == curses.KEY_RESIZE:
            h, w = stdscr.getmaxyx()
            pile = [0.0] * max(1, w)
            flakes = [f for f in flakes if f[1] < h]

        if paused:
            continue

        nh, nw = stdscr.getmaxyx()
        if (nh, nw) != (h, w):
            h, w = nh, nw
            pile = [0.0] * max(1, w)
        if h < 2 or w < 2:
            continue

        # Wind drifts gently over time
        wind = max(-0.8, min(0.8, wind + random.uniform(-0.03, 0.03)))

        # Spawn new snowflakes along the top edge
        pal = PALETTES[PALETTE_ORDER[palette_idx]]
        spawns = max(1, int((w / 15.0) * density_mul))
        for _ in range(spawns):
            if random.random() < min(0.95, 0.7 * density_mul):
                ch, lo, hi, bold = random.choice(kinds)
                flakes.append([
                    random.uniform(0, w),
                    0.0,
                    random.uniform(lo, hi),
                    ch,
                    random.choice(pal),
                    bold,
                ])

        # Gently melt & smooth snowdrifts so they stay cozy
        if pile_on:
            max_pile = min(4.0, max(1.0, h * 0.15))
            for i in range(w):
                if pile[i] > 0.0:
                    pile[i] = max(0.0, pile[i] - 0.004)
            # Smooth sharp spikes with neighbors
            for i in range(1, w - 1):
                if pile[i] > pile[i - 1] + 0.6:
                    diff = (pile[i] - pile[i - 1]) * 0.15
                    pile[i] -= diff
                    pile[i - 1] += diff
                if pile[i] > pile[i + 1] + 0.6:
                    diff = (pile[i] - pile[i + 1]) * 0.15
                    pile[i] -= diff
                    pile[i + 1] += diff

        stdscr.erase()
        alive = []
        for f in flakes:
            f[1] += f[2] * speed_mul
            f[0] += wind * (0.5 + f[2]) + random.uniform(-0.08, 0.08)
            y = int(f[1])
            x = int(f[0]) % w
            floor_y = h - (int(pile[x]) if pile_on else 0)
            if y < floor_y:
                attr = curses.color_pair(f[4]) | (curses.A_BOLD if f[5] else 0)
                try:
                    stdscr.addstr(y, x, f[3], attr)
                except curses.error:
                    pass  # bottom-right cell
                alive.append(f)
            elif pile_on:
                pile[x] = min(max_pile, pile[x] + 0.18)
        flakes = alive

        # Draw accumulated snowdrifts at the bottom
        if pile_on:
            pile_attr = curses.color_pair(pal[0]) | curses.A_BOLD
            for x in range(w):
                lvl = pile[x]
                if lvl <= 0.05:
                    continue
                full_rows = int(lvl)
                frac = lvl - full_rows
                for row in range(full_rows):
                    py = h - 1 - row
                    if 0 <= py < h:
                        try:
                            stdscr.addstr(py, x, pile_glyphs[-1], pile_attr)
                        except curses.error:
                            pass
                top_y = h - 1 - full_rows
                idx = min(len(pile_glyphs) - 1, int(frac * len(pile_glyphs)))
                if idx > 0 and 0 <= top_y < h:
                    try:
                        stdscr.addstr(top_y, x, pile_glyphs[idx], pile_attr)
                    except curses.error:
                        pass

        stdscr.refresh()


def main(argv=None):
    args = parse_args(argv)
    locale.setlocale(locale.LC_ALL, "")
    try:
        curses.wrapper(run, args)
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())

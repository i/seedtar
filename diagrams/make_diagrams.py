#!/usr/bin/env python3
"""Generate the breadboard wiring diagrams used by PLAN.md.

Single source of truth for the breadboard layout: every part, the two holes
it plugs into, and the build step that adds it. Running this script rewrites
every diagrams/*.svg and prints the per-step hole tables (Markdown) that
PLAN.md uses, so the pictures and the tables can't disagree.

    python3 diagrams/make_diagrams.py > /tmp/tables.md

Breadboard: 830-hole board held upright, row 1 at the top, columns a-e left
of the middle gap and f-j right of it. Rails (long strips down each edge),
left to right: "L+" (red, +9V), "L-" (blue, ground), then after column j
"R+" (red, +9V) and "R-" (blue, ground). That is red, blue, red, blue, the
layout of the board this plan is built on.

Seed3: USB-C pointing up (off the top edge), pins in columns d and h,
rows 1-20. Column d row N is Seed pin N (1-20); column h row N is Seed pin
41-N (21-40).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path
from xml.sax.saxutils import escape

OUT_DIR = Path(__file__).resolve().parent

# ── Geometry ────────────────────────────────────────────────────────────────

P = 18  # hole pitch in px (0.1")
X0 = 360  # left margin (callouts live here)
Y0 = 110  # top margin (title + USB plug live here)
ROWS = 50  # rows drawn

# Column positions in pitch units. e→f is 3 pitches (0.3"), like a real board.
COL_X = {
    "L+": 0, "L-": 1,
    "a": 3, "b": 4, "c": 5, "d": 6, "e": 7,
    "f": 10, "g": 11, "h": 12, "i": 13, "j": 14,
    "R+": 16, "R-": 17,
}
BOARD_W = (max(COL_X.values()) + 1) * P
WIDTH = X0 + BOARD_W + 380
HEIGHT = Y0 + (ROWS + 3) * P + 10


def hole_xy(hole: str) -> tuple[float, float]:
    """'d16' -> px of column d row 16. Rails: 'L-12', 'R+30'."""
    if hole[0] in "LR" and hole[1] in "+-":
        col, row = hole[:2], int(hole[2:])
    else:
        col, row = hole[0], int(hole[1:])
    return X0 + COL_X[col] * P, Y0 + row * P

def via_xy(v) -> tuple[float, float]:
    """Jumper waypoint: a hole name, or (column units, row) for paths over the Seed or the gap."""
    if isinstance(v, str):
        return hole_xy(v)
    return X0 + v[0] * P, Y0 + v[1] * P



def hole_name(hole: str) -> str:
    """Human name for a hole: 'b18', or 'blue rail (left), row 22'."""
    if hole[0] in "LR" and hole[1] in "+-":
        color = "red" if hole[1] == "+" else "blue"
        side = "left" if hole[0] == "L" else "right"
        return f"{color} rail ({side}), row {int(hole[2:])}"
    return hole


SEED_PINS = {}  # hole -> pin number
for r in range(1, 21):
    SEED_PINS[f"d{r}"] = r
    SEED_PINS[f"h{r}"] = 41 - r

# ── Parts ───────────────────────────────────────────────────────────────────

STEPS = ["s1-3", "s1-4", "s1-5", "s1-6a", "s1-6b", "s1-8", "s2-1", "s2-2", "s2-7", "s2-8"]
STEP_TITLES = {
    "s1-3": "Stage 1, step 3: Seed on the breadboard + ground wires",
    "s1-4": "Stage 1, step 4: output parts",
    "s1-5": "Stage 1, step 5: music in, amp out",
    "s1-6a": "Stage 1, step 6a: the chip, its power, and VREF",
    "s1-6b": "Stage 1, step 6b: signal parts + battery",
    "s1-8": "Stage 1, step 8: guitar in, amp out",
    "s2-1": "Stage 2, step 1: fake knobs",
    "s2-2": "Stage 2, step 2: status light + footswitch wire",
    "s2-7": "Stage 2, step 7: choosing a preset (example: preset 2)",
    "s2-8": "Stage 2, step 8: battery-only test with the multimeter",
}

BLACK, RED = "#222222", "#d62728"
ORANGE, YELLOW, GREEN = "#ff7f0e", "#e6b800", "#2ca02c"
BLUE, PURPLE, PINK, BROWN = "#1f77b4", "#9467bd", "#e377c2", "#8c564b"


@dataclass
class Part:
    id: str
    kind: str  # jumper | res | cap | ecap | led | stub
    a: str  # first hole (ecap/led: the + leg)
    b: str | None  # second hole (None for stubs)
    label: str
    step: str
    color: str = BLACK
    until: str | None = None  # first step where the part is gone
    via: list = field(default_factory=list)  # jumper waypoints: hole names or (col_units, row)
    stub_dir: tuple[float, float] = (-1.5, 1.0)  # stub end offset, pitches
    dashed: bool = False

    def present_at(self, step: str) -> bool:
        i = STEPS.index(step)
        if STEPS.index(self.step) > i:
            return False
        return self.until is None or STEPS.index(self.until) > i


PARTS = [
    # Stage 1, step 3: grounds
    Part("W1", "jumper", "a20", "L-20", "Ground wire (Seed pin 20)", "s1-3"),
    Part("W2", "jumper", "j1", "R-1", "Ground wire (Seed pin 40)", "s1-3"),
    Part("B1", "jumper", "L+48", "R+48", "Red bridge: red rail ↔ red rail", "s1-3", RED),
    Part("B2", "jumper", "L-49", "R-49", "Black bridge: blue rail ↔ blue rail", "s1-3", BLACK),
    # Stage 1, step 4: output
    Part("C4", "ecap", "b18", "b22", "C4 10µF", "s1-4"),
    Part("R6", "res", "a22", "L-22", "R6 100k", "s1-4"),
    Part("R5", "res", "d22", "d25", "R5 100Ω", "s1-4"),
    # Stage 1, step 5: clip wires (phone in, amp out)
    Part("PHONE", "stub", "a16", None, "Phone tip clip", "s1-5", GREEN, until="s1-6a", stub_dir=(-4.6, -0.6)),
    Part("PHONEG", "stub", "L-14", None, "Phone sleeve clip", "s1-5", BLACK, until="s1-6a", stub_dir=(-2.6, -0.6)),
    Part("AMP", "stub", "b25", None, "Amp tip clip (OUT)", "s1-5", PURPLE, stub_dir=(-5.6, 0.6)),
    Part("AMPG", "stub", "L-27", None, "Amp sleeve clip", "s1-5", BLACK, stub_dir=(-2.6, 0.6)),
    # Stage 1, step 6a: chip, its power, and VREF
    Part("W3", "jumper", "j32", "R+32", "Chip power (pin 8 → +9V)", "s1-6a", RED),
    Part("C5", "cap", "i32", "R-33", "C5 100nF (pin 8 → ground)", "s1-6a"),
    Part("W4", "jumper", "a35", "L-35", "Chip ground (pin 4)", "s1-6a", BLACK),
    Part("W5", "jumper", "d32", "d33", "Chip pin 1 ↔ pin 2", "s1-6a", ORANGE),
    Part("W6", "jumper", "g33", "g34", "Chip pin 7 ↔ pin 6", "s1-6a", ORANGE),
    Part("R2", "res", "d39", "d42", "R2 10k", "s1-6a"),
    Part("W8", "jumper", "a42", "L+42", "R2 → +9V", "s1-6a", RED),
    Part("R3", "res", "a39", "L-39", "R3 10k", "s1-6a"),
    Part("C2", "ecap", "b39", "L-41", "C2 47µF", "s1-6a"),
    Part("W7", "jumper", "g35", "e39", "Chip pin 5 → VREF", "s1-6a", YELLOW),
    # Stage 1, step 6b: signal path + battery
    Part("R1", "res", "c34", "c39", "R1 1M", "s1-6b"),
    Part("C1", "cap", "b34", "b37", "C1 47nF", "s1-6b"),
    Part("C3", "ecap", "c32", "c29", "C3 10µF", "s1-6b"),
    Part("R4", "res", "d26", "d29", "R4 1k", "s1-6b"),
    Part("W9", "jumper", "c16", "c26", "Seed pin 16 → R4", "s1-6b", GREEN),
    Part("BATT+", "jumper", "R+46", "R+46", "Battery red wire", "s1-6b", RED, until="s2-8"),
    Part("BATT-", "jumper", "R-47", "R-47", "Battery black wire", "s1-6b", BLACK),
    # Stage 1, step 8: guitar clip wires
    Part("GTR", "stub", "a37", None, "Guitar tip clip", "s1-8", BLUE, stub_dir=(-4.6, 0.6)),
    Part("GTRG", "stub", "L-31", None, "Guitar sleeve clip", "s1-8", BLACK, stub_dir=(-2.6, 0.6)),
    # Stage 2, step 1: fake knobs
    Part("K1", "jumper", "j14", "R-14", "Pin 27 (gate) → ground", "s2-1", BLACK),
    Part("K2", "jumper", "i15", "i16", "Pins 26 ↔ 25", "s2-1", YELLOW),
    Part("K3", "jumper", "j16", "j17", "Pins 25 ↔ 24", "s2-1", YELLOW),
    Part("K4", "jumper", "i17", "i18", "Pins 24 ↔ 23", "s2-1", YELLOW),
    Part("K5", "jumper", "j18", "j19", "Pins 23 ↔ 22", "s2-1", YELLOW),
    Part("R8", "res", "j15", "R-15", "R8 10k", "s2-1"),
    Part("K6", "jumper", "i19", "i23", "Knobs → R7", "s2-1", YELLOW),
    Part("K7", "jumper", "j20", "j26", "Pin 21 (3.3V) → R7", "s2-1", PINK),
    Part("R7", "res", "g23", "g26", "R7 10k", "s2-1"),
    # Stage 2, step 2: LED + footswitch
    Part("L1", "jumper", "i6", "f28", "Pin 35 → R9 (long wire, goes over the Seed)", "s2-2", BROWN,
         via=[(8.5, 6), (8.5, 27)]),
    Part("R9", "res", "g28", "g31", "R9 1k", "s2-2"),
    Part("LED", "led", "i31", "R-31", "LED (long leg in i31)", "s2-2"),
    Part("FSW", "stub", "j11", None, "Footswitch wire (loose end)", "s2-2", BLUE, stub_dir=(4.6, -0.6)),
    # Stage 2, step 7: preset select example
    Part("PRE2", "jumper", "c3", "L-3", "Preset 2: pin 3 → ground", "s2-7", GREEN, dashed=True),
    # Stage 2, step 8: VIN for the battery test
    Part("VIN", "jumper", "j2", "R+2", "Seed pin 39 (VIN) → +9V", "s2-8", RED),
]

# The op amp chip sits in rows 32-35, notch up (toward the Seed), straddling the gap.
CHIP_ROWS = (32, 35)
CHIP_PINS = {  # hole -> op amp pin
    "e32": 1, "e33": 2, "e34": 3, "e35": 4,
    "f32": 8, "f33": 7, "f34": 6, "f35": 5,
}

# ── SVG helpers ─────────────────────────────────────────────────────────────


def svg_text(x, y, s, size=12, anchor="start", weight="normal", fill="#222", extra=""):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" '
            f'font-weight="{weight}" fill="{fill}" {extra}>{escape(s)}</text>')


def line(x1, y1, x2, y2, color, width, extra=""):
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{color}" stroke-width="{width}" stroke-linecap="round" {extra}/>')


def board_svg() -> list[str]:
    out = []
    # Board body
    out.append(f'<rect x="{X0 - P}" y="{Y0 - P * 0.6}" width="{BOARD_W + P}" '
               f'height="{(ROWS + 1.2) * P}" rx="8" fill="#f4f1ea" stroke="#c9c2b2"/>')
    # Center gap
    gx = X0 + (COL_X["e"] + 1.5) * P
    out.append(f'<rect x="{gx - P * 0.5}" y="{Y0 - P * 0.6}" width="{P}" '
               f'height="{(ROWS + 1.2) * P}" fill="#e6e0d2"/>')
    # Rail stripes
    for col in ("L+", "L-", "R-", "R+"):
        x = X0 + COL_X[col] * P
        color = RED if col[1] == "+" else BLUE
        # Like a real board: the outer strip's line runs along the board edge, the
        # inner strip's line along the side facing the holes.
        side = [COL_X[c] for c in COL_X if len(c) == 2 and c[0] == col[0]]
        outer = COL_X[col] == (min(side) if col[0] == "L" else max(side))
        stripe_left = outer if col[0] == "L" else not outer
        sx = x - P * 0.45 if stripe_left else x + P * 0.45
        out.append(line(sx, Y0 + P * 0.5, sx, Y0 + ROWS * P + P * 0.3, color, 2))
        out.append(svg_text(x, Y0 - P * 0.9, col.replace("-", "−"), 10, "middle", "bold", color))
    # Column letters
    for col in "abcdefghij":
        x = X0 + COL_X[col] * P
        out.append(svg_text(x, Y0 + P * 0.1 - P, col, 10, "middle", "bold", "#666", 'class="toplabel"'))
        out.append(svg_text(x, Y0 + (ROWS + 1.2) * P, col, 10, "middle", "bold", "#666"))
    # Row numbers (between rails and a/j)
    for r in range(1, ROWS + 1):
        y = Y0 + r * P + 3.5
        out.append(svg_text(X0 + 2 * P, y, str(r), 8, "middle", fill="#999"))
        out.append(svg_text(X0 + 15 * P, y, str(r), 8, "middle", fill="#999"))
    # Holes
    for r in range(1, ROWS + 1):
        for col, cx in COL_X.items():
            x, y = X0 + cx * P, Y0 + r * P
            out.append(f'<rect x="{x - 2.5}" y="{y - 2.5}" width="5" height="5" fill="#8a8473"/>')
    return out


def seed_svg() -> list[str]:
    out = []
    x1 = X0 + (COL_X["d"] - 0.7) * P
    x2 = X0 + (COL_X["h"] + 0.7) * P
    y1 = Y0 + 0.3 * P
    y2 = Y0 + 20.7 * P
    # USB-C plug sticking up off the board
    ux = (x1 + x2) / 2
    out.append(f'<rect x="{ux - 18}" y="{Y0 - 2.4 * P}" width="36" height="{2.9 * P}" rx="5" '
               f'fill="#bbbbbb" stroke="#777"/>')
    out.append(svg_text(ux, Y0 - 2.6 * P, "USB-C", 10, "middle", "bold", "#555"))
    out.append(f'<rect x="{x1}" y="{y1}" width="{x2 - x1}" height="{y2 - y1}" rx="4" '
               f'fill="#1b1b1b" stroke="#000"/>')
    out.append(svg_text(ux, Y0 + 9 * P, "Daisy", 14, "middle", "bold", "#fff"))
    out.append(svg_text(ux, Y0 + 10.2 * P, "Seed3", 14, "middle", "bold", "#fff"))
    out.append(svg_text(ux, Y0 + 11.6 * P, "pin number", 9, "middle", fill="#aaa"))
    out.append(svg_text(ux, Y0 + 12.4 * P, "next to each pin", 9, "middle", fill="#aaa"))
    for hole, pin in SEED_PINS.items():
        x, y = hole_xy(hole)
        out.append(f'<circle cx="{x}" cy="{y}" r="4.5" fill="#e0a526" stroke="#7a5a10"/>')
        tx = x + 9 if hole[0] == "d" else x - 9
        out.append(svg_text(tx, y + 3.5, str(pin), 9, "start" if hole[0] == "d" else "end",
                            "bold", "#ffd76a"))
    return out


def chip_svg() -> list[str]:
    out = []
    r1, r2 = CHIP_ROWS
    x1 = X0 + (COL_X["e"] - 0.45) * P
    x2 = X0 + (COL_X["f"] + 0.45) * P
    y1 = Y0 + (r1 - 0.55) * P
    y2 = Y0 + (r2 + 0.55) * P
    out.append(f'<rect x="{x1}" y="{y1}" width="{x2 - x1}" height="{y2 - y1}" rx="3" '
               f'fill="#2a2a2a" stroke="#000"/>')
    cx = (x1 + x2) / 2
    out.append(f'<path d="M {cx - 6} {y1} A 6 6 0 0 0 {cx + 6} {y1}" fill="#888"/>')
    out.append(svg_text(cx, y1 - 4, "notch", 9, "middle", fill="#555"))
    out.append(svg_text(cx, (y1 + y2) / 2 + 4, "OP AMP", 9, "middle", "bold", "#fff"))
    for hole, pin in CHIP_PINS.items():
        x, y = hole_xy(hole)
        out.append(f'<rect x="{x - 4}" y="{y - 4}" width="8" height="8" fill="#c0c0c0" stroke="#555"/>')
        tx = x + 7 if hole[0] == "e" else x - 7
        out.append(svg_text(tx, y + 3.5, str(pin), 9, "start" if hole[0] == "e" else "end",
                            "bold", "#ffd76a"))
    return out


def endpoint(x, y, color):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.6" fill="{color}" stroke="#fff" stroke-width="1.2"/>'


def part_svg(p: Part) -> tuple[list[str], tuple[float, float]]:
    """Draw a part; return the SVG and the point a callout should point at."""
    out = []
    ax, ay = hole_xy(p.a)
    if p.kind == "stub":
        bx, by = ax + p.stub_dir[0] * P, ay + p.stub_dir[1] * P
        out.append(line(ax, ay, bx, by, "#fff", 7))
        out.append(line(ax, ay, bx, by, p.color, 4))
        # alligator clip: a little jaw
        ang = math.atan2(by - ay, bx - ax)
        jx, jy = bx + math.cos(ang) * 8, by + math.sin(ang) * 8
        out.append(f'<polygon points="{bx:.1f},{by:.1f} {jx + math.sin(ang) * 5:.1f},{jy - math.cos(ang) * 5:.1f} '
                   f'{jx - math.sin(ang) * 5:.1f},{jy + math.cos(ang) * 5:.1f}" fill="#c0392b" stroke="#7b241c"/>')
        out.append(endpoint(ax, ay, p.color))
        return out, (bx, by)

    bx, by = hole_xy(p.b)
    if p.kind == "jumper":
        if p.a == p.b:  # battery lead: comes in from off the board on the right
            ox = X0 + BOARD_W + 1.2 * P
            out.append(line(ox, ay + (P * 0.0), ax, ay, "#fff", 7))
            out.append(line(ox, ay, ax, ay, p.color, 4))
            out.append(endpoint(ax, ay, p.color))
            return out, (ox, ay)
        dash = 'stroke-dasharray="6 5"' if p.dashed else ""
        pts = [(ax, ay)] + [via_xy(v) for v in p.via] + [(bx, by)]
        d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pts)
        out.append(f'<path d="{d}" fill="none" stroke="#fff" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"/>')
        out.append(f'<path d="{d}" fill="none" stroke="{p.color}" stroke-width="4" stroke-linejoin="round" '
                   f'stroke-linecap="round" {dash}/>')
        out.append(endpoint(ax, ay, p.color))
        out.append(endpoint(bx, by, p.color))
        mid = pts[len(pts) // 2] if len(pts) > 2 else ((ax + bx) / 2, (ay + by) / 2)
        return out, mid

    # Two-legged components: legs as grey wire, body in the middle.
    mx, my = (ax + bx) / 2, (ay + by) / 2
    ang = math.degrees(math.atan2(by - ay, bx - ax))
    length = math.hypot(bx - ax, by - ay)
    out.append(line(ax, ay, bx, by, "#fff", 5))
    out.append(line(ax, ay, bx, by, "#888", 2))
    body = []
    if p.kind == "res":
        bl = min(28, length * 0.6)
        body.append(f'<rect x="{-bl / 2}" y="-5" width="{bl}" height="10" rx="4" fill="#d9c49a" stroke="#7a6a45"/>')
        for k, c in enumerate(("#6b3e1f", "#222", "#e67e22")):
            body.append(f'<rect x="{-bl / 2 + 5 + k * 5}" y="-5" width="2.5" height="10" fill="{c}"/>')
    elif p.kind == "cap":
        body.append('<ellipse cx="0" cy="0" rx="8" ry="6" fill="#e8a33d" stroke="#8a5a14"/>')
    elif p.kind == "ecap":
        bl = min(26, length * 0.6)
        body.append(f'<rect x="{-bl / 2}" y="-7" width="{bl}" height="14" rx="3" fill="#2f5fa8" stroke="#163563"/>')
        # stripe on the − side (toward b)
        body.append(f'<rect x="{bl / 2 - 6}" y="-7" width="4" height="14" fill="#dfe8f5"/>')
        body.append(svg_text(-bl / 2 + 4, 4, "+", 11, "middle", "bold", "#fff"))
    elif p.kind == "led":
        body.append('<circle cx="0" cy="0" r="7" fill="#ff3b30" stroke="#8b0000"/>')
    out.append(f'<g transform="translate({mx:.1f},{my:.1f}) rotate({ang:.1f})">' + "".join(body) + "</g>")
    if p.kind in ("ecap", "led"):
        out.append(svg_text(ax - 6, ay - 5, "+", 12, "middle", "bold", RED))
    out.append(endpoint(ax, ay, "#555"))
    out.append(endpoint(bx, by, "#555"))
    return out, (mx, my)


def short_hole(hole: str) -> str:
    """Callout form of a hole: 'b18', or 'blue rail row 22'."""
    if hole[0] in "LR" and hole[1] in "+-":
        return f"{'red' if hole[1] == '+' else 'blue'} rail row {int(hole[2:])}"
    return hole


def callout_lines(p: Part) -> tuple[str, str]:
    """(bold title, plain 'which holes' line) for a callout."""
    if p.id == "METER":
        return "Multimeter (10A socket, A DC)", "battery red → 10A · COM → red rail row 46"
    if p.kind == "stub":
        return p.label, f"wire in {short_hole(p.a)}, other end loose"
    if p.a == p.b:
        return p.label, f"→ {short_hole(p.a)}"
    if p.kind in ("ecap", "led"):
        return p.label, f"+ long leg {short_hole(p.a)} · − leg {short_hole(p.b)}"
    return p.label, f"{short_hole(p.a)} ↔ {short_hole(p.b)}"


def layout_callouts(items):
    """Spread callouts vertically so they don't overlap; return (y, part, point)."""
    items = sorted(items, key=lambda t: t[1][1])
    placed = []
    last = -1e9
    for part, (px, py) in items:
        y = max(py, last + 32)
        placed.append((y, part, (px, py)))
        last = y
    return placed


def render(step: str) -> str:
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" '
           f'width="{WIDTH}" height="{HEIGHT}" font-family="Helvetica, Arial, sans-serif">',
           f'<rect width="{WIDTH}" height="{HEIGHT}" fill="#ffffff"/>']
    out.append(svg_text(20, 28, STEP_TITLES[step], 18, weight="bold"))
    out.append(svg_text(20, 48, "Bright parts = add them in this step.  Faded parts = already there.", 12,
                        fill="#555"))
    out += board_svg()
    out += seed_svg()
    # Top column letters go above the USB plug so it can't hide them.
    out += [s for s in board_svg() if 'class="toplabel"' in s]
    if STEPS.index(step) >= STEPS.index("s1-6a"):
        out += chip_svg()

    old, new = [], []
    for p in PARTS:
        if not p.present_at(step):
            continue
        (new if p.step == step else old).append(p)

    for p in old:
        svg, _ = part_svg(p)
        out.append('<g opacity="0.28">' + "".join(svg) + "</g>")
    anchors = []
    for p in new:
        svg, pt = part_svg(p)
        out += svg
        anchors.append((p, pt))

    # Battery box (off the board, bottom right) once it exists.
    if STEPS.index(step) >= STEPS.index("s1-6b"):
        bx = X0 + BOARD_W + 1.2 * P
        by = Y0 + 45 * P
        op = "1" if step == "s1-6b" else "0.35"
        out.append(f'<g opacity="{op}"><rect x="{bx}" y="{by - 8}" width="46" height="34" rx="3" '
                   f'fill="#444" stroke="#000"/>' + svg_text(bx + 23, by + 14, "9V", 13, "middle", "bold", "#fff")
                   + "</g>")
    if step == "s2-8":
        mx, my = X0 + BOARD_W + 4.4 * P, Y0 + 40 * P
        out.append(f'<rect x="{mx}" y="{my}" width="64" height="70" rx="6" fill="#f2c200" stroke="#7a6200"/>')
        out.append(f'<rect x="{mx + 8}" y="{my + 8}" width="48" height="20" fill="#cfe3c6" stroke="#555"/>')
        out.append(svg_text(mx + 32, my + 23, "0.130", 12, "middle", "bold"))
        out.append(svg_text(mx + 32, my + 44, "A DC", 10, "middle", "bold"))
        out.append(svg_text(mx + 32, my + 60, "10A  COM", 9, "middle"))
        # battery red → meter 10A socket; meter COM → red rail where the battery red wire was
        bx = X0 + BOARD_W + 1.2 * P
        rx, ry = hole_xy("R+46")
        out.append(line(bx + 40, Y0 + 45 * P - 8, mx + 18, my + 70, RED, 3))
        out.append(line(mx + 48, my + 70, rx, ry, BLACK, 3))
        out.append(endpoint(rx, ry, BLACK))
        anchors.append((Part("METER", "jumper", "R+46", "R+46", "", "s2-8"), (mx, my + 35)))

    # Callouts: left half parts on the left margin, right half on the right.
    gap_x = X0 + (COL_X["e"] + 1.5) * P
    left = [(p, pt) for p, pt in anchors if pt[0] < gap_x]
    right = [(p, pt) for p, pt in anchors if pt[0] >= gap_x]
    for items, side in ((left, "L"), (right, "R")):
        if side == "L":
            tx, anchor = X0 - 2.6 * P, "end"
        else:
            tx, anchor = X0 + BOARD_W + 4.2 * P + (70 if step == "s2-8" else 0), "start"
        for y, p, (px, py) in layout_callouts(items):
            title, detail = callout_lines(p)
            ex = tx + (6 if side == "L" else -6)
            out.append(line(ex, y - 4, px, py, "#777", 1, 'stroke-dasharray="3 3"'))
            out.append(svg_text(tx, y, title, 12, anchor, "bold", "#111"))
            out.append(svg_text(tx, y + 14, detail, 11, anchor, fill="#444"))
    out.append("</svg>")
    return "\n".join(out)


# ── Tables for PLAN.md ──────────────────────────────────────────────────────


def table(step: str) -> str:
    rows = ["| Part | One end goes in | Other end goes in |", "|---|---|---|"]
    for p in PARTS:
        if p.step != step:
            continue
        if p.kind == "stub":
            rows.append(f"| {p.label} | {hole_name(p.a)} | loose end |")
        elif p.a == p.b:
            rows.append(f"| {p.label} | the battery clip | {hole_name(p.a)} |")
        else:
            leg1 = hole_name(p.a) + (" **(+ / long leg)**" if p.kind in ("ecap", "led") else "")
            leg2 = hole_name(p.b) + {"ecap": " (− / stripe / short leg)", "led": " (− / short leg)"}.get(p.kind, "")
            rows.append(f"| {p.label} | {leg1} | {leg2} |")
    return "\n".join(rows)


def main() -> None:
    for step in STEPS:
        (OUT_DIR / f"{step}.svg").write_text(render(step))
        print(f"### {step}\n\n{table(step)}\n")


if __name__ == "__main__":
    main()

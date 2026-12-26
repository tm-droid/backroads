"""Shared pieces every building is put together from. All are drawn in the frame of the wall they sit on (see buildings_kit):
x along the wall, y into it, z up. Pieces that need a hole in the wall return its outline, to be given to Builder.sheet."""
import math

from buildings_kit import rect
from mathutils import Vector


# ---------------------------------------------------------------- windows
def lining(b, mat, x0, x1, z0, z1, y0, y1):
    """The four inner faces of a rectangular opening."""
    b.face(mat, [(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], out=(1, 0, 0))
    b.face(mat, [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], out=(-1, 0, 0))
    b.face(mat, [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], out=(0, 0, 1))
    b.face(mat, [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], out=(0, 0, -1))


def room(b, x0, x1, z0, z1, y=0.10, deep=0.34, lit=False):
    """What closes a small window behind its curtain: one sheet. The jambs must reach back to it, or there is a gap to look through
    from the side."""
    e, o = y + min(deep, 0.04), 0.03
    b.face("WindowLit" if lit else "Dark", [(x0 - o, e, z0 - o), (x1 + o, e, z0 - o), (x1 + o, e, z1 + o), (x0 - o, e, z1 + o)], out=(0, -1, 0))


def dressing(b, x0, x1, z0, z1, style, y=0.15, lit=False):
    """What hangs in the window: curtains, swept (tied back), shadeNN (percent pulled down), half (cafe curtain),
    blind, stained, none."""
    w, h = x1 - x0, z1 - z0
    cloth = "CurtainLit" if lit else "Curtain"
    c = lambda pts: b.face(cloth, [(px, y, pz) for px, pz in pts], out=(0, -1, 0))
    if style == "curtains":
        c([(x0, z0), (x0 + w * 0.26, z0), (x0 + w * 0.30, z1), (x0, z1)])
        c([(x1 - w * 0.22, z0), (x1, z0), (x1, z1), (x1 - w * 0.29, z1)])
        c([(x0, z1 - h * 0.13), (x1, z1 - h * 0.13), (x1, z1), (x0, z1)])
    elif style == "swept":
        t = z0 + h * 0.34
        c([(x0, z0), (x0 + w * 0.17, z0), (x0 + w * 0.11, t), (x0, t)])
        c([(x0, t), (x0 + w * 0.11, t), (x0 + w * 0.40, z1 - h * 0.25), (x0 + w * 0.49, z1), (x0, z1)])
        c([(x1 - w * 0.17, z0), (x1, z0), (x1, t), (x1 - w * 0.11, t)])
        c([(x1 - w * 0.11, t), (x1, t), (x1, z1), (x1 - w * 0.49, z1), (x1 - w * 0.40, z1 - h * 0.25)])
    elif style == "half":
        c([(x0, z0), (x1, z0), (x1, z0 + h * 0.50), (x0, z0 + h * 0.50)])
        c([(x0, z1 - h * 0.12), (x1, z1 - h * 0.12), (x1, z1), (x0, z1)])
    elif style in ("blind", "stained"):
        lo = z0 + (h * 0.3 if style == "blind" else 0)
        b.face(("CurtainLit:" if lit else "Bits:") + style, [(x0, y - 0.02, lo), (x1, y - 0.02, lo), (x1, y - 0.02, z1), (x0, y - 0.02, z1)], out=(0, -1, 0))
    elif style.startswith("shade"):
        drop = float(style[5:] or 45) / 100
        b.face(cloth, [(x0, y - 0.02, z1 - h * drop), (x1, y - 0.02, z1 - h * drop), (x1, y - 0.02, z1), (x0, y - 0.02, z1)], out=(0, -1, 0))


def sash(b, x0, x1, z0, z1, y, bars, frame="Trim", stile=0.045, top=0.045, foot=0.045, glass="WindowGlass", fine=True):
    """One glazed frame: front, inner edges, bars and glass."""
    a, c, d, e = x0 + stile, x1 - stile, z0 + foot, z1 - top
    b.sheet(frame, rect(x0, x1, z0, z1), [rect(a, c, d, e)], y)
    g = y + 0.02
    if fine:
        b.face(frame, [(a, y, d), (a, g, d), (a, g, e), (a, y, e)], out=(1, 0, 0))
        b.face(frame, [(c, y, d), (c, g, d), (c, g, e), (c, y, e)], out=(-1, 0, 0))
        b.face(frame, [(a, y, d), (c, y, d), (c, g, d), (a, g, d)], out=(0, 0, 1))
        b.face(frame, [(a, y, e), (c, y, e), (c, g, e), (a, g, e)], out=(0, 0, -1))
    else:
        g = y + 0.008
    cols, rows = bars
    t = 0.011
    for i in range(1, cols):
        x = a + (c - a) * i / cols
        b.face(frame, [(x - t, y + 0.006, d), (x + t, y + 0.006, d), (x + t, y + 0.006, e), (x - t, y + 0.006, e)], out=(0, -1, 0))
    for i in range(1, rows):
        z = d + (e - d) * i / rows
        b.face(frame, [(a, y + 0.007, z - t), (c, y + 0.007, z - t), (c, y + 0.007, z + t), (a, y + 0.007, z + t)], out=(0, -1, 0))
    b.face(glass, [(a, g, d), (c, g, d), (c, g, e), (a, g, e)], out=(0, -1, 0))


def bar(b, mat, x0, x1, z0, z1, y):
    b.face(mat, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], out=(0, -1, 0))


def plain_sash(b, x0, x1, z0, z1, y, bars, frame, foot=0.07, rail=0.045, s=0.045):
    """Both sashes of a window in one plane, for all but the closest: stiles, three rails, bars and one pane."""
    mid = (z0 + z1) / 2
    for a in (x0, x1 - s):
        bar(b, frame, a, a + s, z0, z1, y)
    for a, c in ((z0, z0 + foot), (mid - rail / 2, mid + rail / 2), (z1 - rail, z1)):
        bar(b, frame, x0 + s, x1 - s, a, c, y)
    t, (up, low) = 0.012, bars
    runs = [(up, mid, z1), (low, z0, mid)] if up[0] != low[0] else [((up[0], 1), z0, z1)]
    for (cols, _), a, c in runs:
        for i in range(1, cols):
            x = x0 + s + (x1 - x0 - 2 * s) * i / cols
            bar(b, frame, x - t, x + t, a, c, y + 0.006)
    for (_, rows), a, c in ((up, mid, z1 - rail), (low, z0 + foot, mid)):
        for i in range(1, rows):
            z = a + (c - a) * i / rows
            bar(b, frame, x0 + s, x1 - s, z - t, z + t, y + 0.007)
    bar(b, "WindowGlass", x0, x1, z0, z1, y + 0.014)


def window(b, x, z, w, h, bars=((2, 1), (2, 1)), style="curtains", lit=False, casing=0.11, shutters=False, ac=False, frame="Trim", head="cap", up=0.0, fine=False):
    """Double-hung sash window in a wooden wall. x is its middle, z the top of the sill. up opens the lower sash.
    fine draws both sashes in full with the apron below, for windows a player can stand next to."""
    x0, x1, z1 = x - w / 2, x + w / 2, z + h
    mid = z + h * 0.5
    o0, o1, t = x0 - casing, x1 + casing, z1 + casing + 0.02
    whole = fine or ac or up  # two separate sashes
    deep = 0.17  # jambs reach back to the sheet behind the curtain
    b.sheet("Trim", [(o0, z), (x0, z), (x0, z1), (x1, z1), (x1, z), (o1, z), (o1, t), (o0, t)], (), -0.026)
    for s, a, c in ((1, o0, x0), (-1, o1, x1)):
        if z < 2.6:
            b.face("Trim", [(a, -0.026, z), (a, 0, z), (a, 0, t), (a, -0.026, t)], out=(-s, 0, 0))
        b.face("Trim", [(c, -0.026, z), (c, deep, z), (c, deep, z1), (c, -0.026, z1)], out=(s, 0, 0))
    b.face("Trim", [(x0, -0.026, z1), (x1, -0.026, z1), (x1, deep, z1), (x0, deep, z1)], out=(0, 0, -1))
    if head == "cap":
        b.box("Trim", o0 - 0.035, o1 + 0.035, -0.075, 0, t, t + 0.04, "+y+z")
    b.box("Trim", o0 - 0.03, o1 + 0.03, -0.070, deep, z - 0.05, z, "+y+z" if z > 2.2 else "+y-z")
    if fine:
        b.box("Trim", o0, o1, -0.022, 0, z - 0.13, z - 0.05, "+y+z")
    if whole:
        sash(b, x0, x1, mid - 0.02, z1, 0.035, bars[0], frame, foot=0.035, fine=fine)
        low = z + (0.22 if ac else up)
        sash(b, x0, x1, low, mid + 0.015 + (0.22 if ac else up), 0.066, bars[1], frame, foot=0.065, top=0.035, fine=fine)
    else:
        plain_sash(b, x0, x1, z, z1, 0.045, bars, frame)
    room(b, x0, x1, z, z1, 0.13, lit=lit)
    if ac:
        air_conditioner(b, x, z, min(w - 0.02, 0.62))
    dressing(b, x0, x1, z, z1, style, lit=lit)
    if shutters:
        s = w / 2 + 0.01
        for a in (o0 - 0.015 - s, o1 + 0.015):
            shutter(b, a, a + s, z - 0.03, z1 + 0.03)
    return rect(o0 + 0.03, o1 - 0.03, z - 0.045, t - 0.02)


def shutter(b, x0, x1, z0, z1, y=-0.045):
    f, m = 0.05, z0 + (z1 - z0) * 0.45
    frame = {"Bits:louvre_black": "Ironwork", "Bits:louvre_red": "ShutterRed", "Bits:louvre_white": "Trim"}.get(b.same.get("Shutter"), "ShutterGreen")
    b.sheet(frame, rect(x0, x1, z0, z1), [rect(x0 + f, x1 - f, z0 + 0.09, z1 - 0.07)], y)
    b.face("Shutter", [(x0 + f, y + 0.012, z0 + 0.09), (x1 - f, y + 0.012, z0 + 0.09), (x1 - f, y + 0.012, z1 - 0.07), (x0 + f, y + 0.012, z1 - 0.07)], out=(0, -1, 0))
    bar(b, frame, x0 + f, x1 - f, m - 0.03, m + 0.03, y + 0.002)
    for x, s in ((x0, -1), (x1, 1)):
        b.face(frame, [(x, y, z0), (x, 0, z0), (x, 0, z1), (x, y, z1)], out=(s, 0, 0))


def air_conditioner(b, x, z, w=0.6):
    b.box("Zinc", x - w / 2, x + w / 2, -0.34, 0.06, z + 0.005, z + 0.40, "+y")
    b.face("Grille", [(x - w / 2 + 0.04, -0.344, z + 0.05), (x + w / 2 - 0.04, -0.344, z + 0.05), (x + w / 2 - 0.04, -0.344, z + 0.36), (x - w / 2 + 0.04, -0.344, z + 0.36)], out=(0, -1, 0))
    for s in (-1, 1):
        b.tube("Zinc", [(x + s * w * 0.4, -0.30, z), (x + s * w * 0.4, -0.02, z - 0.28)], 0.012, 3, False)


def masonry_window(b, x, z, w, h, bars=((1, 1), (1, 1)), style="shade45", lit=False, arch=0.0, hood=None, sill="Stonework", paint="Trim", ac=False, deep=0.11, brick="Brick", fine=False):
    """Sash window set back in a brick wall. arch = rise of a segmental head. hood: None, "stone" (flat lintel),
    "cap" (moulded lintel on ends), "arch" (cast hood mould), "brick" (raised brick arch). Returns the hole."""
    x0, x1, z1 = x - w / 2, x + w / 2, z + h
    n = 4
    top = [(x0 + w * i / n, z1 + arch * (1 - (2 * i / n - 1) ** 2)) for i in range(n + 1)] if arch else [(x0, z1), (x1, z1)]
    hole = [(x0, z), (x1, z)] + top[::-1]
    # reveals
    b.face(brick, [(x0, 0, z), (x0, deep, z), (x0, deep, z1), (x0, 0, z1)], out=(1, 0, 0))
    b.face(brick, [(x1, 0, z), (x1, deep, z), (x1, deep, z1), (x1, 0, z1)], out=(-1, 0, 0))
    for p, q in zip(top, top[1:]):
        b.face(brick, [(p[0], 0, p[1]), (q[0], 0, q[1]), (q[0], deep, q[1]), (p[0], deep, p[1])], out=(0, 0, -1))
    # box frame, filling the arch
    f = 0.055
    b.sheet(paint, [(x0, z), (x1, z)] + top[::-1], [rect(x0 + f, x1 - f, z + 0.05, z1 - f)], deep - 0.03)
    lining(b, paint, x0 + f, x1 - f, z + 0.05, z1 - f, deep - 0.03, deep + 0.115)
    a, c, lo, hi = x0 + f, x1 - f, z + 0.05, z1 - f
    mid = (lo + hi) / 2
    raise_ = 0.36 if ac else 0
    if ac or fine:
        sash(b, a, c, mid - 0.02, hi, deep, bars[0], paint, foot=0.035, fine=fine)
        sash(b, a, c, lo + raise_, mid + 0.015 + raise_, deep + 0.03, bars[1], paint, foot=0.07, top=0.035, fine=fine)
    else:
        plain_sash(b, a, c, lo, hi, deep, bars, paint)
    room(b, a, c, lo, hi, deep + 0.075, lit=lit)
    dressing(b, a, c, lo, hi, style, deep + 0.10, lit)
    if ac:
        with b.at(0, deep, 0):
            air_conditioner(b, x, lo - 0.01, min(w - 0.12, 0.66))
    b.box(sill, x0 - 0.10, x1 + 0.10, -0.075, deep, z - 0.13, z, "+y")
    if hood == "stone":
        b.box(sill, x0 - 0.13, x1 + 0.13, -0.022, 0.0, z1, z1 + 0.24, "+y")
        b.face(sill, [(x0, -0.022, z1), (x1, -0.022, z1), (x1, 0.03, z1), (x0, 0.03, z1)], out=(0, 0, -1))
    elif hood == "cap":
        b.box(sill, x0 - 0.10, x1 + 0.10, -0.05, 0.0, z1, z1 + 0.20, "+y+z")
        b.box(sill, x0 - 0.17, x1 + 0.17, -0.13, 0.0, z1 + 0.20, z1 + 0.27, "+y")
        for s in (x0 - 0.10, x1 - 0.04):
            b.box(sill, s, s + 0.14, -0.09, 0.0, z1 - 0.16, z1 + 0.20, "+y+z")
    elif hood in ("arch", "brick"):
        proud, wide, m = (0.10, 0.15, sill) if hood == "arch" else (0.012, 0.20, brick)
        o = [(p[0] + (p[0] - x) * wide / w * 2, p[1] + wide) for p in top]
        if hood == "brick":  # the ring keeps its depth, square to the curve
            o = []
            for q in top:
                k = 8 * arch * (q[0] - x) / w**2  # minus the slope of the curve here
                o.append((q[0] + wide * k / math.hypot(1, k), q[1] + wide / math.hypot(1, k)))
        for p, q, r, s in zip(top, top[1:], o[1:], o):
            b.face(m, [(p[0], -proud, p[1]), (q[0], -proud, q[1]), (r[0], -proud, r[1]), (s[0], -proud, s[1])], out=(0, -1, 0))
            b.face(m, [(s[0], -proud, s[1]), (r[0], -proud, r[1]), (r[0], 0, r[1]), (s[0], 0, s[1])], out=(0, 0, 1))
            b.face(m, [(p[0], -proud, p[1]), (q[0], -proud, q[1]), (q[0], 0, q[1]), (p[0], 0, p[1])], out=(0, 0, -1))
        for s, (i, j) in ((-1, (o[0], top[0])), (1, (o[-1], top[-1]))):
            zb = j[1] - (0.26 if hood == "arch" else 0)
            if hood == "brick":  # skewback: the slanting foot of the arch
                b.face(m, [(i[0], -proud, i[1]), (j[0], -proud, j[1]), (j[0], 0, j[1]), (i[0], 0, i[1])], out=(s, 0, -1))
            if hood == "arch":  # the ears that come down beside the opening
                b.face(m, [(i[0], -proud, j[1]), (i[0], -proud, i[1]), (i[0], 0, i[1]), (i[0], 0, j[1])], out=(s, 0, 0))
                b.face(m, [(i[0], -proud, j[1]), (j[0], -proud, j[1]), (i[0], -proud, i[1])], out=(0, -1, 0))
                lo_, hi_ = sorted((i[0], j[0]))
                b.box(m, lo_, hi_, -proud, 0, zb, j[1], "+y+z")
                b.box(m, lo_ - 0.015, hi_ + 0.015, -proud - 0.02, 0, zb - 0.05, zb, "+y")
        if hood == "arch":
            k = z1 + arch
            b.face(m, [(x - 0.07, -proud - 0.04, k - 0.03), (x + 0.07, -proud - 0.04, k - 0.03), (x + 0.11, -proud - 0.04, k + wide + 0.07), (x - 0.11, -proud - 0.04, k + wide + 0.07)], out=(0, -1, 0))
            for s in (-1, 1):
                b.face(m, [(x + s * 0.07, -proud - 0.04, k - 0.03), (x + s * 0.11, -proud - 0.04, k + wide + 0.07), (x + s * 0.11, -proud, k + wide + 0.07), (x + s * 0.07, -proud, k - 0.03)], out=(s, 0, 0))
            b.box(m, x - 0.11, x + 0.11, -proud - 0.04, 0, k + wide + 0.069, k + wide + 0.07, "-y+y-x+x-z")
    return hole


# ---------------------------------------------------------------- doors
def door(b, x, z, w, h, kind="four", paint="Door", casing=0.12, lit=False, deep=0.07, head=True, frame="Trim"):
    """Panelled door in its casing. kind: four, six, half (glass above), glass (full light), plank. Returns the hole."""
    x0, x1, z1 = x - w / 2, x + w / 2, z + h
    if casing:
        b.box(frame, x0 - casing, x0, -0.028, deep + 0.02, z, z1, "+y-z+z")
        b.box(frame, x1, x1 + casing, -0.028, deep + 0.02, z, z1, "+y-z+z")
        b.box(frame, x0 - casing, x1 + casing, -0.032, deep + 0.02, z1, z1 + casing + 0.03, "+y+z" if head else "+y")
        if head:
            b.box(frame, x0 - casing - 0.04, x1 + casing + 0.04, -0.085, 0, z1 + casing + 0.03, z1 + casing + 0.07, "+y")
    s, m = 0.11, x
    lock = z + h * 0.42
    holes, glass = [], None
    if kind == "four":
        holes = [(x0 + s, m - 0.05, z + 0.22, lock), (m + 0.05, x1 - s, z + 0.22, lock), (x0 + s, m - 0.05, lock + 0.17, z1 - s), (m + 0.05, x1 - s, lock + 0.17, z1 - s)]
    elif kind == "six":
        t = z1 - s - 0.24
        holes = [(p, q, r, u) for p, q in ((x0 + s, m - 0.05), (m + 0.05, x1 - s)) for r, u in ((z + 0.22, lock), (lock + 0.17, t - 0.1), (t, z1 - s))]
    elif kind == "half":
        holes = [(x0 + s, m - 0.05, z + 0.22, lock), (m + 0.05, x1 - s, z + 0.22, lock)]
        glass = (x0 + s, x1 - s, lock + 0.17, z1 - s)
    elif kind == "glass":
        holes = []
        glass = (x0 + 0.09, x1 - 0.09, z + 0.24, z1 - 0.10)
    allh = holes + ([glass] if glass else [])
    b.panels(paint, x0, x1, z, z1, deep, holes, 0.026, 0.035) if not glass else _glazed(b, paint, x0, x1, z, z1, deep, holes, glass, lit)
    if kind == "plank":
        for i in range(1, 6):
            xx = x0 + w * i / 6
            b.face("Void", [(xx - 0.006, deep - 0.002, z), (xx + 0.006, deep - 0.002, z), (xx + 0.006, deep - 0.002, z1), (xx - 0.006, deep - 0.002, z1)], out=(0, -1, 0))
    knob(b, x1 - 0.055, deep, lock + 0.06)
    if casing:
        b.box("Stonework" if frame != "Trim" else "Deck", x0, x1, -0.10, deep, z - 0.04, z + 0.015, "+y")
    return rect(x0 - casing, x1 + casing, z, z1 + (casing + 0.03 if casing else 0))


def _glazed(b, paint, x0, x1, z0, z1, y, holes, glass, lit):
    b.sheet(paint, rect(x0, x1, z0, z1), [rect(*h) for h in holes + [glass]], y)
    for a, c, d, e in holes:
        o, i = rect(a, c, d, e), rect(a + 0.02, c - 0.02, d + 0.02, e - 0.02)
        for k in range(4):
            j = (k + 1) % 4
            b.face(paint, [(o[k][0], y, o[k][1]), (o[j][0], y, o[j][1]), (i[j][0], y + 0.016, i[j][1]), (i[k][0], y + 0.016, i[k][1])], out=(0, -1, 0))
        b.face(paint, [(p[0], y + 0.016, p[1]) for p in i], out=(0, -1, 0))
    a, c, d, e = glass
    lining(b, paint, a, c, d, e, y, y + 0.02)
    b.face("WindowGlass", [(a, y + 0.02, d), (c, y + 0.02, d), (c, y + 0.02, e), (a, y + 0.02, e)], out=(0, -1, 0))
    if lit is not None:
        room(b, a, c, d, e, y - 0.015, lit=lit)


def knob(b, x, y, z, m="Ironwork"):
    with b.at(x, y, z, 0, 90):
        b.lathe(m, [(0.012, 0.0), (0.030, 0.045), (0.0, 0.070)], sides=5, caps=False)


def screen_door(b, x, z, w, h, y=-0.02, paint="Trim"):
    x0, x1, z1 = x - w / 2, x + w / 2, z + h
    m = z + h * 0.36
    b.sheet(paint, rect(x0, x1, z, z1), [rect(x0 + 0.08, x1 - 0.08, z + 0.16, m), rect(x0 + 0.08, x1 - 0.08, m + 0.09, z1 - 0.09)], y)
    b.box(paint, x0, x1, y, y + 0.025, z, z1, "-y+y")
    for p, q in ((z + 0.16, m), (m + 0.09, z1 - 0.09)):
        b.face("WindowGlass", [(x0 + 0.08, y + 0.012, p), (x1 - 0.08, y + 0.012, p), (x1 - 0.08, y + 0.012, q), (x0 + 0.08, y + 0.012, q)], out=(0, -1, 0))
    b.box("Ironwork", x1 - 0.06, x1 - 0.035, y - 0.03, y, m - 0.02, m + 0.12, "+y")


def rollup_door(b, x, z, w, h, sections=5, glazed=(2, 3), paint="Trim", lit=False, deep=0.22, cells=4):
    """Sectional overhead door with glass in some sections. Returns the hole; the wall around it is the caller's."""
    x0, x1 = x - w / 2, x + w / 2
    sh = h / sections
    for i in range(sections):
        a, c = z + i * sh, z + (i + 1) * sh - 0.012
        cw = w / cells
        holes = [(x0 + j * cw + 0.07, x0 + (j + 1) * cw - 0.07, a + 0.09, c - 0.08) for j in range(cells)]
        if i in glazed:
            b.sheet(paint, rect(x0, x1, a, c), [rect(*q) for q in holes], deep)
            for p, q, r, s in holes:
                lining(b, paint, p, q, r, s, deep, deep + 0.03)
                b.face("WindowGlass", [(p, deep + 0.03, r), (q, deep + 0.03, r), (q, deep + 0.03, s), (p, deep + 0.03, s)], out=(0, -1, 0))
        else:
            b.panels(paint, x0, x1, a, c, deep, holes, 0.014, 0.02)
        b.face("Void", [(x0, deep + 0.01, c), (x1, deep + 0.01, c), (x1, deep + 0.01, c + 0.012), (x0, deep + 0.01, c + 0.012)], out=(0, -1, 0))
    b.box("Ironwork", x - 0.10, x + 0.10, deep - 0.03, deep, z + 0.10, z + 0.13, "+y")
    b.box("Rubber", x0, x1, deep - 0.01, deep + 0.03, z - 0.01, z + 0.03, "+y-z")
    return rect(x0, x1, z, z + h)


# ---------------------------------------------------------------- walls and roofs
def corner_boards(b, x0, x1, z0, z1, wide=0.14, proud=0.024):
    """Upright boards at both ends of a wall; they wrap the corner because each wall draws its own."""
    for a, c, skip in ((x0 - proud, x0 + wide, "+y-z+x"), (x1 - wide, x1 + proud, "+y-z-x")):
        b.box("Trim", a, c, -proud, 0, z0, z1, "+y-z")


class Gable:
    """A gable roof with its ridge along local x, centred on the frame. Walls are L by D; `plate` is where the slope meets
    the wall face; pitch is rise over run. Gives heights to the caller and draws eaves, rakes, soffits and friezes."""

    def __init__(self, L, D, plate, pitch, eave=0.35, rake=0.30, thick=0.14, board=0.20):
        self.L, self.D, self.plate, self.pitch = L, D, plate, pitch
        self.eave, self.rake, self.thick, self.board = eave, rake, thick, board
        self.ridge = plate + D / 2 * pitch
        self.top = self.ridge + thick
        self.edge = plate - eave * pitch + thick  # top of the roof at the eaves
        self.soffit = self.edge - board

    def z(self, y):
        """Top of the roof at y."""
        return self.top - abs(y) * self.pitch

    def end_wall(self, z0):
        """Outline of a gable end wall, in that wall's own x and z."""
        h = self.D / 2
        return [(-h, z0), (h, z0), (h, self.plate), (0, self.ridge), (-h, self.plate)]

    def draw(self, b, roof="Roof", returns=0.0, frieze=0.24, ridge="Roof", cuts=(), ends=(1, -1), sides=(-1, 1), under="Trim", ridge_cap=True, steps=1):
        L2, Y = self.L / 2, self.D / 2 + self.eave
        X0, X1 = -L2 - (self.rake if -1 in ends else 0), L2 + (self.rake if 1 in ends else 0)
        lip = 0.028
        xs = [X0 + (X1 - X0) * i / steps for i in range(steps + 1)]
        xs[0] -= lip if -1 in ends else 0
        xs[-1] += lip if 1 in ends else 0
        yo = Y + lip
        zo = self.top - yo * self.pitch
        for s in sides:
            for p, q in zip(xs, xs[1:]):
                b.face(roof, [(p, s * yo, zo), (q, s * yo, zo), (q, 0, self.top), (p, 0, self.top)], out=(0, 0, 1))
            b.face(roof, [(xs[0], s * yo, zo - lip), (xs[-1], s * yo, zo - lip), (xs[-1], s * yo, zo), (xs[0], s * yo, zo)], out=(0, s, 0))
            b.face(roof, [(xs[0], s * yo, zo - lip), (xs[-1], s * yo, zo - lip), (xs[-1], s * Y, zo - lip), (xs[0], s * Y, zo - lip)], out=(0, 0, -1))
            # fascia, soffit, frieze and bed mould
            b.face("Trim", [(X0, s * Y, self.soffit), (X1, s * Y, self.soffit), (X1, s * Y, self.edge), (X0, s * Y, self.edge)], out=(0, s, 0))
            b.face(under, [(X0, s * Y, self.soffit), (X1, s * Y, self.soffit), (X1, s * self.D / 2, self.soffit), (X0, s * self.D / 2, self.soffit)], out=(0, 0, -1))
            if frieze:
                w0, w1 = s * self.D / 2, s * (self.D / 2 + 0.03)
                b.box("Trim", -L2, L2, w0, w1, self.soffit - frieze, self.soffit, "+z" + ("-y" if s > 0 else "+y"))
                b.box("Trim", -L2, L2, w0, s * (self.D / 2 + 0.075), self.soffit - 0.07, self.soffit, "+z" + ("-y" if s > 0 else "+y"))
        for e in ends:
            xw, xe = e * L2, X1 if e > 0 else X0
            xl = xs[-1] if e > 0 else xs[0]
            for s in sides:
                at = lambda x, y, d: (x, s * y, self.top - y * self.pitch - d)
                # rake board, its underside, the raking frieze on the wall and the shingle edge
                b.face("Trim", [at(xe, Y, self.board), at(xe, Y, 0), at(xe, 0, 0), at(xe, 0, self.board)], out=(e, 0, 0))
                b.face(under, [at(xw, Y, self.board), at(xe, Y, self.board), at(xe, 0, self.board), at(xw, 0, self.board)], out=(0, 0, -1))
                b.face(roof, [at(xl, yo, lip), at(xl, yo, 0), at(xl, 0, 0), at(xl, 0, lip)], out=(e, 0, 0))
                b.face(roof, [at(xl, yo, lip), at(xe, yo, lip), at(xe, 0, lip), at(xl, 0, lip)], out=(0, 0, -1))
                b.face("Trim", [at(xe - e * 0.012 + e * 0.034, Y, 0.075), at(xe + e * 0.022, Y, lip), at(xe + e * 0.022, 0, lip), at(xe + e * 0.022, 0, 0.075)], out=(e, 0, 0))
                b.face("Trim", [at(xe, Y, 0.075), at(xe + e * 0.022, Y, 0.075), at(xe + e * 0.022, 0, 0.075), at(xe, 0, 0.075)], out=(0, 0, -1))
                if frieze:
                    f, wy = frieze + self.board, self.D / 2
                    b.face("Trim", [at(xw + e * 0.03, wy, f), at(xw + e * 0.03, wy, self.board), at(xw + e * 0.03, 0, self.board), at(xw + e * 0.03, 0, f)], out=(e, 0, 0))
                    b.face("Trim", [at(xw, wy, f), at(xw + e * 0.03, wy, f), at(xw + e * 0.03, 0, f), at(xw, 0, f)], out=(0, 0, -1))
                # close the end of the eave box, or turn it along the gable as a cornice return
                r = returns or 0.0
                yi = self.D / 2 - r
                b.face("Trim", [(xe, s * Y, self.soffit), (xe, s * Y, self.edge), (xe, s * self.D / 2, max(self.edge, self.plate + self.thick - self.board)), (xe, s * self.D / 2, self.soffit)] if not r else [(xe, s * Y, self.soffit), (xe, s * Y, self.edge), (xe, s * yi, self.edge), (xe, s * yi, self.soffit)], out=(e, 0, 0))
                if not r:  # the side of that box towards the gable
                    k, v = s * self.D / 2, max(self.edge, self.plate + self.thick - self.board)
                    b.face("Trim", [(xw, k, self.soffit), (xe, k, self.soffit), (xe, k, v), (xw, k, v)], out=(0, -s, 0))
                if r:
                    b.face("Trim", [(xw, s * yi, self.soffit), (xe, s * yi, self.soffit), (xe, s * yi, self.edge), (xw, s * yi, self.edge)], out=(0, -s, 0))
                    b.face(under, [(xw, s * self.D / 2, self.soffit), (xe, s * self.D / 2, self.soffit), (xe, s * yi, self.soffit), (xw, s * yi, self.soffit)], out=(0, 0, -1))
                    b.face(roof, [(xe + e * 0.03, s * (Y + 0.0), self.edge + 0.004), (xe + e * 0.03, s * (yi - 0.03), self.edge + 0.004), (xw, s * (yi - 0.03), self.edge + 0.16), (xw, s * (Y - 0.18 / self.pitch), self.edge + 0.16)], out=(0, 0, 1))
                    b.face("Trim", [(xe + e * 0.03, s * (yi - 0.03), self.edge - 0.03), (xe + e * 0.03, s * (yi - 0.03), self.edge + 0.004), (xw, s * (yi - 0.03), self.edge + 0.16), (xw, s * (yi - 0.03), self.edge - 0.03)], out=(0, -s, 0))
                    b.face("Trim", [(xe + e * 0.03, s * Y, self.edge - 0.03), (xe + e * 0.03, s * Y, self.edge + 0.004), (xe + e * 0.03, s * (yi - 0.03), self.edge + 0.004), (xe + e * 0.03, s * (yi - 0.03), self.edge - 0.03)], out=(e, 0, 0))
        for e in {-1, 1} - set(ends):  # the eaves of an end that butts against something are open boxes
            for s in sides:
                b.face("Trim", [(e * L2, s * self.D / 2, self.soffit), (e * L2, s * Y, self.soffit), (e * L2, s * Y, self.edge), (e * L2, s * self.D / 2, self.plate + self.thick)], out=(e, 0, 0))
        if ridge_cap:
            for p, q in zip(xs, xs[1:]):
                for s in sides:
                    d = 0.15
                    zr = self.top + 0.022
                    b.face(ridge, [(p, s * d, zr - d * self.pitch), (q, s * d, zr - d * self.pitch), (q, 0, zr), (p, 0, zr)], out=(0, s * 0.3, 1))
                    b.face(ridge, [(p, s * d, zr - d * self.pitch - 0.02), (q, s * d, zr - d * self.pitch - 0.02), (q, s * d, zr - d * self.pitch), (p, s * d, zr - d * self.pitch)], out=(0, s, 0))


def seams(b, mat, xs, eave, ridge, high=0.032, wide=0.016):
    """Standing seams: ribs running up a slope at each x, from eave (y, z) to ridge (y, z)."""
    (y0, z0), (y1, z1) = eave, ridge
    for x in xs:
        for w in (-wide, wide):
            b.face(mat, [(x + w, y0, z0), (x, y0, z0 + high), (x, y1, z1 + high), (x + w, y1, z1)], out=(w, 0, wide))


def roof_seams(b, roof, mat="TinRust", gap=0.6, sides=(-1, 1)):
    """Seams over the whole of a tin gable roof."""
    n = round((roof.L + 2 * roof.rake) / gap)
    xs = [-roof.L / 2 - roof.rake + (roof.L + 2 * roof.rake) * i / n for i in range(1, n)]
    yo = roof.D / 2 + roof.eave + 0.02
    for s in sides:
        seams(b, mat, xs, (s * yo, roof.z(yo)), (0, roof.top))


def ribs(b, mat, x0, x1, z0, z1, y=0.0, gap=0.9, holes=(), proud=0.035, wide=0.04):
    """Upright ribs of sheet-steel siding. They stop above and below any opening (x0, x1, z0, z1) in holes."""
    n = round((x1 - x0) / gap)
    for i in range(1, n):
        x = x0 + (x1 - x0) * i / n
        runs = [(z0, z1)]
        for a, c, d, e in holes:
            if a - wide < x < c + wide:
                runs = [(lo, hi) for lo, hi in ((u, w) for r in runs for u, w in ((r[0], min(r[1], d)), (max(r[0], e), r[1]))) if hi - lo > 0.05]
        for lo, hi in runs:
            for s in (-1, 1):
                b.face(mat, [(x + s * wide, y, lo), (x, y - proud, lo), (x, y - proud, hi), (x + s * wide, y, hi)], out=(s, -1, 0))


def gutter(b, x0, x1, y, z, mat="Trim", r=0.062):
    """Half-round gutter hung on a fascia at y, its rim at z; the wall is behind (y grows into the building)."""
    p = [(y - r - r * math.cos(a), z - r * math.sin(a)) for a in (math.pi * i / 4 for i in range(5))]
    for (ya, za), (yb, zb) in zip(p, p[1:]):
        b.face(mat, [(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)], out=(0, (ya + yb) / 2 - y + r, (za + zb) / 2 - z), smooth=True)
    for x, s in ((x0, -1), (x1, 1)):
        b.face(mat, [(x, a, c) for a, c in p], out=(s, 0, 0))


def downpipe(b, x, y_gutter, z_gutter, y_wall=-0.05, z_foot=0.12, mat="Trim", r=0.034, kick=0.22):
    b.tube(mat, [(x, y_gutter, z_gutter), (x, y_gutter, z_gutter - 0.07), (x, y_wall - 0.012, z_gutter - 0.07 - abs(y_gutter - y_wall) * 0.8), (x, y_wall - 0.012, z_foot + 0.12), (x, y_wall - kick, z_foot)], r * 1.1, 4, False)
    n = max(1, round((z_gutter - z_foot) / 2.6))
    for i in range(n):
        z = z_foot + 0.5 + (z_gutter - z_foot - 1.3) * i / max(1, n - 1)
        b.box(mat, x - r - 0.018, x + r + 0.018, y_wall - 0.012 - r * 0.6, 0, z, z + 0.03, "+y+z-z")


def chimney(b, x, y, z0, z1, w=0.62, d=0.62, mat="Brick", flues=1, roof_at=None):
    """Brick stack with a corbelled head, clay flues and step flashing. roof_at(y) gives the roof height beside it."""
    b.box(mat, x - w / 2, x + w / 2, y - d / 2, y + d / 2, z0, z1 - 0.30, "-z+z")
    for i, (a, h0, h1) in enumerate(((0.045, 0.30, 0.08), (0.02, 0.08, 0.0))):
        b.box(mat, x - w / 2 - a, x + w / 2 + a, y - d / 2 - a, y + d / 2 + a, z1 - h0, z1 - h1, "" if i < 1 else "-z")
    for i in range(flues):
        fx = x + (i - (flues - 1) / 2) * 0.32
        b.tube("Paper", [(fx, y, z1), (fx, y, z1 + 0.13)], 0.10, 6, False, False)
        b.face("WindowDark", [(fx + 0.1 * math.cos(a), y + 0.1 * math.sin(a), z1 + 0.125) for a in (math.pi * (k + 0.5) / 3 for k in range(6))], out=(0, 0, 1))
    if roof_at:
        g = 0.012
        for s in (-1, 1):
            xs = x + s * (w / 2 + g)
            ys = [y - d / 2 - g, y, y + d / 2 + g]
            for p, q in zip(ys, ys[1:]):
                b.face("Zinc", [(xs, p, roof_at(p) - 0.02), (xs, q, roof_at(q) - 0.02), (xs, q, roof_at(q) + 0.16), (xs, p, roof_at(p) + 0.16)], out=(s, 0, 0))
            yy = y + s * (d / 2 + g)
            b.face("Zinc", [(x - w / 2 - g, yy, roof_at(yy) - 0.02), (x + w / 2 + g, yy, roof_at(yy) - 0.02), (x + w / 2 + g, yy, roof_at(yy) + 0.14), (x - w / 2 - g, yy, roof_at(yy) + 0.14)], out=(0, s, 0))


# ---------------------------------------------------------------- porches and steps
def turned_post(b, x, y, z0, z1, mat="Trim", sides=5):
    h = z1 - z0
    b.box(mat, x - 0.06, x + 0.06, y - 0.06, y + 0.06, z0, z0 + h * 0.36, "-z")
    b.box(mat, x - 0.06, x + 0.06, y - 0.06, y + 0.06, z1 - h * 0.17, z1, "+z")
    a, c = z0 + h * 0.36, z1 - h * 0.17
    k = c - a
    b.lathe(mat, [(0.036, a), (0.058, a + 0.10), (0.042, c)], x, y, sides, caps=False)


def bracket(b, x, y, z, reach, drop, side=1, thick=0.045, mat="Trim"):
    """Sawn curved bracket between a post and the beam above it, running along x."""
    n, pts = 3, [(0, 0), (reach, 0), (reach, -drop * 0.16)]
    for i in range(1, n):
        a = math.pi / 2 * i / n
        pts.append((reach * (1 - math.sin(a)) + 0.03, -drop * (1 - math.cos(a)) - drop * 0.16))
    pts += [(drop * 0.10 + 0.02, -drop * 0.92), (0, -drop)]
    p = [(x + side * u, z + w) for u, w in pts]
    b.face(mat, [(u, y - thick / 2, w) for u, w in p], out=(0, -1, 0))  # one side: plain things show from behind too
    for (u0, w0), (u1, w1) in zip(p[2:], p[3:]):
        b.face(mat, [(u0, y - thick / 2, w0), (u1, y - thick / 2, w1), (u1, y + thick / 2, w1), (u0, y + thick / 2, w0)], out=(side, 0, -1))


def rail(b, x0, x1, y, z, h=0.78, gap=0.175, mat="Trim", step=0.0):
    """Handrail with square balusters along x. step raises the far end, for a stair rail."""
    b.extrude(mat, [(y - 0.035, z + h - 0.05), (y + 0.035, z + h - 0.05), (y + 0.028, z + h + 0.005), (y - 0.028, z + h + 0.005)], x0, x1, "")
    b.box(mat, x0, x1, y - 0.022, y + 0.022, z + 0.09, z + 0.14, "-x+x-z")
    n = max(1, round((x1 - x0) / gap))
    for i in range(1, n):
        x = x0 + (x1 - x0) * i / n
        for s in (-1, 1):  # two sides are enough: plain things show from behind too
            b.face(mat, [(x, y - 0.019, z + 0.14), (x + s * 0.017, y + 0.014, z + 0.14), (x + s * 0.017, y + 0.014, z + h - 0.05), (x, y - 0.019, z + h - 0.05)], out=(s, -0.5, 0))


def lattice(b, x0, x1, z0, z1, y, mat="Trim"):
    """Framed diagonal lattice under a porch. The lath is in the picture."""
    f = 0.075
    b.sheet(mat, rect(x0, x1, z0, z1), [rect(x0 + f, x1 - f, z0 + f, z1 - f)], y)
    b.face("Lattice", [(x0 + f, y + 0.02, z0 + f), (x1 - f, y + 0.02, z0 + f), (x1 - f, y + 0.02, z1 - f), (x0 + f, y + 0.02, z1 - f)], out=(0, -1, 0))


def porch_roof(b, x0, x1, front, wall, z0, z1, inset=0.9, mat="Roof", left=True, right=True, fascia=0.13, over=0.03):
    """Low hipped porch roof against a wall at y = wall. z0 is the top of its edge, z1 where it meets the wall."""
    a, c = x0 + (inset if left else 0), x1 - (inset if right else 0)
    b.box("Trim", x0, x1, front, wall, z0 - fascia, z0, "+y-z+z")
    b.face("Trim", [(x0, front, z0 - fascia), (x1, front, z0 - fascia), (x1, wall, z0 - fascia), (x0, wall, z0 - fascia)], out=(0, 0, -1))
    u, v, f = x0 - over * left, x1 + over * right, front - over
    b.face(mat, [(u, f, z0), (v, f, z0), (c, wall, z1), (a, wall, z1)], out=(0, 0, 1))
    b.box(mat, u, v, f, front, z0 - 0.03, z0, "+y+z-x+x")
    for on, s, e, t in ((left, -1, u, a), (right, 1, v, c)):
        if on:
            b.face(mat, [(e, f, z0), (e, wall, z0), (t, wall, z1)], out=(s * 0.3, 0, 1))
            b.face(mat, [(e, f, z0 - 0.03), (e, wall, z0 - 0.03), (e, wall, z0), (e, f, z0)], out=(s, 0, 0))
            b.face("Trim", [(e, wall, z0 - fascia), (t, wall, z0 - fascia), (t, wall, z1), (e, wall, z0)], out=(0, 1, 0))  # where it runs past the house
        else:
            b.face("Trim", [(t, front, z0), (t, wall, z0), (t, wall, z1)], out=(s, 0, 0))
    b.box("Zinc", a, c, wall - 0.03, wall, z1 - 0.02, z1 + 0.10, "+y-z")


def bin_can(b, x, y, z=0.0, m="Zinc"):
    """Dustbin with its lid."""
    b.lathe(m, [(0.21, z), (0.24, z + 0.62), (0.26, z + 0.62), (0.25, z + 0.67), (0.0, z + 0.74)], x, y, 9, caps=False)


def _clip(poly, a, c):
    for lim, keep in ((a, 1), (c, -1)):
        out = []
        for p, q in zip(poly, poly[1:] + poly[:1]):
            ip, iq = (p[0] - lim) * keep >= 0, (q[0] - lim) * keep >= 0
            if ip:
                out.append(p)
            if ip != iq:
                t = (lim - p[0]) / (q[0] - p[0])
                out.append((lim, p[1] + (q[1] - p[1]) * t))
        poly = out
        if not poly:
            break
    return poly


def steps(b, x0, x1, y0, y1, z, n, mat="Deck", riser="Trim", ground=-0.4):
    """Steps climbing from y0 (at the ground) to y1 (at height z)."""
    for i in range(n):
        ya, yb = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n
        t = z * (i + 1) / (n + 1)
        b.box(mat, x0 - 0.02, x1 + 0.02, ya - 0.02, yb, t - 0.035, t, "+y")
        b.face(riser, [(x0, ya + 0.005, ground if i == 0 else z * i / (n + 1)), (x1, ya + 0.005, ground if i == 0 else z * i / (n + 1)), (x1, ya + 0.005, t - 0.035), (x0, ya + 0.005, t - 0.035)], out=(0, -1, 0))
        for s, x in ((-1, x0), (1, x1)):
            b.face(riser, [(x, ya, ground), (x, yb, ground), (x, yb, t - 0.035), (x, ya, t - 0.035)], out=(s, 0, 0))


# ---------------------------------------------------------------- lamps and small fittings
def jar_lamp(b, x, z, y=0.0, reach=4.5):
    """Porch lamp: a glass jar in a cast holder on the wall."""
    b.box("Ironwork", x - 0.05, x + 0.05, y - 0.025, y, z - 0.07, z + 0.07, "+y")
    b.tube("Ironwork", [(x, y - 0.02, z + 0.02), (x, y - 0.13, z + 0.05)], 0.012, 3, False)
    b.lathe("LampWarm", [(0.0, z - 0.14), (0.052, z - 0.12), (0.050, z + 0.01)], x, y - 0.13, 6, caps=False)
    b.lathe("Ironwork", [(0.065, z + 0.0), (0.0, z + 0.05)], x, y - 0.13, 6, caps=False)
    b.light(x, y - 0.25, z - 0.1, reach)


def gooseneck(b, x, z, y=0.0, out=0.75, mat="Ironwork", reach=5.0):
    """Enamel shade on a bent pipe, lighting a sign below it."""
    b.box(mat, x - 0.045, x + 0.045, y - 0.02, y, z - 0.045, z + 0.045, "+y")
    b.tube(mat, [(x, y, z), (x, y - out * 0.25, z + 0.22), (x, y - out * 0.7, z + 0.26), (x, y - out * 0.95, z + 0.10), (x, y - out, z - 0.02)], 0.014, 4, False)
    b.lathe(mat, [(0.17, z - 0.14), (0.13, z - 0.07), (0.05, z - 0.03), (0.0, z + 0.02)], x, y - out, 8)
    b.lathe("LampWarm", [(0.0, z - 0.150), (0.165, z - 0.139)], x, y - out, 8)
    b.light(x, y - out, z - 0.25, reach)


def tube_light(b, x0, x1, y, z, mat="LampWarm"):
    """Fluorescent fitting on a ceiling."""
    b.box("White", x0, x1, y - 0.11, y + 0.11, z - 0.05, z, "+z")
    b.box(mat, x0 + 0.03, x1 - 0.03, y - 0.08, y + 0.08, z - 0.075, z - 0.05, "+z")


def meter_and_mast(b, x, z=1.5, top=6.5, wall=0.0):
    """Electric meter, its pipe up the wall and the weatherhead where the wires come in."""
    y = -0.09 - wall
    b.box("Zinc", x - 0.10, x + 0.10, y - 0.03, 0, z - 0.24, z + 0.24, "+y")
    with b.at(x, y - 0.03, z + 0.05, 0, 90):
        b.lathe("Lino", [(0.085, 0.0), (0.072, 0.09), (0.0, 0.105)], sides=7, caps=False)
    b.tube("Zinc", [(x, y + 0.02, z + 0.24), (x, y + 0.02, top)], 0.028, 4, False)
    b.tube("Zinc", [(x, y + 0.02, top), (x, y - 0.12, top + 0.06)], [0.045, 0.05], 5)
    b.tube("Zinc", [(x, y + 0.02, z - 0.24), (x, y + 0.02, 0.0)], 0.016, 3, False)
    for k in (0.3, 0.75):
        zz = z + 0.3 + (top - z - 0.3) * k
        b.box("Zinc", x - 0.05, x + 0.05, y - 0.012, 0, zz, zz + 0.03, "+y+z-z")
    for s in (-1, 1):  # drip loops
        b.tube("Ironwork", [(x + s * 0.03, y - 0.12, top + 0.05), (x + s * 0.03, y - 0.20, top - 0.12), (x + s * 0.06, y - 0.32, top - 0.02)], 0.008, 3, False)


def aerial(b, x, y, z0, z1, r=0.014):
    """Rooftop television aerial."""
    b.tube("Zinc", [(x, y, z0), (x, y, z1)], r, 5)
    z = z1 - 0.08
    b.tube("Zinc", [(x - 0.62, y, z), (x + 0.62, y, z)], 0.010, 4)
    for i, h in enumerate((0.62, 0.56, 0.50, 0.44, 0.40, 0.36, 0.33)):
        xx = x - 0.58 + i * 0.19
        b.face("Zinc", [(xx - 0.007, y - h, z + 0.012), (xx + 0.007, y - h, z + 0.012), (xx + 0.007, y + h, z + 0.012), (xx - 0.007, y + h, z + 0.012)])


def cylinder_tank(b, x, y, z0, r=0.19, h=1.15, mat="Trim"):
    """Upright bottled-gas cylinder with its collar and valve."""
    b.lathe(mat, [(r, z0), (r, z0 + h - 0.14), (r * 0.72, z0 + h - 0.03), (0, z0 + h)], x, y, 8, caps=False)
    b.tube(mat, [(x, y, z0 + h - 0.03), (x, y, z0 + h + 0.13)], r * 0.55, 6, False)


def wood_pile(b, x0, x1, y0, y1, z1, rng, z0=0.0):
    """Stacked firewood: a textured face, an uneven top of real logs, and posts at the ends. The face looks to -y."""
    n = max(3, round((x1 - x0) / 0.20))
    b.box("Logs", x0, x1, y0, y1, z0, z1 - 0.05, "+y-z")
    for i in range(n):
        x = x0 + (i + 0.5) * (x1 - x0) / n
        r = rng.uniform(0.075, 0.11)
        z = z1 - 0.05 + rng.uniform(-0.02, 0.05)
        a, c = y0 - rng.uniform(0, 0.05), y1 - rng.uniform(0, 0.05)
        b.tube("Bark", [(x, a, z), (x + rng.uniform(-0.03, 0.03), c, z)], r, 5, False)
        b.face("Logs", [(x + r * math.cos(k * 1.2566), a, z + r * math.sin(k * 1.2566)) for k in range(5)], out=(0, -1, 0))
    for x in (x0 - 0.05, x1 + 0.05):
        b.box("Timber", x - 0.04, x + 0.04, (y0 + y1) / 2 - 0.05, (y0 + y1) / 2 + 0.05, z0, z1 + 0.18, "-z")


def bulkhead(b, x0, x1, y, z, deep=1.5, mat="Door", base="Concrete"):
    """Sloping cellar doors against a wall at y (deeper into the yard is -y)."""
    f, hi, lo = y - deep, z, 0.22
    for s, x in ((-1, x0), (1, x1)):
        b.face(base, [(x, y, -0.5), (x, f, -0.5), (x, f, lo), (x, y, hi)], out=(s, 0, 0))
    b.face(base, [(x0, f, -0.5), (x1, f, -0.5), (x1, f, lo), (x0, f, lo)], out=(0, -1, 0))
    m = (x0 + x1) / 2
    at = lambda x, t, up: (x, f + (y - f) * t, lo + (hi - lo) * t + up)
    for a, c in ((x0 - 0.04, m - 0.006), (m + 0.006, x1 + 0.04)):
        b.face(mat, [at(a, -0.03, 0.05), at(c, -0.03, 0.05), at(c, 1, 0.05), at(a, 1, 0.05)], out=(0, 0, 1))
        b.face(mat, [at(a, -0.03, 0), at(c, -0.03, 0), at(c, -0.03, 0.05), at(a, -0.03, 0.05)], out=(0, -1, 0))
        for s, x in ((-1, a), (1, c)):
            b.face(mat, [at(x, -0.03, 0), at(x, 1, 0), at(x, 1, 0.05), at(x, -0.03, 0.05)], out=(s, 0, 0))
        for t in (0.12, 0.85):
            b.face(mat, [at(a + 0.03, t, 0.075), at(c - 0.03, t, 0.075), at(c - 0.03, t + 0.09, 0.075), at(a + 0.03, t + 0.09, 0.075)], out=(0, 0, 1))
            b.face(mat, [at(a + 0.03, t, 0.05), at(c - 0.03, t, 0.05), at(c - 0.03, t, 0.075), at(a + 0.03, t, 0.075)], out=(0, -1, 0))
    b.box("Ironwork", m - 0.10, m + 0.10, f + deep * 0.42, f + deep * 0.44, lo + (hi - lo) * 0.42 + 0.05, lo + (hi - lo) * 0.42 + 0.11, "-z")


# ---------------------------------------------------------------- shop fronts
def cornice(b, x0, x1, z, h=0.95, out=0.45, brackets=6, mat="Trim", pairs=False, dentils=True, panels=True):
    """Bracketed Italianate cornice on a wall at y = 0; z is its foot. Built up as moulding, frieze, brackets and crown."""
    ends = "-x+x"
    f = z + 0.10
    crown = z + h - 0.24
    b.extrude(mat, [(0, z), (0, z + 0.10), (-0.07, z + 0.10), (-0.07, z + 0.05), (-0.03, z)], x0, x1, ends)
    b.box(mat, x0, x1, -0.035, 0, f, crown, "+y-z+z")
    # crown: soffit, fascia, cyma
    p = [(0, crown), (0, z + h), (-out - 0.06, z + h), (-out - 0.06, z + h - 0.05), (-out, z + h - 0.12), (-out, crown + 0.02), (-out + 0.03, crown)]
    b.extrude(mat, p, x0, x1, ends)
    n = brackets
    spots = [x0 + 0.13 + (x1 - x0 - 0.26) * i / (n - 1) for i in range(n)]
    if pairs:
        spots = sorted([s - 0.12 for s in spots[1:]] + [s + 0.12 for s in spots[:-1]])
    bw, bh, bo = 0.12, (crown - f) * 0.96, out - 0.07
    prof = [(-0.035, crown), (-bo, crown), (-bo, crown - bh * 0.24), (-bo * 0.80, crown - bh * 0.42), (-bo * 0.38, crown - bh * 0.62), (-bo * 0.30, crown - bh * 0.86), (-0.035, crown - bh)]
    for s in spots:
        q = prof[::-1]
        for (ya, za), (yb, zb) in zip(prof[1:], prof[2:]):
            b.face(mat, [(s - bw / 2, ya, za), (s + bw / 2, ya, za), (s + bw / 2, yb, zb), (s - bw / 2, yb, zb)], out=(0, -1, -0.5))
        for e, x in ((-1, s - bw / 2), (1, s + bw / 2)):
            b.face(mat, [(x, y, zz) for y, zz in q], out=(e, 0, 0))
    if dentils:
        k = int((x1 - x0) / 0.16)
        for i in range(k):
            x = x0 + (x1 - x0) * (i + 0.5) / k
            if min(abs(x - s) for s in spots) > 0.12:
                b.box(mat, x - 0.04, x + 0.04, -0.10, -0.035, crown - 0.10, crown, "+y+z")
    if panels:
        for a, c in zip(spots, spots[1:]):
            if c - a > 0.5:
                b.panels(mat, a + 0.10, c - 0.10, f + 0.05, crown - 0.16, -0.055, [(a + 0.18, c - 0.18, f + 0.11, crown - 0.22)], 0.02, 0.02)
                b.box(mat, a + 0.10, c - 0.10, -0.055, -0.035, f + 0.05, crown - 0.16, "-y+y")


def shelves(b, x0, x1, y0, y1, z0, rows=5, face="-y", mat="Room", goods="Stock"):
    """A run of stocked shelves. The goods are in the texture, whose rows repeat every 1/3 m from z = 0."""
    z1 = z0 + rows / 3
    n = {"-y": (0, -1, 0), "+x": (1, 0, 0), "-x": (-1, 0, 0), "+y": (0, 1, 0)}[face]
    p = {
        "-y": [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)],
        "+y": [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)],
        "+x": [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)],
        "-x": [(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)],
    }[face]
    # goods sit back from the shelf edge
    q = [tuple(Vector(v) - Vector(n) * 0.10) for v in p]
    b.face(goods, q, out=n)
    if face in ("+x", "-x"):  # shelves that stand across the shop are seen from behind too
        u = x0 if face == "+x" else x1
        b.face(mat, [(u, y0, z0 - 0.02), (u, y1, z0 - 0.02), (u, y1, z1), (u, y0, z1)], out=(-n[0], 0, 0))
    for i in range(rows + 1):
        z = z0 + i / 3
        if face in ("-y", "+y"):
            b.box(mat, x0, x1, y0, y1, z - 0.022, z + 0.004, "+y" if face == "-y" else "-y")
        else:
            b.box(mat, x0, x1, y0, y1, z - 0.022, z + 0.004, "-x" if face == "+x" else "+x")
    if face in ("-y", "+y"):
        for x in (x0, x1):
            b.box(mat, x - 0.015, x + 0.015, y0, y1, z0 - 0.02, z1, "-z")
    else:
        for y in (y0, y1):
            b.box(mat, x0, x1, y - 0.015, y + 0.015, z0 - 0.02, z1, "-z")


def interior(b, x0, x1, y0, y1, z0, z1, floor="Deck", wall="Room", ceiling="Room", glow=None):
    """Inside of a room: floor, back, sides and ceiling, facing in. The front is left open for the glazing."""
    b.face(floor, [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], out=(0, 0, 1))
    b.face(ceiling, [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], out=(0, 0, -1))
    b.face(wall, [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], out=(0, -1, 0))
    b.face(wall, [(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], out=(1, 0, 0))
    b.face(wall, [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], out=(-1, 0, 0))


def pane(b, x0, x1, z0, z1, y=0.0, frame="Door", f=0.06, thick=0.07, glass="WindowGlass", back=True):
    """Plate-glass window in a frame, for shop fronts."""
    b.sheet(frame, rect(x0, x1, z0, z1), [rect(x0 + f, x1 - f, z0 + f, z1 - f)], y)
    a, c, d, e, g = x0 + f, x1 - f, z0 + f, z1 - f, y + thick * 0.5
    b.face(frame, [(a, y, d), (a, g, d), (a, g, e), (a, y, e)], out=(1, 0, 0))
    b.face(frame, [(c, y, d), (c, g, d), (c, g, e), (c, y, e)], out=(-1, 0, 0))
    b.face(frame, [(a, y, d), (c, y, d), (c, g, d), (a, g, d)], out=(0, 0, 1))
    b.face(frame, [(a, y, e), (c, y, e), (c, g, e), (a, g, e)], out=(0, 0, -1))
    b.face(glass, [(a, g, d), (c, g, d), (c, g, e), (a, g, e)], out=(0, -1, 0))


def sign_board(b, x0, x1, z0, z1, mat="Door", y=-0.09, edge="Trim", border=0.05):
    """Long painted board with a moulded edge."""
    b.box(mat, x0, x1, y, 0, z0, z1, "+y")
    for a, c, d, e in ((x0, x1, z1 - border, z1), (x0, x1, z0, z0 + border)):
        b.box(edge, a, c, y - 0.025, y, d, e, "+y")
    for a, c in ((x0, x0 + border), (x1 - border, x1)):
        b.box(edge, a, c, y - 0.025, y, z0 + border, z1 - border, "+y+z-z")


def place(b, name, x, z, y=-0.012, thick=0.0, edge="Trim", scale=1.0):
    """Put a sign from the shared sheets on the wall: x is its left side, z its foot. Returns (x, z, width, height)."""
    from buildings_signs import SIDE, SIGNS, pack

    sheet, px, py, pw, ph = pack()[name]
    w, h = (v * scale for v in SIGNS[name]["size"])
    m = {"signs_a": "SignPaint", "signs_b": "SignPaintB", "signs_lit": "SignLit"}[sheet]
    e = 0.4 / SIDE
    u0, u1, v0, v1 = px / SIDE + e, (px + pw) / SIDE - e, 1 - (py + ph) / SIDE + e, 1 - py / SIDE - e
    b.face(m, [(x, y - thick, z), (x + w, y - thick, z), (x + w, y - thick, z + h), (x, y - thick, z + h)], out=(0, -1, 0), uv=[(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    if thick:
        b.box(edge, x, x + w, y - thick, y, z, z + h, "-y")  # the back goes by itself when a wall is behind it
    return x, z, w, h


def place_round(b, name, x, z, r, y=-0.012, sides=20):
    """A round sign, without the square corners of its picture."""
    from buildings_signs import SIDE, pack

    sheet, px, py, pw, ph = pack()[name]
    ring = [(math.cos(2 * math.pi * (i + 0.5) / sides), math.sin(2 * math.pi * (i + 0.5) / sides)) for i in range(sides)]
    uv = [((px + pw * (0.5 + 0.49 * c)) / SIDE, 1 - (py + ph * (0.5 - 0.49 * s)) / SIDE) for c, s in ring]
    b.face({"signs_a": "SignPaint", "signs_b": "SignPaintB", "signs_lit": "SignLit"}[sheet], [(x + r * c, y, z + r * s) for c, s in ring], out=(0, -1, 0), uv=uv)


def hanging(b, name, x, y, z, thick=0.06, edge="Zinc", scale=1.0):
    """A sign with two faces that look along the wall; y is its outer end, x its middle."""
    from buildings_signs import SIGNS

    w = SIGNS[name]["size"][0] * scale
    for s, turn in ((1, 90), (-1, 270)):
        with b.at(x + s * thick / 2, y + w / 2, 0, turn):
            _, _, w, h = place(b, name, -w / 2, z, 0.0, scale=scale)
    b.box(edge, x - thick / 2, x + thick / 2, y, y + w, z, z + h, "-x+x")
    return w, h


def awning(b, x0, x1, z, drop=0.75, out=1.15, mat="Accent", stripes=0, second="White"):
    """Canvas awning on a folding frame, with a scalloped valance."""
    n = stripes or 1
    for i in range(n):
        a, c = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        m = mat if i % 2 == 0 else second
        b.face(m, [(a, -out, z - drop), (c, -out, z - drop), (c, -0.02, z), (a, -0.02, z)], out=(0, -0.3, 1))
        k = (a + c) / 2
        v = [(a, z - drop), (c, z - drop), (c, z - drop - 0.17), (k, z - drop - 0.23), (a, z - drop - 0.17)]
        b.face(m, [(u, -out - 0.002, w) for u, w in v], out=(0, -1, 0))
    for x in (x0 + 0.02, x1 - 0.02):
        b.tube("Galvanised", [(x, -out + 0.02, z - drop - 0.02), (x, 0, z - drop - 0.12)], 0.012, 4, False)
    b.tube("Galvanised", [(x0, -out + 0.02, z - drop - 0.02), (x1, -out + 0.02, z - drop - 0.02)], 0.014, 4)


def put_sign(b, key, y=-0.012, mat=None, turn=0, thick=0.0, edge="Trim"):
    """Hang a sign where buildings_signs.AT has it for this building."""
    from buildings_signs import AT

    return place(b, *AT[b.kind][key], y, thick, edge)


def barn_sash(b, x, z, w, h, bars=(3, 2), paint="Trim", lit=False, broken=None, wall_deep=0.12):
    """Small fixed barn window with a flat board surround. Returns the hole."""
    x0, x1, z1, c = x - w / 2, x + w / 2, z + h, 0.10
    for a, d in ((x0 - c, x0), (x1, x1 + c)):
        b.box(paint, a, d, -0.024, wall_deep, z, z1, "+y-z+z")
    b.box(paint, x0 - c - 0.03, x1 + c + 0.03, -0.034, wall_deep, z1, z1 + c, "+y")
    b.box(paint, x0 - c - 0.02, x1 + c + 0.02, -0.05, wall_deep, z - 0.07, z, "+y")
    b.sheet(paint, rect(x0, x1, z, z1), [rect(x0 + 0.04, x1 - 0.04, z + 0.05, z1 - 0.04)], wall_deep * 0.55)
    y = wall_deep * 0.55
    for i in range(1, bars[0]):
        u = x0 + w * i / bars[0]
        b.face(paint, [(u - 0.012, y + 0.004, z + 0.05), (u + 0.012, y + 0.004, z + 0.05), (u + 0.012, y + 0.004, z1 - 0.04), (u - 0.012, y + 0.004, z1 - 0.04)], out=(0, -1, 0))
    for i in range(1, bars[1]):
        v = z + h * i / bars[1]
        b.face(paint, [(x0, y + 0.005, v - 0.012), (x1, y + 0.005, v - 0.012), (x1, y + 0.005, v + 0.012), (x0, y + 0.005, v + 0.012)], out=(0, -1, 0))
    if broken is None:
        b.face("WindowGlass", [(x0, y + 0.012, z), (x1, y + 0.012, z), (x1, y + 0.012, z1), (x0, y + 0.012, z1)], out=(0, -1, 0))
    else:  # one light is gone
        i, j = broken
        for a in range(bars[0]):
            for d in range(bars[1]):
                if (a, d) != (i, j):
                    u, v = x0 + w * a / bars[0], z + h * d / bars[1]
                    b.face("WindowGlass", [(u, y + 0.012, v), (u + w / bars[0], y + 0.012, v), (u + w / bars[0], y + 0.012, v + h / bars[1]), (u, y + 0.012, v + h / bars[1])], out=(0, -1, 0))
    room(b, x0, x1, z, z1, wall_deep - 0.035, lit=lit)
    return rect(x0 - c, x1 + c, z - 0.06, z1 + c - 0.01)


def plank_door(b, x0, x1, z0, z1, y, boards="Barnboard", trim="Trim", brace="z", wide=0.14, thick=0.05):
    """Boarded door leaf standing proud of the wall at y: a sheet of boards with a trim frame and diagonal braces.
    brace: z, x, or none; a tall leaf gets a middle rail."""
    b.fine = True
    b.box(boards, x0, x1, y, y + thick, z0, z1, "")
    b.fine = False
    f = y - 0.028
    mid = [(z0 + z1) / 2] if z1 - z0 > 2.6 else []
    for a, c in ((z0, z0 + wide), (z1 - wide, z1), *[(m - wide / 2, m + wide / 2) for m in mid]):
        b.box(trim, x0, x1, f, y, a, c, "+y")
    for a, c in ((x0, x0 + wide), (x1 - wide, x1)):
        b.box(trim, a, c, f, y, z0 + wide, z1 - wide, "+y-z+z")
    levels = [z0 + wide] + [v for m in mid for v in (m - wide / 2, m + wide / 2)] + [z1 - wide]
    for i in range(0, len(levels), 2):
        lo, hi = levels[i], levels[i + 1]
        runs = [((x0 + wide, lo), (x1 - wide, hi))] if brace != "none" else []
        if brace == "x":
            runs.append(((x0 + wide, hi), (x1 - wide, lo)))
        for k, ((xa, za), (xb, zb)) in enumerate(runs):
            t = wide * 0.55
            g = f + 0.004 + k * 0.004
            b.face(trim, [(xa, g, za - t), (xb, g, zb - t), (xb, g, zb + t), (xa, g, za + t)], out=(0, -1, 0))
            for s in (-1, 1):
                b.face(trim, [(xa, g, za + s * t), (xb, g, zb + s * t), (xb, y, zb + s * t), (xa, y, za + s * t)], out=(0, 0, s))

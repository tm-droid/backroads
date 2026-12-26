"""Small mesh tools the van needs on top of the pickup's."""
import math

from pickup_cabin import along, knob, out_of, quad, slab, to_driver, vent  # noqa: F401
from pickup_kit import *  # noqa: F403
from pickup_kit import area_normal, normal_at
from pickup_kit import box as bevelled


def box(size, frame, mat, c=0.003, skip=""):
    """Block with bevelled edges, or square ones where it is too thin for a bevel to be seen."""
    return bevelled(size, frame, mat, 0 if min(size) < 0.0135 else c, skip)


def bolt(p, d, r, h, mat="Steel"):
    """Plain hexagon head."""
    f = T(p) @ V(d).to_track_quat("Z", "Y").to_matrix().to_4x4()
    a = [V((r * math.cos(math.pi * i / 3), r * math.sin(math.pi * i / 3), 0)) for i in range(6)]
    up = V((0, 0, h))
    return soft(a + [q + up for q in a], [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)] + [tuple(range(6, 12))], mat, 20).moved(f)


def grid(surf, us, vs, mat, want, exact=True, lift=0.0):
    """Surface through surf(u, v) at the given lines, shaded by its true normals. mat may be mat(u, v)."""
    o = Mesh()
    P = [[surf(u, v) for u in us] for v in vs]
    N = [[normal_at(surf, u, v) for u in us] for v in vs]
    w = want if callable(want) else lambda p: V(want)
    s = sum(N[j][i].dot(w(P[j][i])) for j in range(len(vs)) for i in range(len(us)))
    k = 1 if s >= 0 else -1
    N = [[n * k for n in r] for r in N]
    for j in range(len(vs) - 1):
        for i in range(len(us) - 1):
            ids = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]
            p, n = [P[a][b] + N[a][b] * lift for a, b in ids], [N[a][b] for a, b in ids]
            if area_normal(p).length < 1e-10:
                continue
            if area_normal(p).dot(n[0] + n[2]) < 0:
                p, n = p[::-1], n[::-1]
            b = len(o.v)
            o.v += p
            o.f.append(tuple(range(b, b + 4)))
            o.n.append(n)
            o.m.append(mat(us[i], vs[j]) if callable(mat) else mat)
    return o


def flat(points, mat, want):
    """One flat face, turned to look along want."""
    return facing(soft([V(p) for p in points], [tuple(range(len(points)))], mat), lambda p: V(want))


def patch(outline, frame, mat):
    """One flat face in a frame's own x and y: painted marks, holes, windows."""
    f = frame.to_3x3() @ V((0, 0, 1))
    return flat([frame @ V((a, b, 0)) for a, b, *_ in outline], mat, f)


def screw(f, r, mat="Steel"):
    """Flat screw head on a surface."""
    return patch([(r * math.cos(math.pi * i / 3), r * math.sin(math.pi * i / 3)) for i in range(6)], f, mat)


def ribbon(a, b, mat, want, angle=60):
    """Strip between two rows of points."""
    return sheet([a, b], mat, want, angle)


def hat(path, normals, w, h, mat, foot=0.014, caps=False):
    """Pressed stiffener: flat top, sloping sides, thin feet."""
    k = w / 2
    return strip(path, normals, [(-k - foot, 0.0015), (-k, 0.0015), (-k + h * 0.35, h), (k - h * 0.35, h), (k, 0.0015), (k + foot, 0.0015)], mat, caps=caps, angle=35)


def oval(w, h, n=4):
    return rrect(w, h, min(w, h) * 0.499, n)


def cyl(a, b, r, mat, sides=10, caps=True):
    return tube([a, b], r, mat, sides, caps=caps, smooth=False)


def ragged(rng, edge, depth):
    """Uneven copy of an edge, for grime and rust."""
    return [p + d * rng.uniform(0.4, 1.0) * depth for p, d in edge]


def label(lines, f, size, mat, gap=1.35, align="LEFT", bold=0.0):
    return [text(t, size, f @ T((0, -i * size * gap, 0)), mat, align, bold=bold) for i, t in enumerate(lines) if t]

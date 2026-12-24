"""Outline kit. A glyph is a set of closed contours; every number is computed from the
master position t (0 = year 1, 1 = year 2000), so both masters keep the same points."""
import math

class Node:
    __slots__ = ('x', 'y', 'i', 'o', 'k')
    def __init__(s, x, y, i=None, o=None, k=None): s.x, s.y, s.i, s.o, s.k = x, y, i, o, k

def S(x, y, a, k=None):
    "Smooth node: the curve passes through (x, y) heading in direction a, in degrees."
    return Node(x, y, a, a, k)

def K(x, y, i=None, o=None, k=None):
    "Corner: i and o are the arriving and leaving directions; None means a straight side."
    return Node(x, y, i, o, k)

def _d(a): return math.cos(math.radians(a)), math.sin(math.radians(a))

def _seg(a, b, k0=.565):
    if a.o is None and b.i is None: return ('l', (b.x, b.y))
    dx, dy = b.x - a.x, b.y - a.y; L = math.hypot(dx, dy)
    ka, kb = a.k or k0, b.k or k0
    if a.o is None or b.i is None:
        if a.o is None:
            d1 = _d(b.i); c2 = (b.x - d1[0]*L*.42, b.y - d1[1]*L*.42)
            return ('c', (a.x + (c2[0]-a.x)*.45, a.y + (c2[1]-a.y)*.45), c2, (b.x, b.y))
        d0 = _d(a.o); c1 = (a.x + d0[0]*L*.42, a.y + d0[1]*L*.42)
        return ('c', c1, (b.x + (c1[0]-b.x)*.45, b.y + (c1[1]-b.y)*.45), (b.x, b.y))
    d0, d1 = _d(a.o), _d(b.i); det = d0[0]*d1[1] - d0[1]*d1[0]
    u = w = -1
    if abs(det) > .05:
        u = (dx*d1[1] - dy*d1[0]) / det; w = (d0[0]*dy - d0[1]*dx) / det
    if u > 0 and w > 0 and u < 3*L and w < 3*L:
        return ('c', (a.x + d0[0]*u*ka, a.y + d0[1]*u*ka), (b.x - d1[0]*w*kb, b.y - d1[1]*w*kb), (b.x, b.y))
    h = L * .40
    return ('c', (a.x + d0[0]*h, a.y + d0[1]*h), (b.x - d1[0]*h, b.y - d1[1]*h), (b.x, b.y))

def path(*n):
    "Closed contour through the nodes: (start, [segments])."
    return (n[0].x, n[0].y), [_seg(n[i], n[(i+1) % len(n)]) for i in range(len(n))]

def _pts(c): return [c[0]] + [p for s in c[1] for p in s[1:]]

def area(c):
    a = 0; p = c[0]
    for s in c[1]:
        q = [p, *s[1:]]
        poly = q if s[0] == 'l' else [((1-t)**3*q[0][0]+3*(1-t)**2*t*q[1][0]+3*(1-t)*t*t*q[2][0]+t**3*q[3][0],
                                       (1-t)**3*q[0][1]+3*(1-t)**2*t*q[1][1]+3*(1-t)*t*t*q[2][1]+t**3*q[3][1]) for t in [i/8 for i in range(9)]]
        for (x0, y0), (x1, y1) in zip(poly, poly[1:]): a += x0*y1 - x1*y0
        p = s[-1]
    return a/2

def rev(c):
    p = [c[0]] + [s[-1] for s in c[1]]; out = []
    for i in range(len(c[1])-1, -1, -1):
        s = c[1][i]; out.append(('l', p[i]) if s[0] == 'l' else ('c', s[2], s[1], p[i]))
    return p[-1], out

def tr(c, f): return f(*c[0]), [(s[0], *[f(*q) for q in s[1:]]) for s in c[1]]

class Glyph:
    def __init__(g): g.c = []; g.adv = None; g.anchors = {}
    def add(g, *cs):
        for c in cs: g.c.append(c if area(c) < 0 else rev(c))
        return g
    def cut(g, *cs):
        for c in cs: g.c.append(c if area(c) > 0 else rev(c))
        return g
    def move(g, dx, dy=0): g.c = [tr(c, lambda x, y: (x+dx, y+dy)) for c in g.c]; g.anchors = {k: (x+dx, y+dy) for k, (x, y) in g.anchors.items()}; return g
    def box(g):
        xs, ys = [], []
        for c in g.c:
            p = c[0]
            for s in c[1]:
                q = [p, *s[1:]]
                for i in range(17):
                    t = i/16
                    if s[0] == 'l': X, Y = q[0][0]+(q[1][0]-q[0][0])*t, q[0][1]+(q[1][1]-q[0][1])*t
                    else:
                        b = ((1-t)**3, 3*(1-t)**2*t, 3*(1-t)*t*t, t**3); X = sum(w*z[0] for w, z in zip(b, q)); Y = sum(w*z[1] for w, z in zip(b, q))
                    xs.append(X); ys.append(Y)
                p = s[-1]
        return min(xs), min(ys), max(xs), max(ys)
    def fit(g, l, r):
        x0, _, x1, _ = g.box(); g.move(l - x0); g.adv = x1 - x0 + l + r; return g

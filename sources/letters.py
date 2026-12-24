"""Times Old Roman, the letters. Units are thousandths of an em."""
import math
from draw import Glyph, S, K, path, tr

class Design:
    def __init__(d, t):
        v = d.v = lambda a, b: a + (b-a)*t
        d.t = t
        d.X, d.C, d.A, d.D = v(446, 482), v(700, 690), v(716, 726), v(-222, -212)   # x-height, caps, ascender, descender
        d.o = v(11, 11)                                                            # overshoot
        d.s, d.r = v(72, 78), v(78, 87)                                            # lowercase stem, round
        d.S, d.R = v(80, 90), v(84, 100)                                           # capital stem, round
        d.h = v(40, 27)                                                            # hairline
        d.sh, d.br, d.bw = v(20, 15), v(46, 36), v(.52, .34)                       # serif tip, bracket height, bracket pull
        d.b = v(39, 44)                                                            # ball radius
        d.w = v(1.10, 1.0)                                                         # lowercase width
        d.tilt = v(26, 9)                                                          # stress

    # ---- parts -------------------------------------------------------------
    def stem(d, x, w, y0, y1, foot=(58, 58), head=None):
        "Vertical stem. foot and head are (left, right) serif lengths, 'flag', or None."
        s, b, k = d.sh, d.br, d.bw; n = []
        if foot:
            l, r = foot
            n += [K(x-l, y0), K(x+w+r, y0), K(x+w+r, y0+s, None, 180 - 4), S(x+w, y0+s+b, 90, .62)] if r else [K(x-l, y0), K(x+w, y0)]
        else: n += [K(x, y0), K(x+w, y0)]
        if head in ('flag', 'one'):
            f, dr = (d.v(62, 58), d.v(46, 40)) if head == 'flag' else (d.v(96, 90), d.v(70, 72))
            n += [K(x+w, y1), K(x+w*.72, y1), K(x-f, y1-dr, None, None), K(x-f+3, y1-dr-s, None, 14), S(x, y1-dr-s-b*.72, 270, .62)]
        elif head:
            l, r = head
            n += [S(x+w, y1-s-b, 90, .62), K(x+w+r, y1-s, 4, None), K(x+w+r, y1)] if r else [K(x+w, y1)]
            n += [K(x-l, y1), K(x-l, y1-s, None, 0 - 4 + 4), S(x, y1-s-b, 270, .62)] if l else [K(x, y1)]
        else: n += [K(x+w, y1), K(x, y1)]
        if foot and foot[0]: n += [S(x, y0+s+b, 270, .62), K(x-foot[0], y0+s, 180, None)]
        return path(*n)

    def slab(d, x0, x1, y, up=1):
        "Free-standing hairline serif, for diagonals. up=1 sits on y as a foot; up=-1 hangs from y as a head."
        s = d.sh*1.15*up
        return path(K(x0, y), K(x1, y), K(x1, y+s), K(x0, y+s))

    def dserif(d, L, end, l, r):
        "Bracketed serif on a diagonal limb L = (x0, y0, x1, y1, w), at its bottom (end 0) or top (end 1)."
        x0, y0, x1, y1, w = L; m = (x1-x0)/(y1-y0); y = y1 if end else y0; u = -1 if end else 1
        X = lambda yy: x0 + (yy-y0)*m
        sh, b = d.sh, d.br; a = math.degrees(math.atan2(1, m)); hb = b*.98; small = m*u
        yl, yr = y+u*(sh+hb*(1.12 if m*u > 0 else .66)), y+u*(sh+hb*(.66 if m*u > 0 else 1.12))
        up = 90 if u > 0 else 270; al = up+180 if small < 0 else (a if u < 0 else a+180); ar = up if small > 0 else (a+180 if u < 0 else a)
        return path(K(X(y)-l, y), K(X(y)+w+r, y), K(X(y)+w+r, y+u*sh, None, 180), K(X(yr)+w, yr, ar, None), K(X(yl), yl, None, al), K(X(y)-l, y+u*sh, 180))

    def term(d, x, y, side, b=None):
        "Teardrop terminal nodes. 'L' hangs left under an arch, 'R' right; travel is anticlockwise."
        b = b or d.b
        if side == 'L': return [S(x-b, y, 270), S(x, y-b, 0), S(x+b, y, 90, .5), S(x+b*.70, y+b*.92, 104)]
        if side == 'R': return [S(x-b*.70, y+b*.92, 256), S(x-b, y, 270, .5), S(x, y-b, 0), S(x+b, y, 90)]
        if side == 'l': return [S(x+b*.70, y-b*.92, 76), S(x+b, y, 90, .5), S(x, y+b, 180), S(x-b, y, 270)]

    def ring(d, x0, x1, y0, y1, tv, th, tilt=None, k=.58, ki=.60):
        q = d.tilt if tilt is None else tilt
        cx, cy = (x0+x1)/2, (y0+y1)/2; f = (y1-y0)/500
        out = path(S(cx-q*.35, y1, 0, k), S(x1, cy+q*.5*f, 270, k), S(cx+q*.35, y0, 180, k), S(x0, cy-q*.5*f, 90, k))
        inn = path(S(cx-q, y1-th, 0, ki), S(x1-tv, cy-q*.6*f, 270, ki), S(cx+q, y0+th, 180, ki), S(x0+tv, cy+q*.6*f, 90, ki))
        return out, inn

    def ball(d, x, y, r=None):
        r = r or d.b
        return path(S(x, y+r, 0, .5523), S(x+r, y, 270, .5523), S(x, y-r, 180, .5523), S(x-r, y, 90, .5523))

    def bar(d, x0, x1, y0, y1): return path(K(x0, y0), K(x1, y0), K(x1, y1), K(x0, y1))

    def limb(d, x0, y0, x1, y1, w):
        "Diagonal of horizontal width w from the bottom (x0, y0) to the top (x1, y1); x is the left edge."
        return path(K(x0, y0), K(x0+w, y0), K(x1+w, y1), K(x1, y1))

    def arch(d, xs, x2, w, top, low):
        "Shoulder leaving a stem's right edge xs, and turning down into a leg at x2 of width w."
        o, h = d.o, d.h; span = x2 - xs; th = h + d.v(14, 17)
        return path(K(xs-14, top-d.v(104, 100), None, 60), S(xs+span*.70, top+o, 0, .66), S(x2+w, top-d.v(146, 146), 270, .60), K(x2+w, low), K(x2, low),
                    S(x2, top-d.v(156, 160), 90, .60), S(xs+span*.55, top+o-th, 180, .64), K(xs-14, top-d.v(158, 146), 242))

    def tail(d, xs, w, y, out):
        "Foot of a and t: the stem curls to a point on the right."
        o, h = d.o, d.h
        return path(K(xs, y), K(xs+w, y), S(xs+w, 92, 270, .60), S(xs+w+out*.42, d.v(40, 34), 0, .62), K(xs+w+out, d.v(74, 70), 48), K(xs+w+out+9, d.v(62, 60), None, 222), S(xs+w+out*.12, -o, 180, .60), S(xs, 98, 90, .60))

    # ---- lowercase ---------------------------------------------------------
    def _n(d, top='flag', H=None):
        g = Glyph(); x, s, X = 0, d.s, d.X; x2 = x + s + 176*d.w
        g.add(d.stem(x, s, 0, H or X+6, (54, 52), 'flag'), d.arch(x+s, x2, s, X, X-230), d.stem(x2, s, 0, X-150, (50, 54)))
        return g, x2
    def g_n(d): return d._n()[0].fit(10, 6)
    def g_h(d): return d._n(H=d.A)[0].fit(10, 6)
    def g_m(d):
        g = Glyph(); s, X = d.s, d.X; p = s + 168*d.w
        g.add(d.stem(0, s, 0, X+6, (54, 50), 'flag'), d.arch(s, p, s, X, X-230), d.stem(p, s, 0, X-150, (48, 48)), d.arch(p+s, 2*p, s, X, X-230), d.stem(2*p, s, 0, X-150, (48, 54)))
        return g.fit(10, 6)
    def g_u(d):
        g = Glyph(); s, X = d.s, d.X; x2 = s + 172*d.w; W = x2 + s
        a = tr(d.arch(s, x2, s, X, X-230), lambda x, y: (W-x, X-y))
        g.add(d.stem(0, s, 150, X+6, None, 'flag'), a, d.stem(x2, s, 0, X+6, (0, 60), 'flag')); return g.fit(8, 6)
    def g_i(d):
        g = Glyph(); g.add(d.stem(0, d.s, 0, d.X+6, (54, 54), 'flag')); g.anchors['top'] = (d.s/2-3, d.X)
        g.add(d.ball(d.s/2-3, d.X+d.v(150, 152), d.b*1.08)); return g.fit(10, 8)
    def g_dotlessi(d):
        g = Glyph(); g.add(d.stem(0, d.s, 0, d.X+6, (54, 54), 'flag')); g.anchors['top'] = (d.s/2-3, d.X); return g.fit(10, 8)
    def g_l(d): return Glyph().add(d.stem(0, d.s, 0, d.A, (54, 54), 'flag')).fit(10, 8)
    def hook(d, s, x, D, y):
        "Descending hook of j and J: stem of width s from height y, ball terminal centred on x, lowest point D."
        h, b = d.h, d.b; by = D + h + 12 + b*.92; c = (x*.62)
        return path(K(s, y+20), K(0, y+20), S(0, y, 270, .6), S(c*.92, D+h, 180, .5), *d.term(x, by, 'l'), S(c, D, 0, .62), S(s, y-16, 90, .60))
    def g_j(d):
        g = Glyph(); s, X = d.s, d.X
        g.add(d.stem(0, s, 40, X+6, None, 'flag'), d.hook(s, -106, d.D-d.o, 60))
        g.add(d.ball(s/2-3, X+d.v(150, 152), d.b*1.08)); return g.fit(-46, 26)
    def g_r(d):
        g = Glyph(); s, X, o, h, b = d.s, d.X, d.o, d.h, d.b; bx = s + d.v(140, 126); by = X - d.v(84, 82)
        g.add(d.stem(0, s, 0, X+6, (54, 64), 'flag'))
        g.add(path(K(s-12, X-d.v(214, 210), None, 80), S(s+d.v(80, 74), X+o-h-d.v(8, 14), 0, .60), *d.term(bx, by, 'R'), S(bx-14, X+o, 180, .62), K(s-12, X-d.v(112, 98), 230)))
        return g.fit(10, 2)
    def g_o(d):
        g = Glyph(); a, b = d.ring(0, 398*d.w, -d.o, d.X+d.o, d.r, d.h); return g.add(a).cut(b).fit(32, 32)
    def _cbase(d, W, tipy=122):
        X, o, r, h = d.X, d.o, d.r, d.h; cx = W*.54
        return X, o, r, h, cx
    def g_e(d):
        W = 356*d.w; X, o, r, h, cx = d._cbase(W); yb = X*.585; xr = W - 6
        g = Glyph()
        g.add(path(K(xr, yb-h, None, 90), S(cx-8, X+o, 180, .58), S(0, X*.485, 270, .58), S(cx+16, -o, 0, .58), K(W+6, d.v(108, 116), 56), K(W-8, d.v(122, 126), None, 232), S(cx+46, d.v(52, 46), 180, .60), S(r, X*.52, 90, .60), K(r, yb-h)))
        g.cut(path(K(r+1, yb, None, 88), S(cx-12, X+o-h, 0, .60), K(xr-r*.90, yb, 271)))
        return g.fit(30, 20)
    def g_c(d):
        W = 346*d.w; X, o, r, h, cx = d._cbase(W); b = d.b; bx, by = W-b-8, X-d.v(84, 98)
        g = Glyph()
        g.add(path(S(cx+6, X+o, 180, .58), S(0, X*.485, 270, .58), S(cx+18, -o, 0, .58), K(W+4, d.v(106, 114), 56), K(W-10, d.v(120, 124), None, 232), S(cx+46, d.v(52, 46), 180, .60), S(r, X*.51, 90, .60), S(cx+12, X+o-h, 0, .60), *d.term(bx, by, 'R')))
        return g.fit(30, 18)
    def g_a(d):
        X, o, r, h, b, s = d.X, d.o, d.r, d.h, d.b, d.s; xs = 218*d.w; bx, by = 14+b, X-d.v(92, 108); cx = 142*d.w
        g = Glyph()
        g.add(path(K(xs, 60), K(xs+s, 60), S(xs+s, X-d.v(138, 134), 90, .60), S(cx+12, X+o, 180, .60), *d.term(bx, by, 'L'), S(cx+4, X+o-h-2, 0, .62), S(xs, X-d.v(150, 142), 270, .60)))
        g.add(d.tail(xs, s, 130, d.v(84, 80)))
        yj = X*.585
        g.add(path(K(xs+12, yj+6, None, 199), S(0, d.v(108, 112), 270, .60), S(d.v(100, 98), -o, 0, .60), K(xs+28, 95, 47), K(xs+28, 129, None, 226), S(d.v(130, 126), d.v(46, 42), 180, .60), S(r-3, d.v(122, 130), 90, .60), K(xs+12, yj-h-4, 19)))
        return g.fit(26, 2)
    def _bowl(d, xs, W, y0=None, y1=None):
        "Right-hand bowl for b and p, leaving the stem's right edge at xs."
        X, o, r, h = d.X, d.o, d.r, d.h; y0 = -o if y0 is None else y0; y1 = X+o if y1 is None else y1; cx = xs + W*.50; m = (y0+y1)/2
        out = path(K(xs-16, y1-104, None, 58), S(cx+4, y1, 0, .62), S(xs+W, m+d.tilt*.6, 270, .58), S(cx-10, y0, 180, .60), K(xs-16, y0+52, 140), K(xs-16, y0+104, None, 306), S(cx-24, y0+h+1, 0, .60), S(xs+W-r, m-d.tilt*.6, 90, .58), S(cx-24, y1-h-10, 180, .60), K(xs-16, y1-148, 238))
        return out
    def g_b(d):
        g = Glyph(); s = d.s; W = 284*d.w
        g.add(path(K(0, 14), K(18, -8, None, 40), K(s, 40, 48, None), K(s, d.A), K(s*.72, d.A), K(-58, d.A-40), K(-55, d.A-40-d.sh, None, 14), S(0, d.A-40-d.sh-26, 270, .62)), d._bowl(s, W)); return g.fit(4, 30)
    def g_p(d):
        g = Glyph(); s = d.s; W = 284*d.w
        g.add(d.stem(0, s, d.D, d.X+6, (54, 60), 'flag'), d._bowl(s, W)); return g.fit(8, 30)
    def _lbowl(d, W):
        f = d._bowl(0, W); X = d.X; return tr(f, lambda x, y: (-x, X-y))
    def g_d(d):
        g = Glyph(); s = d.s; W = 284*d.w
        g.add(d._lbowl(W), d.stem(0, s, 0, d.A, (0, 60), 'flag')); return g.fit(30, 6)
    def g_q(d):
        g = Glyph(); s = d.s; W = 284*d.w; X = d.X
        g.add(d._lbowl(W), d.stem(0, s, d.D, X-60, (60, 54)), path(K(0, X-120), K(s, X-120), K(s, X+14), K(s-14, X+14, None, 216), K(0, X-34, 206))); return g.fit(30, 6)
    def g_t(d):
        g = Glyph(); s, X, h = d.s, d.X, d.h; T = X + d.v(118, 132)
        g.add(path(K(0, 90), K(s, 90), K(s, T), K(s-13, T, None, 256), K(-62, X-h+13, 204), K(-62, X-h), K(0, X-h)), d.tail(0, s, 130, d.v(100, 96)), d.bar(20, s+d.v(96, 94), X-h-2, X)); return g.fit(8, 8)
    def g_f(d):
        g = Glyph(); s, X, A, h, b, o = d.s, d.X, d.A, d.h, d.b, d.o; bx = s + d.v(128, 124); by = A - b - 26
        g.add(d.stem(0, s, 0, X, (54, 72)), path(K(0, X-60), K(s, X-60), S(s, A-170, 90, .6), S(s+d.v(76, 66), A+o-h-2, 0, .62), *d.term(bx, by, 'R'), S(s+d.v(64, 60), A+o, 180, .62), S(0, A-d.v(200, 196), 270, .60)), d.bar(-60, s+d.v(98, 96), X-h-2, X)); return g.fit(8, -34)
    def g_s(d):
        X, o, h = d.X, d.o, d.h; W = 288*d.w; cx = W*.49; q = d.r*.86; bk = d.v(112, 124)
        g = Glyph()
        g.add(path(K(W-26, X-bk), K(W-14, X-bk), K(W-18, X+6), K(W-30, X+6, None, 214), S(cx+4, X+o, 180, .58), S(0, X*.752, 270, .74), S(cx-6, X*.468, 333, .62), S(W-q, X*.212, 270, .60), S(cx-4, -o+h, 180, .60), K(16, bk, 104), K(3, bk), K(5, -8), K(18, -8, None, 34), S(cx+4, -o, 0, .58), S(W, X*.250, 90, .74), S(cx+12, X*.552, 153, .62), S(q-2, X*.790, 90, .60), S(cx+10, X+o-h, 0, .60)))
        return g.fit(34, 30)
    def vee(d, g, x0, xb, x1, top, w, h, low=-10, sl=(50, 50), sr=(56, 44), q=15):
        "Thick limb down from x0 to a vertex centred on xb, thin limb up to x1. All edges are horizontal offsets."
        H = top-low; a, b = xb-q/2, xb+q/2; ml, mr = (a-x0)/H, (x1-b)/H               # inward travel per unit of height
        u = (w - q) / (ml + mr) if ml + mr else 0                                        # height where the inner edges cross
        g.add(path(K(x0, top), K(x0+w, top), K(b + mr*u, low+u), K(b, low), K(a, low)))
        g.add(path(K(x1, top), K(x1-h, top), K(a + ml*0 + (b-h-a if b-h > a else 0) + 2, low+ (0 if b-h > a else (a+2-b+h)/mr)), K(a+2, low), K(b, low)))
        if sl: g.add(d.dserif((x0+ml*H, low, x0, top, w), 1, *sl))
        if sr: g.add(d.dserif((x1-h-mr*H, low, x1-h, top, h), 1, *sr))
    def g_v(d):
        g = Glyph(); W = 326*d.w; d.vee(g, 0, W*.525, W, d.X, d.s*1.09, d.h*1.08); return g.fit(4, 4)
    def g_w(d):
        g = Glyph(); p = 224*d.w; s, h = d.s*1.04, d.h*1.08
        d.vee(g, 0, p*.60, p+h+8, d.X, s, h, sl=(50, 46), sr=None); d.vee(g, p, p*1.60, 2*p+36, d.X, s, h, sl=(42, 46), sr=(54, 42)); return g.fit(4, 4)
    def g_y(d):
        g = Glyph(); X, h, D, b = d.X, d.h*1.08, d.D, d.b; W = 326*d.w; xb = W*.56; by = D-d.o+h+12+b*.92
        w = d.s*1.09; m = (W-h-(xb-h*.6))/(X+10); xe = xb-h*.6 - 50*m; ma = (xb-h*.9)/(X+10)
        u = (w-h*1.2)/(ma+m)
        g.add(path(K(0, X), K(w, X), K(xb+h*.4+m*u, u-10), K(xb+h*.4-m*24, -34), K(xb-h*.6-m*24, -34), K(ma*(X+10)-4, -10)), d.dserif((ma*X, 0, 0, X, w), 1, 50, 50))
        B = (xb-h*.6, -10, W-h, X, h); ang = math.degrees(math.atan2(1, m)); g.add(d.dserif(B, 1, 56, 44))
        g.add(path(K(W, X), K(W-h, X), K(xe, -60, None, ang+180), S(xb-104, D-d.o+h, 180, .5), *d.term(xb-152, by, 'l'), S(xb-116, D-d.o, 0, .62), K(xe+h+10, -60, ang)))
        return g.fit(4, 4)
    def g_x(d):
        g = Glyph(); X, s, h = d.X, d.s*1.12, d.h*1.12; W = 306*d.w
        A = (W-s, 0, 0, X, s); B = (4, 0, W-h-18, X, h); g.add(d.limb(*A), d.limb(*B), d.dserif(A, 1, 46, 40), d.dserif(B, 1, 50, 44), d.dserif(B, 0, 46, 52), d.dserif(A, 0, 42, 46)); return g.fit(6, 6)
    def leg(d, g, B, w, fx, ty, l, r):
        "Thick leg of k and K: it starts on the arm B's right-hand edge at height ty and lands with its left edge at fx."
        x0, y0, x1, y1, h = B; m = (x1-x0)/(y1-y0); e = lambda y: x0 + (y-y0)*m + h - 5
        k = (fx - e(ty)) / ty; u = w / (m + k)                                          # the right edge meets the arm u higher
        g.add(path(K(fx, 0), K(fx+w, 0), K(e(ty+u), ty+u), K(e(ty), ty)), d.dserif((fx, 0, e(ty), ty, w), 0, l, r))
    def g_k(d):
        g = Glyph(); X, s, h = d.X, d.s, d.h; jy = X*.36; ex = s + 200*d.w
        g.add(d.stem(0, s, 0, d.A, (54, 48), 'flag'))
        m = (ex-h-s+24)/(X-jy); B = (s-h-8, jy-(h-16)/m, ex-h, X, h+3); g.add(d.limb(*B), d.dserif(B, 1, 58, 46))
        d.leg(g, B, s*1.12, s + d.v(208, 192), jy + (X-jy)*.30, 40, 44); return g.fit(10, 2)
    def g_z(d):
        g = Glyph(); X, h = d.X, d.h+3; W = 312*d.w; w = d.s*1.2; bk = d.v(108, 118)
        g.add(d.limb(0, 0, W-w-6, X, w), path(K(12, X), K(60, X), K(60, X-h, None, 180), K(20, X-bk, 262), K(8, X-bk)), d.bar(40, W-w, X-h, X), d.bar(44, W-40, 0, h), path(K(W-60, 0), K(W+2, 0), K(W+12, bk+8), K(W, bk+8, None, 256), K(W-70, h, 184))); return g.fit(22, 20)
    def g_g(d):
        X, o, h, r, b, D, k = d.X, d.o, d.h, d.r, d.b, d.D, d.w; W = 272*k; y0 = X*.335
        g = Glyph(); a, c = d.ring(22, 22+W, y0, X+o, r*.86, h, d.tilt*.8); g.add(a); g.cut(c)
        ex, ey, e = 22+W+d.v(70, 66), X-d.v(30, 26), b*.86
        g.add(path(K(W-30, X-66, None, 48), S(ex-4, X+o+4, 0, .60), S(ex+e, ey, 270), S(ex, ey-e, 180), S(ex-e*.66, ey-e*.80, 158, .5), K(W, X-104, 230)))
        g.add(path(K(110*k, y0+44, None, 214), S(38*k, y0-54, 270, .60), K(104*k, 2, 318), K(190*k, 20), K(190*k, 78, None, 180), S(88*k, y0-40, 90, .60), K(150*k, y0+22, 40)))
        g.add(path(S(150*k, 78, 0), S(272*k, 74, 357, .5), S(374*k, -48, 270, .58), S(188*k, D-6, 180, .58), S(0, -122, 90, .78), K(112*k, 14, 34)))
        g.cut(path(K(136*k, -2, None, 212), S(60*k, -112, 270, .76), S(198*k, D-6+h+2, 0, .60), S(318*k, -74, 90, .60), S(250*k, -10, 180, .60)))
        return g.fit(22, -2)

    # ---- capitals ----------------------------------------------------------
    def capstem(d, g, x, w=None, l=62, r=62, foot=True, head=True, hr=None):
        g.add(d.stem(x, w or d.S, 0, d.C, (l, r) if foot else None, (l, r if hr is None else hr) if head else None))
    def arm(d, x0, xe, y, u, bk, q=96):
        "Hairline arm with a vertical beak. u=-1 hangs below y, u=1 stands on it."
        h = d.h; return path(K(x0, y), K(xe-5*0, y), K(xe+(0 if u < 0 else 9), y+u*bk), K(xe-11+(0 if u < 0 else 9), y+u*bk, None, 262 if u > 0 else 98), K(xe-q, y+u*h, 180), K(x0, y+u*h))
    def midarm(d, x0, xe, y, bk=60, q=58):
        h = d.h/2; return path(K(x0, y-h), K(xe-q, y-h, None, 0), K(xe-9, y-bk, 278), K(xe, y-bk), K(xe, y+bk), K(xe-9, y+bk, None, 262), K(xe-q, y+h, 180), K(x0, y+h))
    def half(d, xs, xr, y0, y1, tv, cx=None):
        "Right half-bowl with hairline top and bottom, for D, P, R and B."
        h = d.h; cx = xs + (xr-xs)*.40 if cx is None else cx; m = (y0+y1)/2
        return path(K(xs, y1), S(cx, y1, 0, .60), S(xr, m, 270, .58), S(cx, y0, 180, .60), K(xs, y0)), path(K(xs, y1-h), S(cx-4, y1-h, 0, .62), S(xr-tv, m, 270, .60), S(cx-4, y0+h, 180, .62), K(xs, y0+h))
    def g_H(d):
        g = Glyph(); p = d.v(490, 392); d.capstem(g, 0); d.capstem(g, p); g.add(d.bar(20, p+20, d.C*.515, d.C*.515+d.h)); return g.fit(18, 18)
    def g_I(d): g = Glyph(); d.capstem(g, 0, l=66, r=66); return g.fit(18, 18)
    def g_L(d): g = Glyph(); d.capstem(g, 0, r=0, hr=70); W = d.v(340, 400); g.add(d.arm(20, W, 0, 1, d.v(120, 176), 130)); return g.fit(18, 12)
    def g_E(d):
        g = Glyph(); d.capstem(g, 0, r=0); W = d.v(330, 392); C = d.C
        g.add(d.arm(20, W-14, C, -1, d.v(104, 146), 112), d.arm(20, W+4, 0, 1, d.v(118, 166), 126), d.midarm(20, W-d.v(60, 84), C*.525, d.v(52, 70))); return g.fit(18, 16)
    def g_F(d):
        g = Glyph(); d.capstem(g, 0, r=70, hr=0); W = d.v(326, 376); C = d.C
        g.add(d.arm(20, W, C, -1, d.v(104, 152), 116), d.midarm(20, W-d.v(60, 76), C*.505, d.v(52, 70))); return g.fit(18, 8)
    def g_T(d):
        g = Glyph(); W = d.v(500, 476); x = W/2-d.S/2; C = d.C; d.capstem(g, x, l=70, r=70, head=False); a = d.arm(W/2-10, W, C, -1, d.v(108, 156), 122); g.add(a, tr(a, lambda x, y: (W-x, y)), d.bar(W/2-60, W/2+60, C-d.h, C)); return g.fit(14, 14)
    def g_O(d): g = Glyph(); W = d.v(660, 524); a, b = d.ring(0, W, -d.o-1, d.C+d.o+1, d.R, d.h, d.tilt*1.2, .575, .59); return g.add(a).cut(b).fit(36, 36)
    def g_Q(d):
        g = d.g_O(); C = d.C; W = d.v(660, 524); g.move(-36); cx = W*.5
        g.add(path(K(cx-58, -4), K(cx+42, 6, None, 300), K(cx+d.v(360, 286), -d.v(128, 148), 12), K(cx+d.v(362, 288), -d.v(144, 161), None, 196), S(cx+d.v(236, 184), -d.v(176, 188), 180, .6), K(cx-58, -4, 112))); x = g.adv; g.move(36); g.adv = x; return g
    def _crest(d, W, up=True):
        "The C shape: a crescent with an upper beak and a lower tip."
        C, o, R, h = d.C, d.o+1, d.R, d.h; cx = W*.55; bk = d.v(140, 196)
        return [S(cx, C+o, 180, .575), S(0, C*.49, 270, .575), S(cx+12, -o, 0, .575)], [S(cx+34, h-o+4, 180, .60), S(R, C*.505, 90, .59), S(cx+14, C+o-h, 0, .60)], cx, bk
    def g_C(d):
        g = Glyph(); W = d.v(590, 486); C = d.C; a, b, cx, bk = d._crest(W)
        g.add(path(*a, K(W+4, d.v(122, 138), 58), K(W-9, d.v(134, 148), None, 236), *b, K(W-26, C-bk, 284), K(W-14, C-bk), K(W-18, C+9), K(W-30, C+9, None, 226))); return g.fit(36, 22)
    def g_G(d):
        g = Glyph(); W = d.v(640, 540); C, h, S_ = d.C, d.h, d.S; a, b, cx, bk = d._crest(W-24); x = W-S_-14; top = d.v(290, 296)
        g.add(path(*a, K(x+S_, d.v(88, 92), 46), K(x+S_, top-20), K(x, top-20), K(x, d.v(120, 116), None, 238), *b, K(W-56, C-bk, 284), K(W-44, C-bk), K(W-48, C+9), K(W-60, C+9, None, 226)))
        g.add(d.stem(x, S_, 120, top, None, (74, 52))); return g.fit(36, 10)
    def g_D(d):
        g = Glyph(); W = d.v(610, 510); d.capstem(g, 0, r=0); a, b = d.half(d.S, W, 0, d.C, d.R, W*.46); return g.add(a).cut(b) and g.fit(18, 36)
    def g_P(d):
        g = Glyph(); W = d.v(384, 398); d.capstem(g, 0, r=66, hr=0); a, b = d.half(d.S, W, d.C*d.v(.42, .455), d.C, d.R*.96); return g.add(a).cut(b) and g.fit(18, 22)
    def g_B(d):
        g = Glyph(); W = d.v(388, 412); m = d.C*.525; d.capstem(g, 0, r=0)
        a, b = d.half(d.S, W-d.v(52, 34), m-d.h/2, d.C, d.R*.90); c, e = d.half(d.S, W, 0, m+d.h/2, d.R*.98); return g.add(a, c).cut(b, e) and g.fit(18, 28)
    def g_R(d):
        g = Glyph(); W = d.v(384, 398); d.capstem(g, 0, r=60, hr=0); y = d.C*d.v(.43, .47); a, b = d.half(d.S, W, y, d.C, d.R*.94); g.add(a).cut(b)
        x = d.v(196, 196); s = d.S*1.08; e = d.v(520, 486)
        g.add(path(K(x-8, y+d.h*.6), K(x+d.v(96, 92), y+d.h*.8, None, 316), S(e-26, d.sh+3, 356, .52), K(e, d.sh+2), K(e, 0), K(e-d.v(96, 84), 0, None, 178), K(x-8, y+d.h*.6, 128))); return g.fit(18, -14)
    def g_J(d):
        g = Glyph(); s, C = d.S, d.C; D = d.v(-150, -14)
        g.add(d.stem(0, s, D+190, C, None, (66, 62)), d.hook(s, -112, D, D+200)); return g.fit(16, 16)
    def g_U(d):
        g = Glyph(); C, S_, h, o = d.C, d.S, d.h, d.o; p = d.v(470, 400); y = d.v(230, 226)
        g.add(d.stem(0, S_, y-20, C, None, (62, 62)), d.stem(p, h*1.25, y-20, C, None, (62, 56)))
        g.add(path(K(0, y+20), S(0, y, 270), S(p*.53, -o-1, 0, .60), S(p+h*1.25, y, 90, .60), K(p+h*1.25, y+20), K(p, y+20), S(p, y+4, 270), S(p*.60, h+8, 180, .60), S(S_, y+8, 90, .60), K(S_, y+20))); return g.fit(16, 14)
    def g_V(d): g = Glyph(); W = d.v(560, 474); d.vee(g, 0, W*.53, W, d.C, d.S*1.12, d.h*1.2, -11, (56, 56), (64, 50), 17); return g.fit(4, 4)
    def g_W(d):
        g = Glyph(); p = d.v(388, 318); s, h = d.S*1.08, d.h*1.2
        d.vee(g, 0, p*.62, p+h+10, d.C, s, h, -11, (56, 50), None, 17); d.vee(g, p, p*1.62, 2*p+50, d.C, s, h, -11, (44, 50), (62, 48), 17); return g.fit(4, 4)
    def g_A(d):
        g = Glyph(); C, h, s = d.C, d.h*1.2, d.S*1.12; W = d.v(560, 492); T = C + d.v(12, 14); ax = W*.455
        q = 18; A = (0, 0, ax-q/2, T, h); r = (W-ax-q/2)/T; ml = (ax-q/2)/T; B = (W-s, 0, W-s-r*T, T, s); u = (s-q)/(ml+r)
        g.add(path(K(0, 0), K(h, 0), K(ax-q/2+h-ml*0 if h < q else ax+q/2, T if h < q else T-(h-q)/(ml+r)), K(ax+q/2, T), K(ax-q/2, T)), path(K(W-s, 0), K(W, 0), K(ax+q/2, T), K(ax-q/2, T), K(ax-q/2-ml*u, T-u))); y = C*d.v(.36, .315)
        g.add(d.bar(A[0]+(A[2]-A[0])*y/T+h*.5, B[0]+(B[2]-B[0])*y/T+s*.5, y, y+d.h), d.dserif(A, 0, 56, 60), d.dserif(B, 0, 58, 54)); return g.fit(4, 4)
    def g_X(d):
        g = Glyph(); C, s, h = d.C, d.S*1.14, d.h*1.25; W = d.v(520, 446)
        A = (W-s, 0, 0, C, s); B = (6, 0, W-h-22, C, h); g.add(d.limb(*A), d.limb(*B), d.dserif(A, 1, 54, 50), d.dserif(B, 1, 58, 52), d.dserif(B, 0, 52, 58), d.dserif(A, 0, 50, 54)); return g.fit(8, 8)
    def g_Y(d):
        g = Glyph(); C, s, h = d.C, d.S, d.h*1.2; W = d.v(510, 456); x = W*.51-s/2; y = C*.42
        A = (x, y, 0, C, s*1.10); B = (x+s-h, y, W-h, C, h); q = (W-h-1.1*s)/(W-s); px, py = 1.1*s+x*q, C-q*(C-y)     # the crotch
        g.add(path(K(0, C), K(s*1.1, C), K(px, py), K(px, y-30), K(x, y-30), K(x, y)), path(K(W, C), K(W-h, C), K(px, py), K(px, y-30), K(x+s, y-30), K(x+s, y)))
        g.add(d.dserif(A, 1, 54, 54), d.dserif(B, 1, 60, 50), d.stem(x, s, 0, y+2, (66, 66), None)); return g.fit(4, 4)
    def g_K(d):
        g = Glyph(); C, s, h = d.C, d.S, d.h*1.15; d.capstem(g, 0, r=58); jy = C*.40; ex = d.v(440, 416)
        m = (ex-h-s+26)/(C-jy); B = (s-h-8, jy-(h-18)/m, ex-h, C, h); g.add(d.limb(*B), d.dserif(B, 1, 62, 52)); d.leg(g, B, s*1.12, d.v(420, 372), jy + (C-jy)*.22, 46, 50); return g.fit(18, 0)
    def g_N(d):
        g = Glyph(); C, S_, h = d.C, d.S, d.h*1.25; p = d.v(500, 428)
        g.add(d.stem(0, h, 0, C, (60, 60), (0, 0)), d.stem(p, h, 90, C, None, (64, 60)), path(K(p+h, -10), K(p+h-14, -10), K(4, C-d.sh-d.br), K(0, C-d.sh-d.br, None, 90), K(-66, C-d.sh, 180), K(-66, C), K(S_*.72, C), K(p+4, d.v(150, 164)), K(p+h, 90))); return g.fit(18, 16)
    def g_M(d):
        g = Glyph(); C, S_, h = d.C, d.S, d.h*1.2; p = d.v(640, 560); q = d.v(46, 14); vx = p*.485
        A = (0, 0, q, C, h); B = (p, 0, p-q, C, S_); g.add(d.limb(*A), d.limb(*B), d.dserif(A, 0, 58, 58), d.dserif(B, 0, 58, 60))
        g.add(path(K(q-62, C), K(q+S_*.92, C), K(vx+16, 118), K(p-q-1, C), K(p-q+S_+58, C), K(p-q+S_+58, C-d.sh, None, 180), K(p-q+S_-2, C-d.sh-34, 262), K(p-q+q*90/C+3, C-86), K(vx+5, -4), K(vx-7, -4), K(q+h*.4, C-70), K(q, C-d.sh-30, None, 98), K(q-62, C-d.sh, 180))); return g.fit(16, 16)
    def g_S(d):
        C, o, h = d.C, d.o+1, d.h; W = d.v(376, 386); cx = W*.49; q = d.R*.90; bk = d.v(140, 186); g = Glyph()
        g.add(path(K(W-34, C-bk), K(W-21, C-bk), K(W-25, C+10), K(W-38, C+10, None, 218), S(cx+2, C+o, 180, .58), S(0, C*.758, 270, .74), S(cx-8, C*.466, 331, .62), S(W-q, C*.212, 270, .60), S(cx-6, h-o, 180, .60), K(20, bk+8, 102), K(6, bk+8), K(8, -10), K(22, -10, None, 36), S(cx+4, -o, 0, .58), S(W, C*.250, 90, .74), S(cx+14, C*.554, 151, .62), S(q-4, C*.794, 90, .60), S(cx+8, C+o-h, 0, .60))); return g.fit(36, 32)
    def g_Z(d):
        g = Glyph(); C, h = d.C, d.h+2; W = d.v(470, 420); w = d.S*1.25; bk = d.v(110, 160)
        g.add(d.limb(0, 0, W-w-4, C, w), path(K(16, C), K(100, C), K(100, C-h, None, 180), K(26, C-bk, 262), K(14, C-bk)), d.bar(60, W-w, C-h, C), d.bar(44, W-60, 0, h), d.arm(W-140, W+4, 0, 1, bk+8, 110)); return g.fit(24, 18)

    # ---- figures -----------------------------------------------------------
    def g_zero(d): g = Glyph(); a, b = d.ring(0, d.v(430, 388), -d.o, d.C*.965+d.o, d.R*.88, d.h, 6); return g.add(a).cut(b).fit(32, 32)
    def g_one(d): return Glyph().add(d.stem(0, d.S*.92, 0, d.C*.965+8, (84, 84), 'one')).fit(54, 40)
    def g_two(d):
        g = Glyph(); T, o, h, b, R = d.C*.965, d.o, d.h, d.b*.98, d.R*.90; W = d.v(400, 384); cx = W*.49; bx, by = 22+b, T-d.v(150, 160)
        g.add(path(S(cx, T+o, 180, .60), *d.term(bx, by, 'L'), S(cx-12, T+o-h-4, 0, .60), S(W-26-R, T*.735, 270, .58), K(0, 14, 226), K(0, 0), K(80, 30), S(W-24, T*.745, 90, .62)))
        g.add(d.bar(0, W-60, 0, d.v(60, 58)), path(K(W-130, 0), K(W-6, 0), K(W+8, d.v(130, 150)), K(W-5, d.v(130, 150), None, 256), K(W-90, d.v(60, 58), 184), K(W-130, d.v(60, 58)))); return g.fit(26, 22)
    def g_three(d):
        g = Glyph(); T, o, h, b, R = d.C*.965, d.o, d.h, d.b*.96, d.R*.90; W = d.v(380, 368); cx = W*.47; by = T-d.v(132, 142); m = T*.535
        g.add(path(S(cx, T+o, 180, .60), *d.term(30+b, by, 'L'), S(cx-10, T+o-h-4, 0, .60), S(W-30-R, T*.765, 270, .60), S(cx-24, m-h*.2, 180, .60), K(cx-60, m-h*.2), K(cx-60, m-h*1.1), S(cx-14, m-h*1.1, 0, .60), S(W-R, T*.262, 270, .60), S(cx-16, h-o+2, 180, .60), S(b*2.0, d.v(100, 104), 110, .5), S(b, d.v(142, 150), 180), S(0, d.v(142, 150)-b, 270), S(cx-6, -o, 0, .60), S(W, T*.275, 90, .60), K(cx+52, m+2, 160, 14), S(W-28, T*.775, 90, .60))); return g.fit(28, 28)
    def g_four(d):
        g = Glyph(); T, h = d.C*.965, d.h*1.15; s = d.S*.90; x = d.v(262, 244); y = d.v(172, 164); W = x+s+d.v(94, 90); hb = h*1.5; hw = h*1.45
        m = (x+s-12)/(T-y-12); e = lambda q: m*(q-y-12)+hw
        g.add(d.stem(x, s, 0, T, (62, 62), None), d.bar(0, W, y, y+hb), path(K(0, y), K(0, y+12), K(x+s-12, T), K(x+s, T), K(x+s, T-(hw-12)/m), K(e(y), y))); return g.fit(18, 14)
    def g_five(d):
        g = Glyph(); T, o, h, b, R = d.C*.965, d.o, d.h, d.b*.96, d.R*.90; W = d.v(374, 362); cx = W*.45; top = T*.625; f = d.v(64, 62)
        g.add(path(K(58, T), K(W-4, T), K(W-24, T-f), K(76, T-f), K(62, top-52), S(cx+6, top+2, 0, .6), S(W, T*.310, 270, .60), S(cx-8, -o, 180, .60), S(0, d.v(142, 150)-b, 90), S(b, d.v(142, 150), 0), S(b*2, d.v(100, 104), 290, .5), S(cx-18, h-o+2, 0, .60), S(W-R, T*.295, 90, .60), S(cx-16, top-h-10, 180, .60), K(46, top-86, 214), K(34, top-80))); return g.fit(30, 28)
    def _six(d):
        g = Glyph(); T, o, h, R = d.C*.965, d.o, d.h, d.R*.90; W = d.v(408, 378); m = T*.60; cx = W*.52
        g.add(path(K(W-32, T+8, 16), K(W-26, T-d.v(20, 13), None, 197), S(R+2, T*.38, 270, .60), S(cx-2, h-o, 0, .60), S(W-R, T*.300, 90, .60), S(cx+4, m-h-12, 180, .60), K(R-8, m-86, 212), K(R-6, m-54, None, 34), S(cx+22, m+2, 0, .60), S(W, T*.312, 270, .60), S(cx, -o, 180, .60), S(0, T*.36, 90, .60))); return g, W, T
    def g_six(d): return d._six()[0].fit(32, 28)
    def g_nine(d): g, W, T = d._six(); g.c = [tr(c, lambda x, y: (W-x, T-y)) for c in g.c]; return g.fit(28, 32)
    def g_seven(d):
        g = Glyph(); T, h = d.C*.965, d.h; W = d.v(392, 366); f = d.v(60, 60)
        g.add(path(K(14, T), K(W, T), K(W, T-20), K(d.v(192, 182), -4, 263), K(d.v(102, 90), -4, None, 82), K(W-76, T-f, 56), K(70, T-f, None, 180), K(14, T-d.v(150, 168), 256), K(0, T-d.v(150, 168)))); return g.fit(24, 10)
    def g_eight(d):
        g = Glyph(); T, o, h, R = d.C*.965, d.o, d.h, d.R; W = d.v(400, 374); m = T*.53
        a, b = d.ring(24, W-22, m-h*.8, T+o, R*.74, h, 20); c, e = d.ring(0, W, -o, m+h*.8, R*.84, h, 26); return g.add(a, c).cut(b, e) and g.fit(28, 28)

    # ---- punctuation -------------------------------------------------------
    def g_period(d): return Glyph().add(d.ball(0, d.b*1.08-d.o, d.b*1.08)).fit(48, 48)
    def _comma(d, x, y): b = d.b*1.05; return path(S(x-b, y, 90), S(x, y+b, 0), S(x+b, y-b*.12, 270, .56), K(x-b*.62, y-b*3.1, 224), K(x-b*.86, y-b*2.86, None, 46), S(x+b*.36, y-b*1.02, 84, .5), S(x-b*.02, y-b, 180, .5))
    def g_comma(d): return Glyph().add(d._comma(0, d.b*1.05-d.o)).fit(48, 44)
    def g_colon(d): r = d.b*1.08; return Glyph().add(d.ball(0, r-d.o, r), d.ball(0, d.X-r+d.o, r)).fit(52, 52)
    def g_semicolon(d): r = d.b*1.08; return Glyph().add(d._comma(0, d.b*1.05-d.o), d.ball(0, d.X-r+d.o, r)).fit(52, 48)
    def _drop(d, x, y0, y1): b = d.b*1.02; return path(S(x-b, y1-b, 90), S(x, y1, 0), S(x+b, y1-b, 270, .4), K(x+8, y0, 266), K(x-8, y0, None, 94))
    def g_exclam(d): r = d.b*1.08; return Glyph().add(d.ball(0, r-d.o, r), d._drop(0, 186, d.C+d.o)).fit(66, 62)
    def g_question(d):
        g = Glyph(); T, o, h, b, R = d.C, d.o, d.h, d.b*.98, d.R*.88; W = d.v(330, 312); cx = W*.47; r = d.b*1.08; e = cx+12
        g.add(path(S(cx, T+o, 180, .60), *d.term(b, T-d.v(142, 152), 'L'), S(cx-10, T+o-h-4, 0, .60), S(W-R, T*.755, 270, .60), K(e-9, 186, 268), K(e+9, 186, None, 84), S(W, T*.765, 90, .66)), d.ball(e, r-o, r)); return g.fit(36, 34)
    def g_quotesingle(d): return Glyph().add(d._drop(0, d.C*.62, d.C+d.o)).fit(44, 44)
    def g_quotedbl(d): p = d.b*2.9; return Glyph().add(d._drop(0, d.C*.62, d.C+d.o), d._drop(p, d.C*.62, d.C+d.o)).fit(44, 44)
    def g_quoteright(d): return Glyph().add(d._comma(0, d.C-d.b)).fit(34, 34)
    def g_quoteleft(d): b = d.C-d.b; c = d._comma(0, 0); return Glyph().add(tr(c, lambda x, y: (-x, b-d.b*2.05-y))).fit(34, 34)
    def g_quotedblright(d): p = d.b*3; return Glyph().add(d._comma(0, d.C-d.b), d._comma(p, d.C-d.b)).fit(34, 34)
    def g_quotedblleft(d): p = d.b*3; b = d.C-d.b; f = lambda q: tr(d._comma(0, 0), lambda x, y: (q-x, b-d.b*2.05-y)); return Glyph().add(f(0), f(p)).fit(34, 34)
    def g_hyphen(d): y = d.X*.46; return Glyph().add(d.bar(0, 196, y, y+d.v(48, 42))).fit(34, 34)
    def g_endash(d): y = d.X*.47; return Glyph().add(d.bar(0, 470, y, y+d.v(40, 32))).fit(16, 16)
    def g_emdash(d): y = d.X*.47; return Glyph().add(d.bar(0, 900, y, y+d.v(40, 32))).fit(16, 16)
    def g_underscore(d): return Glyph().add(d.bar(0, 500, -120, -120+d.h)).fit(0, 0)
    def _paren(d): T, B = d.A+14, d.D+24; m = (T+B)/2; w = d.v(150, 156); return path(K(w, T), K(w+8, T-8, None, 226), S(d.s*.92, m, 270, .60), K(w+8, B+8, 314), K(w, B, None, 140), S(0, m, 90, .60))
    def g_parenleft(d): return Glyph().add(d._paren()).fit(48, 16)
    def g_parenright(d): return Glyph().add(tr(d._paren(), lambda x, y: (-x, y))).fit(16, 48)
    def _brack(d): T, B, s, h = d.A+10, d.D+30, d.s*.72, d.h*1.1; return [d.bar(0, s, B, T), d.bar(0, 140, T-h, T), d.bar(0, 140, B, B+h)]
    def g_bracketleft(d): return Glyph().add(*d._brack()).fit(66, 18)
    def g_bracketright(d): return Glyph().add(*[tr(c, lambda x, y: (-x, y)) for c in d._brack()]).fit(18, 66)
    def g_slash(d): return Glyph().add(d.limb(0, -30, 270, d.A, d.h*1.5)).fit(6, 6)
    def g_bar(d): return Glyph().add(d.bar(0, d.h*1.4, d.D, d.A)).fit(80, 80)
    def g_plus(d): h = d.v(44, 38); return Glyph().add(d.bar(0, 420, 312-h/2, 312+h/2), d.bar(210-h/2, 210+h/2, 102, 522)).fit(40, 40)
    def g_minus(d): h = d.v(44, 38); return Glyph().add(d.bar(0, 420, 312-h/2, 312+h/2)).fit(40, 40)
    def g_equal(d): h = d.v(44, 38); return Glyph().add(d.bar(0, 420, 220-h/2, 220+h/2), d.bar(0, 420, 404-h/2, 404+h/2)).fit(40, 40)
    def _chev(d): h = d.v(54, 46); return path(K(0, 312-14), K(420, 112), K(420, 112+h), K(74, 312), K(420, 512-h), K(420, 512), K(0, 312+14))
    def g_less(d): return Glyph().add(d._chev()).fit(40, 40)
    def g_greater(d): return Glyph().add(tr(d._chev(), lambda x, y: (-x, y))).fit(40, 40)
    def g_asterisk(d):
        g = Glyph(); cy = d.C-130
        for i in range(5):
            a = math.radians(90+72*i); c, s = math.cos(a), math.sin(a); f = lambda x, y: (x*c-y*s, cy+x*s+y*c)
            g.add(tr(path(K(-6, -7), S(96, -26, 0, .5), S(126, 0, 90), S(96, 26, 180, .5), K(-6, 7)), f))
        return g.fit(34, 34)
    def g_ampersand(d):
        "Et: a round E whose last stroke rises into a t."
        g = Glyph(); C, o, h, b, R = d.C, d.o, d.h, d.b, d.R*.94; cx = d.v(206, 200); q = d.v(476, 452); m = C*.535
        g.add(path(S(cx+14, C+o, 180, .60), S(28, C*.765, 270, .60), K(cx-52, m, 334, 204), S(0, C*.265, 270, .60), S(cx+18, -o, 0, .60), S(q, C*.34, 90, .60), K(q, C*.66), K(q-h*1.1, C*.60), S(q-h*1.1, C*.33, 270, .60), S(cx+44, d.v(58, 50), 180, .60), S(R, C*.275, 90, .60), S(cx+34, m-h*.5, 0, .60), K(cx+84, m-h*.5), K(cx+84, m+h*.5), S(cx+30, m+h*.5, 180, .60), S(28+R*.88, C*.77, 90, .60), S(cx+18, C+o-h-3, 0, .60), *d.term(cx+d.v(140, 132), C-d.v(116, 126), 'R')))
        g.add(d.bar(q-d.v(96, 92), q+d.v(92, 88), C*.44, C*.44+h)); return g.fit(30, 18)
    def g_at(d):
        g = Glyph(); h = d.h; w = 44
        g.add(path(K(572, -58, None, 210), S(350, -130+h, 180, .58), S(w, 235, 90, .58), S(350, 600-h, 0, .58), S(700-h-6, 270, 270, .58), S(556, 92+h, 180, .60), S(474, 176, 95, .5), K(438, 176), S(546, 92, 0, .60), S(700, 270, 90, .58), S(350, 600, 180, .58), S(0, 235, 270, .58), S(350, -130, 0, .58), K(584, -76, 31)))
        a, b = d.ring(178, 448, 86, 424, 58, h, 14); g.add(a).cut(b); g.add(path(K(408, 210), K(424, 150), K(456, 132), K(476, 172), K(488, 436), K(442, 424))); return g.fit(36, 36)
    def g_percent(d):
        g = Glyph(); T = d.C*.965
        for x, y in ((0, T-330), (430, 0)): a, b = d.ring(x, x+236, y-6, y+336, 56, d.h, 6); g.add(a).cut(b)
        g.add(d.limb(130, -10, 500, T+10, d.h*1.3)); return g.fit(30, 30)
    def g_numbersign(d): h = d.h*1.35; return Glyph().add(d.limb(90, 0, 200, d.C*.96, h), d.limb(260, 0, 370, d.C*.96, h), d.bar(0, 470, 210, 210+h), d.bar(30, 500, 430, 430+h)).fit(20, 20)
    def g_dollar(d): g = d.g_S(); x0, _, x1, _ = g.box(); m = (x0+x1)/2; a = g.adv; g.add(d.bar(m-d.h*.6, m+d.h*.6, -90, d.C+90)); g.adv = a; return g
    def g_asciitilde(d): return Glyph().add(tr(d._tilde(), lambda x, y: (x*1.5, y*1.4+290))).fit(40, 40)
    def g_asciicircum(d): return Glyph().add(tr(d._circ(), lambda x, y: (x*1.4, y*1.4+420))).fit(40, 40)
    def g_grave(d): return Glyph().add(tr(d._acute(), lambda x, y: (-x, y+d.X))).fit(60, 60)
    def g_backslash(d): return Glyph().add(d.limb(270, -30, 0, d.A, d.h*1.5)).fit(6, 6)
    def _brace(d): T, B, m, h, s = d.A+10, d.D+30, (d.A+d.D+40)/2, d.h, d.s*.7; return path(K(190, T), K(190, T-h, None, 180), S(74+s, T-120, 270, .6), S(74+s, m+110, 270), K(20, m, 200, 340), S(74+s, m-110, 270), S(74+s, B+120, 270), K(190, B+h, 0), K(190, B, None, 180), S(74, B+130, 90, .6), S(74, m-110, 90), K(0, m-6, 160), K(0, m+6, None, 20), S(74, m+110, 90), S(74, T-130, 90, .6))
    def g_braceleft(d): return Glyph().add(d._brace()).fit(40, 20)
    def g_braceright(d): return Glyph().add(tr(d._brace(), lambda x, y: (-x, y))).fit(20, 40)

    def g_ae(d):
        "The a gives up its tail; its bowl runs into the back of the e."
        g = d.g_a(); xs = 26 + 218*d.w; e = d.g_e(); g.c = [c for i, c in enumerate(g.c) if i != 1]; g.c[0] = tr(g.c[0], lambda x, y: (x, 95 if y == 60 else y))                  # the stem stops where the bowl meets it
        e.move(xs - 30 - d.v(2, 6)); g.c += e.c; X = d.X
        g.add(path(K(xs+4, X*.30), K(xs+d.s, X*.30), K(xs+d.s, X*.72), K(xs+4, X*.72)))
        return g.fit(26, 20)
    def g_oe(d):
        g = d.g_o(); e = d.g_e(); e.move(g.adv-32-30-d.r*.72); g.c += e.c; return g.fit(32, 20)
    def g_oslash(d): g = d.g_o(); a = g.adv; m = a/2; g.add(d.limb(m-190*d.w*.9, -42, m+190*d.w*.9-d.h, d.X+42, d.h*1.2)); g.adv = a; return g
    def g_Oslash(d): g = d.g_O(); a = g.adv; m = a/2; g.add(d.limb(m-d.v(290, 226), -44, m+d.v(290, 226)-d.h, d.C+44, d.h*1.3)); g.adv = a; return g
    def g_AE(d):
        g = Glyph(); C, h, s = d.C, d.h*1.2, d.S; x = d.v(330, 268); W = x + d.v(330, 380); y = C*d.v(.36, .315); top = x+s*.4; A = (0, 0, top-h, C, h)
        g.add(d.limb(*A), d.dserif(A, 0, 56, 60), d.bar(x, x+s, 0, C), d.bar(top-h-60, x+10, C-d.sh, C), d.bar(A[2]*y/C+h*.5, x+10, y, y+d.h), d.bar(x-60, x+10, 0, d.sh))
        g.add(d.arm(x+20, W-14, C, -1, d.v(104, 146), 112), d.arm(x+20, W+4, 0, 1, d.v(118, 166), 126), d.midarm(x+20, W-d.v(60, 84), C*.525, d.v(52, 70))); return g.fit(4, 16)
    def g_OE(d):
        g = Glyph(); C, s = d.C, d.S; x = d.v(312, 278); W = x + d.v(330, 372)
        a, b = d.half(0, x+20, 0, C, d.R, x*.46); f = lambda q, y: (x+s-q, y); g.add(tr(a, f)).cut(tr(b, f)); g.add(d.bar(x, x+s, 0, C))
        g.add(d.arm(x+20, W-14, C, -1, d.v(104, 146), 112), d.arm(x+20, W+4, 0, 1, d.v(118, 166), 126), d.midarm(x+20, W-d.v(60, 84), C*.525, d.v(52, 70))); return g.fit(36, 16)
    def g_germandbls(d):
        g = Glyph(); s, X, A, h, o = d.s, d.X, d.A, d.h, d.o; W = d.v(340, 318); m = A*.545; R = d.R*.86
        g.add(d.stem(0, s, 0, X, (54, 48)), d.bar(-60, 20, X-h-2, X))
        g.add(path(K(0, X-60), K(s, X-60), S(s, A-170, 90, .6), S(s+92, A+o-h, 0, .60), S(W-40-R*.8, A*.80, 270, .60), K(s+70, m+6, 214), K(s+70, m-26), S(W-R, A*.255, 285, .60), S(s+112, h-o+2, 180, .60), K(s+62, 46, 160), K(s+54, 8, None, 340), S(s+122, -o, 0, .60), S(W, A*.275, 90, .62), K(s+150, m+8, 140, 32), S(W-34, A*.80, 90, .60), S(s+96, A+o, 180, .60), S(0, A-200, 270, .60))); return g.fit(8, 28)
    def g_periodcentered(d): return Glyph().add(d.ball(0, d.X*.5, d.b)).fit(56, 56)
    def g_interpunct(d):
        "The Roman word divider: a small triangle at mid height."
        b = d.v(58, 50); y = d.C*.5; return Glyph().add(path(K(-b, y+b*.8), K(b, y+b*.8), K(0, y-b*.95))).fit(96, 96)
    def g_bullet(d): return Glyph().add(d.ball(0, d.X*.58, d.b*2)).fit(50, 50)
    def g_ellipsis(d): r = d.b*1.08; return Glyph().add(*[d.ball(i*260, r-d.o, r) for i in range(3)]).fit(60, 60)
    def _guil(d, x): h = d.h; y = d.X*.47; q = d.v(134, 146); return path(K(x, y+6), K(x+118, y+q), K(x+130, y+q-10), K(x+58, y), K(x+130, y-q+10), K(x+118, y-q), K(x, y-6))
    def g_guilsinglleft(d): return Glyph().add(d._guil(0)).fit(40, 40)
    def g_guillemotleft(d): return Glyph().add(d._guil(0), d._guil(134)).fit(40, 40)
    def g_guilsinglright(d): return Glyph().add(tr(d._guil(0), lambda x, y: (-x, y))).fit(40, 40)
    def g_guillemotright(d): return Glyph().add(*[tr(d._guil(x), lambda x, y: (-x, y)) for x in (0, 134)]).fit(40, 40)
    def _flip(d, g, top): a = g.adv; g.c = [tr(c, lambda x, y: (a-x, top-y)) for c in g.c]; return g
    def g_exclamdown(d): return d._flip(d.g_exclam(), d.X)
    def g_questiondown(d): return d._flip(d.g_question(), d.X)
    def g_multiply(d): g = d.g_plus(); a = math.sqrt(.5)*.86; c = g.adv/2; g.c = [tr(q, lambda x, y: (c+((x-c)-(y-312))*a, 312+((x-c)+(y-312))*a)) for q in g.c]; return g
    def g_divide(d): h = d.v(44, 38); return Glyph().add(d.bar(0, 420, 312-h/2, 312+h/2), d.ball(210, 480, d.b), d.ball(210, 144, d.b)).fit(40, 40)
    def g_degree(d): a, b = d.ring(0, 210, d.C-205, d.C+5, d.h*1.2, d.h*1.2, 0); return Glyph().add(a).cut(b).fit(34, 34)
    def g_dagger(d): x = d.s*.62; return Glyph().add(path(K(-x, d.C), K(x, d.C), K(d.h*.4, d.C-240), K(d.h*.4, -90), K(-d.h*.4, -90), K(-d.h*.4, d.C-240)), path(K(-150, d.C*.70), K(-150, d.C*.70-46), K(0, d.C*.70-28), K(150, d.C*.70-46), K(150, d.C*.70), K(0, d.C*.70-18))).fit(40, 40)
    def g_Euro(d): g = d.g_C(); a = g.adv; h = d.h*1.1; g.add(d.bar(2, 330, d.C*.54, d.C*.54+h), d.bar(2, 306, d.C*.41, d.C*.41+h)); g.adv = a; return g
    def g_sterling(d):
        g = Glyph(); T, o, h, b, s = d.C*.965, d.o, d.h, d.b, d.S*.9; x = 100; W = d.v(400, 386)
        g.add(path(K(x, 6), K(x+s, 6), S(x+s, T*.70, 90, .6), S(x+s+92, T+o-h-3, 0, .60), *d.term(W-b-8, T-d.v(118, 128), 'R'), S(x+s+78, T+o, 180, .60), S(x, T*.68, 270, .60)), d.bar(20, x+s+130, T*.46, T*.46+h*1.1), d.arm(0, W+8, 0, 1, d.v(118, 150), 120)); return g.fit(26, 18)
    def g_copyright(d):
        g = Glyph(); a, b = d.ring(0, 700, -10, 690, d.h*1.15, d.h, 0); g.add(a).cut(b); c = d.g_c(); q = d.v(.62, .64); m = c.box(); g.c += [tr(z, lambda x, y: (350+(x-(m[0]+m[2])/2)*q, 340+(y-d.X/2)*q)) for z in c.c]; return g.fit(36, 36)
    def g_space(d): g = Glyph(); g.adv = d.v(236, 214); return g

    # ---- accents, drawn around x = 0 with their foot at y = 0 ----------------
    def _acute(d): return path(K(-58, d.v(72, 66)), K(-48, d.v(58, 54), None, 24), K(86, 176, 40), S(56, 214, 160, .5), K(18, 196, 214))
    def _circ(d): h = d.v(24, 20); return path(K(-128, 62), K(-112, 54, None, 30), K(0, 146, 36), K(112, 54, 326), K(128, 62), K(26, 204, None, None), K(-26, 204))
    def _tilde(d): h = d.v(20, 26); return path(K(-134, 66), K(-120, 60, None, 62), S(-58, 118, 0, .6), S(56, 62, 0, .5), K(134, 158, 64), K(120, 164, None, 240), S(62, 114+h, 180, .6), S(-52, 162+h*.4, 180, .5))
    def _diere(d): r = d.b*.96; return [d.ball(-88, 118, r), d.ball(88, 118, r)]
    def _macron(d): return d.bar(-122, 122, 100, 100+d.v(42, 38))
    def _breve(d): return path(K(-122, 184), K(-106, 184, None, 278), S(0, 108, 0, .6), K(106, 184, 82), K(122, 184, None, 266), S(0, 54, 180, .62))
    def _cedil(d): return path(K(-14, 10), K(18, 10), K(6, -44, None, 20), S(84, -112, 270, .6), S(-20, -190, 180, .6), K(-86, -172, 156), K(-82, -160, None, 340), S(-22, -170, 0, .5), S(26, -116, 90, .6), S(-10, -78, 180, .6), K(-34, -82, 190))
    def _commab(d): b = d.b*.86; return path(S(-b, -112, 90), S(0, -112+b, 0), S(b, -112-b*.12, 270, .56), K(-b*.62, -112-b*2.8, 224), K(-b*.86, -112-b*2.56, None, 46), S(b*.36, -112-b*1.02, 84, .5), S(-b*.02, -112-b, 180, .5))

NAMES = dict(zip('0123456789', 'zero one two three four five six seven eight nine'.split())) | {
 '.':'period', ',':'comma', ':':'colon', ';':'semicolon', '!':'exclam', '?':'question', "'":'quotesingle', '"':'quotedbl', '‘':'quoteleft', '’':'quoteright', '“':'quotedblleft', '”':'quotedblright',
 '-':'hyphen', '–':'endash', '—':'emdash', '_':'underscore', '(':'parenleft', ')':'parenright', '[':'bracketleft', ']':'bracketright', '{':'braceleft', '}':'braceright', '/':'slash', '\\':'backslash', '|':'bar',
 '+':'plus', '−':'minus', '=':'equal', '<':'less', '>':'greater', '*':'asterisk', '&':'ampersand', '@':'at', '%':'percent', '#':'numbersign', '$':'dollar', '~':'asciitilde', '^':'asciicircum', '`':'grave', 'ı':'dotlessi'}
NAMES |= {'æ':'ae', 'œ':'oe', 'Æ':'AE', 'Œ':'OE', 'ø':'oslash', 'Ø':'Oslash', 'ß':'germandbls', '·':'periodcentered', '•':'bullet', '…':'ellipsis', '‹':'guilsinglleft', '›':'guilsinglright', '«':'guillemotleft', '»':'guillemotright',
 '¡':'exclamdown', '¿':'questiondown', '×':'multiply', '÷':'divide', '°':'degree', '†':'dagger', '€':'Euro', '£':'sterling', '©':'copyright', ' ':'space', '\u00a0':'space'}
Design.names = NAMES

# ---- accented letters: base letter plus a mark ------------------------------
import unicodedata
MARKS = {'\u0301':'acute', '\u0300':'grave', '\u0302':'circ', '\u0308':'diere', '\u0303':'tilde', '\u0304':'macron', '\u0306':'breve', '\u030a':'ring', '\u030c':'caron', '\u0327':'cedil', '\u0326':'commab'}
LETTERS = 'ÁÀÂÄÃÅĀĂÉÈÊËĒĔĚÍÌÎÏĪĬÓÒÔÖÕŌŎÚÙÛÜŪŬŮÝŸȲÑŃŇÇĆČȘȚŚŠŽŹẼĨŨ'
ACCENTED = ''.join(sorted(set(c for c in LETTERS + LETTERS.lower() if len(unicodedata.normalize('NFD', c)) == 2)))
CENTRE = dict(a=(182, 178), c=(196, 184), e=(202, 194), g=(0, 0), r=(150, 140), s=(182, 176), n=(222, 208), o=(251, 231), u=(208, 196), y=(204, 192), z=(192, 184), A=(258, 230), C=(366, 290), E=(192, 220), I=(106, 111),
              N=(300, 246), O=(366, 298), S=(224, 226), U=(292, 252), Y=(268, 238), Z=(262, 240), T=(264, 252), t=(128, 122))
def _mark(d, m):
    if m == 'acute': return [d._acute()]
    if m == 'grave': return [tr(d._acute(), lambda x, y: (-x, y))]
    if m == 'caron': return [tr(d._circ(), lambda x, y: (x, 258-y))]
    if m == 'ring': return d.ring(-76, 76, 62, 214, d.v(34, 34), d.v(30, 24), 0)
    r = getattr(d, '_' + m)(); return r if isinstance(r, list) else [r]
def accented(d, ch):
    b, m = unicodedata.normalize('NFD', ch); m = MARKS[m]; low = b.islower()
    g = getattr(d, 'g_' + {'i':'dotlessi'}.get(b, b))(); a = g.adv; x = g.anchors['top'][0] if b == 'i' else d.v(*CENTRE[b])
    y = 0 if m in ('cedil', 'commab') else (d.X if low else d.C - d.v(4, 8))
    n = {'circ':.78, 'diere':.74, 'macron':.74, 'breve':.72, 'tilde':.74, 'caron':.78}.get(m, 1) if b in 'iI' else 1
    c = [tr(q, lambda u, v: (u*n+x, v+y)) for q in _mark(d, m)]
    if m == 'ring': g.add(tr(c[0], lambda u, v: (u, v))).cut(c[1])
    else: g.add(*c)
    if b == 'i':
        x0, _, x1, _ = g.box(); l = max(0, 4-x0); g.move(l); a = max(a+l, x1+l+4)
    g.adv = a; return g
def glyph(d, ch): return accented(d, ch) if ch in ACCENTED else getattr(d, 'g_' + NAMES.get(ch, ch))()

"""Build TimesOldRoman[YEAR].ttf: two masters, optical kerning, then the sound-change engine."""
import io, os, random, re, sys, math, shutil, string
sys.path.insert(0, os.path.dirname(__file__))
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.cu2qu import curves_to_quadratic
from fontTools.designspaceLib import DesignSpaceDocument, AxisDescriptor, SourceDescriptor
from fontTools import varLib
from fontTools.ttLib import TTFont
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.agl import UV2AGL
import letters
from letters import Design, NAMES, ACCENTED, glyph

ROOT = os.path.join(os.path.dirname(__file__), '..'); U = 2                      # 2000 units per em
CHARS = [' ', '\u00a0'] + list(string.ascii_uppercase + string.ascii_lowercase) + [c for c in NAMES if c not in ' \u00a0'] + list(ACCENTED)
def gname(ch):
    n = NAMES.get(ch, ch)
    if ch == '\u00a0': return 'uni00A0'
    return n if len(n) > 1 or n.isalpha() and n.isascii() else UV2AGL.get(ord(ch), f'uni{ord(ch):04X}')
def notdef(d):
    g = letters.Glyph(); g.add(d.bar(0, 380, 0, d.C)); g.cut(d.bar(d.h, 380-d.h, d.h, d.C-d.h)); return g.fit(50, 50)

def draw_all(ds):
    "Each glyph of every master, converted to quadratic curves with matching points."
    out = [{} for _ in ds]
    todo = [('.notdef', None, notdef)] + [(gname(c), c, lambda d, c=c: glyph(d, c)) for c in CHARS] + [('interpunct', None, lambda d: d.g_interpunct())]
    for name, ch, f in todo:
        gs = [f(d) for d in ds]; pens = [TTGlyphPen(None) for _ in ds]
        assert len({tuple(tuple(s[0] for s in c[1]) for c in g.c) for g in gs}) == 1, f'{name}: masters differ'
        for cs in zip(*[g.c for g in gs]):
            P = [[(p[0]*U, p[1]*U) for p in [c[0]]][0] for c in cs]
            for pen, p in zip(pens, P): pen.moveTo(tuple(map(round, p)))
            segs = list(zip(*[c[1] for c in cs]))
            for i, sg in enumerate(segs):
                Q = [[(x*U, y*U) for x, y in s[1:]] for s in sg]
                if sg[0][0] == 'l':
                    for pen, q in zip(pens, Q): pen.lineTo(tuple(map(round, q[0])))
                else:
                    qs = curves_to_quadratic([[p, *q] for p, q in zip(P, Q)], [1.0]*len(ds))
                    for pen, q in zip(pens, qs): pen.qCurveTo(*[tuple(map(round, z)) for z in q[1:]])
                P = [q[-1] for q in Q]
            for pen in pens: pen.closePath()
        for o, g, pen in zip(out, gs, pens): o[name] = (pen.glyph(dropImpliedOnCurves=False) if g.c else TTGlyphPen(None).glyph(), round(g.adv*U), g, ch)
    return out

# ---- kerning ---------------------------------------------------------------
BANDS = [(-200, 0), (0, 700)]
def profile(g, side, y0=-200, y1=720, n=47):
    "Distance from the advance edge to the ink at each height, or None where there is none."
    hit = [None]*n; adv = g.adv
    for c in g.c:
        p = c[0]
        for s in c[1]:
            q = [p, *s[1:]]
            for i in range(25):
                t = i/24
                if s[0] == 'l': x, y = q[0][0]+(q[1][0]-q[0][0])*t, q[0][1]+(q[1][1]-q[0][1])*t
                else:
                    b = ((1-t)**3, 3*(1-t)**2*t, 3*(1-t)*t*t, t**3); x = sum(w*z[0] for w, z in zip(b, q)); y = sum(w*z[1] for w, z in zip(b, q))
                k = round((y-y0)/(y1-y0)*(n-1))
                if 0 <= k < n:
                    v = adv-x if side == 'R' else x
                    if hit[k] is None or v < hit[k]: hit[k] = v
            p = s[-1]
    return hit
def spread(h, r=2):
    "Ink reaches a little above and below itself."
    return [min((x for x in h[max(0, i-r):i+r+1] if x is not None), default=None) for i in range(len(h))]
def kern_pairs(gl):
    up, lo = string.ascii_uppercase, string.ascii_lowercase
    L = list(up + 'aceoflrtvwykxbphngsqdijmuz') + ['quoteright', 'quoteleft', 'quotedblright', 'hyphen', 'period', 'comma']
    R = list(up + lo) + ['quoteright', 'quotedblright', 'period', 'comma', 'hyphen']
    pr = {(n, s): spread(profile(gl[n][2], s)) for s, ns in (('R', L), ('L', R)) for n in ns}
    cap = 190
    def gap(a, b):
        v = [min(cap, (x if x is not None else cap)+(y if y is not None else cap)) for x, y in zip(pr[a, 'R'], pr[b, 'L'])]
        ys = [i for i in range(len(v)) if v[i] < cap]
        near = min(v); act = v[10:36] if (a.islower() or len(a) > 1) and (b.islower() or len(b) > 1) else v[10:46]
        return sum(act)/len(act), near
    ref = {'ll': (gap('n', 'n')[0]+gap('o', 'o')[0])/2, 'uu': (gap('H', 'H')[0]+gap('O', 'O')[0])/2}; ref['x'] = ref['uu']*.55+ref['ll']*.45
    out = {}
    for a in L:
        for b in R:
            m, near = gap(a, b); t = ref['ll'] if a in lo and b in lo else ref['uu'] if a in up and b in up else ref['x']
            k = (t-m)*(.62 if a in lo and b in lo else .78)
            if near < cap: k = min(max(k, (72 if 'quote' in a or 'quote' in b else 26)-near), 90)          # keep the ink apart
            k = max(k, -120)
            if a in lo and b in lo and abs(k) < 9 or abs(k) < 6: k = 0
            out[a, b] = round(k*U)
    return out
def classes(side):
    m = {}
    for c in ACCENTED:
        b = letters.unicodedata.normalize('NFD', c)[0]; m.setdefault(b, [b]).append(gname(c))
    m['i'] = ['i']                                                                       # accents on i need their own room
    return m
def kern_fea(ks):
    "One feature text per master, with the same pairs in each."
    cl = classes(None); use = [p for p in ks[0] if any(k[p] for k in ks)]; res = []
    g = lambda n: '[' + ' '.join(cl[n]) + ']' if len(cl.get(n, [])) > 1 else n
    names = sorted({n for p in use for n in p}); defs = ''.join(f'@K_{n} = {g(n) if g(n)[0]=="[" else "["+n+"]"};\n' for n in names)
    for k in ks: res.append('languagesystem DFLT dflt; languagesystem latn dflt;\n' + defs + 'table GDEF { GlyphClassDef , , [drop cap hmute], ; } GDEF;\nfeature kern {\n  lookupflag IgnoreMarks;\n' + ''.join(f'  pos @K_{a} @K_{b} {k[a, b]};\n' for a, b in use) + '} kern;\n')
    return res

def master(gl, fea, t, extra):
    order = list(gl) + extra; fb = FontBuilder(1000*U, isTTF=True); fb.setupGlyphOrder(order)
    cm = {ord(ch): n for n, (_, _, _, ch) in gl.items() if ch}; cm[0x2010] = cm[0x2D]; cm[0x02BC] = cm[0x2019]
    fb.setupCharacterMap(cm); blank = TTGlyphPen(None).glyph
    fb.setupGlyf({**{n: v[0] for n, v in gl.items()}, **{n: blank() for n in extra}})
    gt = fb.font['glyf']; fb.setupHorizontalMetrics({**{n: (v[1], gt[n].xMin if v[0].numberOfContours else 0) for n, v in gl.items()}, **{n: (0, 0) for n in extra}})
    fb.setupHorizontalHeader(ascent=940*U, descent=-260*U); d = Design(t)
    fb.setupNameTable(dict(familyName='Times Old Roman', styleName='Regular', uniqueFontIdentifier='TimesOldRoman-Regular-1.000', fullName='Times Old Roman', version='Version 1.000', psName='TimesOldRoman-Regular',
        copyright='Copyright 2026 The Times Old Roman Project Authors', licenseDescription='This Font Software is licensed under the SIL Open Font License, Version 1.1.', licenseInfoURL='https://openfontlicense.org',
        description='A serif whose letters and words both have a date. Type Latin, choose a Romance language, and move the YEAR axis.'))
    fb.setupOS2(version=4, sTypoAscender=940*U, sTypoDescender=-260*U, sTypoLineGap=0, usWinAscent=960*U, usWinDescent=280*U, sxHeight=round(d.X*U), sCapHeight=round(d.C*U), usWeightClass=400, fsSelection=0xC0, fsType=0, achVendID='KVNL')
    fb.setupPost(underlinePosition=-110*U, underlineThickness=36*U); addOpenTypeFeaturesFromString(fb.font, fea); return fb.font

def variable(extra=()):
    ts = (0, 1); G = draw_all([Design(t) for t in ts]); ks = [kern_pairs(g) for g in G]; feas = kern_fea(ks)
    doc = DesignSpaceDocument(); ax = AxisDescriptor(); ax.name, ax.tag, ax.minimum, ax.default, ax.maximum = 'Year', 'YEAR', 1, 2000, 2000; doc.addAxis(ax)
    for t, g, f in zip(ts, G, feas):
        s = SourceDescriptor(); s.font = master(g, f, t, list(extra)); s.location = {'Year': 1 if t == 0 else 2000}; s.name = f'm{t}'; s.familyName = 'Times Old Roman'; doc.addSource(s)
    vf, _, _ = varLib.build(doc); return vf

def probe(vf):
    "The same rules with no drawings and a telling width for every glyph, so the page can ask whether two languages show the same word."
    from fontTools.ttLib.tables._g_l_y_f import Glyph as Empty
    b = io.BytesIO(); vf.save(b); b.seek(0); f = TTFont(b); names = f.getGlyphOrder(); rnd = random.Random(1); silent = {'drop', 'cap', 'hmute'}
    for t in ('gvar', 'HVAR', 'MVAR', 'GPOS', 'STAT', 'avar'):
        if t in f: del f[t]
    f['GDEF'].table.VarStore = None
    for n in names: f['glyf'][n] = Empty(); f['hmtx'][n] = (0 if n in silent else rnd.randrange(2000, 32000), 0)
    f['glyf']['.notdef'] = vf['glyf']['.notdef']                                         # browsers refuse a font with nothing drawn at all
    sets = [[] for _ in range(29)]; plain = [n for n in names if len(n) == 1]; rest = [n for n in names if len(n) > 1 and n not in silent and n != '.notdef']
    for i, n in enumerate(sorted(plain, key=lambda n: ('eaonirtsmlducpvghfbqjxzykw'.find(n.lower()), n))): sets['eaonirtsmlducpvghfbqjxzykw'.find(n.lower())].append(n)
    for i, n in enumerate(rest): sets[i % 29].append(n)
    addOpenTypeFeaturesFromString(f, ''.join(f'@P{i} = [{" ".join(x)}];\n' for i, x in enumerate(sets)) + 'feature kern {\n  lookupflag IgnoreMarks;\n'      # order counts: omne is not omen
        + ''.join(f'  pos @P{i} @P{j} {rnd.randrange(-900, 900)};\n' for i in range(29) for j in range(29)) + '} kern;\n', tables=['GPOS'])
    f.flavor = 'woff2'; return f

if __name__ == '__main__':
    import engine
    vf = variable(engine.INTERNAL); dates = engine.install(vf)
    os.makedirs(f'{ROOT}/fonts', exist_ok=True); p = f'{ROOT}/fonts/TimesOldRoman[YEAR]'; vf.save(p + '.ttf'); vf.flavor = 'woff2'; vf.save(p + '.woff2')
    print(len(vf.getGlyphOrder()), 'glyphs', os.path.getsize(p + '.ttf')//1024, 'KB ttf', os.path.getsize(p + '.woff2')//1024, 'KB woff2')
    for ext in ('ttf', 'woff2'): shutil.copy(f'{p}.{ext}', f'{ROOT}/site/TimesOldRoman.{ext}')
    probe(vf).save(f'{ROOT}/site/probe.woff2')
    page = f'{ROOT}/site/index.html'; text = open(page, encoding='utf-8').read()
    open(page, 'w', encoding='utf-8').write(re.sub(r'const DATES = \[.*?\]', f'const DATES = {[1, *dates]}', text))

"""The sound-change engine: a small rule language compiled to OpenType GSUB.

A rule reads  "a b > x y / left _ right | left _ right ! left _ right"  (contexts after "!" are exceptions).
#  is a word edge, {a b} a set, 0 nothing, %e both e and stressed 'e, C0-3 from zero to three consonants.
Two sets of the same length map item by item. A law is a date, a name and its rules. Laws apply in the order
they are written; the YEAR axis decides which of them are switched on."""
import re, itertools
from io import StringIO
from fontTools.feaLib.builder import Builder
from fontTools.ttLib import newTable
from fontTools.ttLib.tables import otTables as ot

SHORT, LONG = 'ă ĕ ĭ ŏ ŭ'.split(), 'ā ē ī ō ū æ œ au'.split()
LATER = 'a ɛ e i ɔ o u ə ɨ ʌ ã ẽ ĩ õ ũ ę ö ʊ a/ e/ i/ o/ u/ a\\ e\\ i\\ o\\ u\\ a^ e^ i^ o^ u^ ʊ^'.split()
VOWELS = SHORT + LONG + LATER
CONS = 'p b t d k g f s z m n l r w j h kw gw c ç č G J X L ñ y ð v ș ț dz Z'.split()
MARKS = ['drop', 'cap', 'H']                                 # ignored by every rule: a lost sound, a capital, a silent h
TOKENS = VOWELS + ["'"+v for v in VOWELS] + CONS + ['<', '>']  # < and > are the edges of a word
G = {t: f'lat{i:03d}' for i, t in enumerate(TOKENS)} | {'drop': 'drop', 'cap': 'cap', 'H': 'hmute'}
INTERNAL = list(G.values())
st = lambda vs: ["'"+v for v in vs]
ALLV = VOWELS + st(VOWELS)
front = 'ĕ ĭ ē ī æ œ ɛ e i ẽ ĩ ę ö ə e/ i/ e\\ i\\ e^ i^'.split()
CLASS = {'V': ALLV, 'S': st(VOWELS), 'U': VOWELS, 'C': CONS, 'W': [v for v in ALLV if v not in ('au', "'au")],
         'F': front + st(front) + ['j'], 'A': "ă ā a 'ă 'ā 'a".split(), 'T': 'p b t d k g f v ð'.split(), 'R': ['l', 'r'], 'N': ['m', 'n']}
REAL = {}                                                     # '=x' in a rule is the font's own letter x
def real(ch):
    import build; return build.gname(ch)

def items(tok):
    "The tokens that one place in a rule stands for."
    if tok in CLASS: return CLASS[tok]
    if tok[0] == '{': return [x for t in tok[1:-1].split() for x in items(t)]
    if tok[0] == '%': return [tok[1:], "'"+tok[1:]]
    return [tok]
def words(s): return re.findall(r'\{[^}]*\}|\S+', s)
def glyphs(tok, left=False):
    if tok == '#': return [G['<' if left else '>']]
    return [real(t[1:]) if t[0] == '=' else G[t] for t in items(tok)]
def contexts(s):
    out = []
    for c in s.split('|'):
        l, r = c.split('_') if '_' in c else ('', ''); sides = []
        for side in (l, r):
            alts = [[]]
            for w in words(side):
                m = re.fullmatch(r'(.+?)(\d)-(\d)', w)
                alts = [a + [m[1]]*k for a in alts for k in range(int(m[2]), int(m[3])+1)] if m else [a + [w] for a in alts]
            sides.append(alts)
        out += itertools.product(*sides)
    return out

class Compiler:
    def __init__(c): c.maps, c.out, c.n = {}, [], 0
    def mapping(c, pairs):
        "A lookup that rewrites single glyphs; shared between laws."
        key = tuple(sorted((k, tuple(v)) for k, v in pairs.items()))
        if key not in c.maps:
            name = c.maps[key] = f'm{len(c.maps)}'
            one = all(len(v) == 1 for v in pairs.values())
            c.out.append(f'lookup {name} {{\n' + ''.join(f'  sub {a} by {" ".join(b)};\n' for a, b in pairs.items()) + f'}} {name};') if one or all(len(v) > 1 for v in pairs.values()) else 1/0
        return c.maps[key]
    def rule(c, text):
        body, _, ctx = text.partition(' / '); src, dst = body.split(' > '); pos, _, neg = ctx.partition(' ! ')
        src, dst = words(src), words(dst); marks = []
        for i, s in enumerate(src):
            a = items(s); d = [w for w in (dst[i:i+1] if i < len(src)-1 else dst[i:])] or ['0']
            if d == ['0']: b = [[G['drop']]]*len(a)
            else:
                cols = [items(w) for w in d]; b = [[(real(t[1:]) if t[0] == '=' else G[t]) for t in (col[j if len(col) > 1 else 0] for col in cols)] for j in range(len(a))]
            same = all([x] == [G[y]] for (x,), y in zip(b, a)) if all(len(x) == 1 for x in b) else False
            marks.append((glyphs(s), None if same else c.mapping(dict(zip(glyphs(s), b)))))
        cl = lambda gs: gs[0] if len(gs) == 1 else '[' + ' '.join(gs) + ']'
        mk = lambda look: ' '.join(cl(g) + "'" + (f' lookup {m}' if look and m else '') for g, m in marks)
        side = lambda ws, left: ' '.join(cl(glyphs(w, left)) for w in ws)
        lines = [f'  ignore sub {side(l, 1)} {mk(0)} {side(r, 0)};' for l, r in contexts(neg)] if neg else []
        return lines + [f'  sub {side(l, 1)} {mk(1)} {side(r, 0)};' for l, r in (contexts(pos) if pos else [([], [])])]
    def law(c, rules, name=None):
        "One lookup per rule, so that each rule sees the work of the one before it."
        names = []
        for r in rules:
            c.n += 1; n = f'law{c.n}'; body = c.rule(r); flag = 'UseMarkFilteringSet [hmute]' if re.search(r'\bH\b', r) else 'IgnoreMarks'; c.out.append(f'lookup {n} {{\n  lookupflag {flag};\n' + '\n'.join(body) + f'\n}} {n};'); names.append(n)
        return names
    def raw(c, body, flag=True):
        c.n += 1; n = f'law{c.n}'; c.out.append(f'lookup {n} {{\n' + ('  lookupflag IgnoreMarks;\n' if flag else '') + body + f'\n}} {n};'); return [n]

def reading(c):
    "Latin spelling to sounds, word edges, and the Latin stress rule. Always on, and invisible."
    out = []; low = 'abcdefghijklmnopqrstuvwxyz'; r = real
    out += c.raw(''.join(f'  sub {r(x.upper())} by cap {r(x)};\n' for x in low + 'āēīōūȳæœ'))
    single = dict(zip('aeiouyāēīōūȳæœ', 'ă ĕ ĭ ŏ ŭ ĭ ā ē ī ō ū ī æ œ'.split())) | {x: x for x in 'pbtdkgfszmnlrjh'} | {'c': 'k', 'q': 'k', 'v': 'w', 'w': 'w'}
    two = {'ae': 'æ', 'oe': 'œ', 'au': 'au', 'ph': 'f', 'th': 't', 'ch': 'k', 'rh': 'r', 'qu': 'kw'}
    vow = ' '.join(r(x) for x in 'aeiouāēīōū')
    out += c.raw(''.join(f'  sub {r(a[0])} {r(a[1])} by {G[b]};\n' for a, b in two.items()))
    m = c.mapping({r('g'): [G['gw']], }); d = c.mapping({r('u'): ['drop']})
    out += c.raw(f"  sub {r('n')} {r('g')}' lookup {m} {r('u')}' lookup {d} [{vow}];")
    out += c.raw(''.join(f'  sub {r(a)} by {G[b]};\n' for a, b in single.items()))
    x = c.mapping({r('x'): [G['k'], G['s']]}); out += c.raw(f"  sub {r('x')}' lookup {x};")
    al = '[' + ' '.join(G[t] for t in TOKENS if t not in '<>') + ']'
    ed = {t: G[t] for t in TOKENS if t not in '<>' and (t in SHORT + LONG or t in CONS)}
    b, e = c.mapping({g: [G['<'], g] for g in ed.values()}), c.mapping({g: [g, G['>']] for g in ed.values()}); al = '[' + ' '.join(ed.values()) + ']'
    out += c.raw(f"  ignore sub {al} {al}';\n  sub {al}' lookup {b};") + c.raw(f"  ignore sub {al}' {al};\n  sub {al}' lookup {e};")
    CLASS.update(vs=SHORT, vl=LONG, q='p b t d k g f'.split(), nq=[x for x in CONS if x not in 'p b t d k g f'.split()], nl=[x for x in CONS if x not in ('l', 'r')])
    out += c.law(['ĭ > j / # _ V', 'ĭ > j j / V _ V', 'ŭ > w / # _ V'])
    up = '{'+' '.join(SHORT + LONG)+'} > {'+' '.join(st(SHORT + LONG))+'}'
    out += c.law([up + ' / # C0-3 _ C0-3 #'])                                                       # one syllable
    heavy = '{'+' '.join(LONG)+'} > {'+' '.join(st(LONG))+'}'; light = '{'+' '.join(SHORT)+'} > {'+' '.join(st(SHORT))+'}'
    body = c.rule(heavy + ' / _ C0-4 V C0-3 #') + c.rule(light + ' / _ C nl C0-2 V C0-3 # | _ nq C C0-1 V C0-3 #') + c.rule(up + ' / # C0-3 _ C0-2 V C0-3 #') \
         + c.rule(up + ' / _ C0-4 vs C0-1 V C0-3 # | _ C0-4 vs q R V C0-3 #')
    return out + c.raw('\n'.join(body))

def endings(c, L):
    "Sounds that are still Latin letters when no law has touched them, and the last step from sounds to letters."
    plain = dict(zip(VOWELS, 'a e i o u a e i o u ae oe au a e i o o u e â ă ã ẽ ĩ õ ũ e eu ou á é í ó ú à è ì ò ù â ê î ô û oû'.split()))
    plain['ɛ'], plain['ɔ'] = 'e', 'o'
    plain = {'ă':'a','ĕ':'e','ĭ':'i','ŏ':'o','ŭ':'u','ā':'a','ē':'e','ī':'i','ō':'o','ū':'u','æ':'ae','œ':'oe','au':'au','a':'a','ɛ':'e','e':'e','i':'i','ɔ':'o','o':'o','u':'u','ə':'e','ɨ':'â','ʌ':'ă',
             'ã':'ã','ẽ':'ẽ','ĩ':'ĩ','õ':'õ','ũ':'ũ','ę':'e','ö':'eu','ʊ':'ou','a/':'á','e/':'é','i/':'í','o/':'ó','u/':'ú','a\\':'à','e\\':'è','i\\':'ì','o\\':'ò','u\\':'ù','a^':'â','e^':'ê','i^':'î','o^':'ô','u^':'û','ʊ^':'oû'}
    cons = dict(zip(CONS, CONS)) | {'k':'c', 'w':'u', 'j':'i', 'kw':'qu', 'gw':'gu', 'č':'ch', 'G':'g', 'J':'j', 'X':'x', 'L':'ll', 'y':'y', 'ð':'d', 'dz':'z', 'Z':'z', 'ç':'ç'} | L.spell
    both = {**plain, **{"'"+k: v for k, v in plain.items()}, **cons}
    one = ''.join(f'  sub {G[t]} by {real(s)};\n' for t, s in both.items() if len(s) == 1) + ''.join(f'  sub {G[e]} by drop;\n' for e in '<>')
    many = ''.join(f'  sub {G[t]} by {" ".join(real(x) for x in s)};\n' for t, s in both.items() if len(s) > 1)
    return c.raw(many, False) + c.raw(one, False)

def capitals(c):
    "A capital returns to whatever letter now stands first. A letter gained inside a word in capitals is a capital too."
    low = 'abcdefghijklmnopqrstuvwxyzáéíóúàèìòùâêîôûãẽĩõũăñçșț'; up = c.mapping({real(x): [real(x.upper())] for x in low}); gone = c.mapping({'cap': ['drop']})
    al = '[' + ' '.join(real(x) for x in low) + ']'; big = '[' + ' '.join(real(x.upper()) for x in low) + ']'
    return c.raw(''.join(f"  sub cap' lookup {gone} {drops} {al}' lookup {up};\n" for drops in ('', "drop'", "drop' drop'", "drop' drop' drop'")), False) \
         + c.raw(f"  sub {big} {al}' lookup {up} {big};\n  sub {big} {al}' lookup {up} {al} {big};\n  sub {big} {big} {al}' lookup {up};\n")
def roman(c):
    r = real; low = 'abcdefghijklmnopqrstuvwxyz'; strip = dict(zip('āēīōūȳáéíóúàèìòùâêîôûãẽĩõũăñçșț', 'aeiouyaeiouaeiouaeiouaeiouancst'))
    f = lambda x: {'u': 'V', 'j': 'I', 'w': 'V'}.get(x, x.upper())
    return c.raw(''.join(f'  sub {r(x)} by {r(f(x))};\n' for x in low) + ''.join(f'  sub {r(x)} by {r(f(b))};\n' for x, b in strip.items()) + f"  sub {r('U')} by V;\n  sub {r('J')} by I;\n", False)
def dividers(c): return c.raw('  sub space by interpunct;\n', False)

def install(font, only=None):
    "Compile every language, then let FeatureVariations switch the laws by year."
    import laws
    c = Compiler(); plans = {}
    for code, L in laws.LANGUAGES.items():
        if only and code not in only: continue
        plan = [(None, None, n) for n in reading(c)]
        for law in L.laws: plan += [(law.start, law.end, n) for n in c.law(law.rules)]
        plan += [(L.h, None, n) for n in c.raw(f"  sub hmute by {real('h')};", False)] if L.h else []
        plan += [(None, None, n) for n in c.raw('  sub hmute by drop;', False) + endings(c, L)]; plans[L.tag] = plan
    caps, rom, div = capitals(c), roman(c), dividers(c)
    for p in plans.values(): p += [(None, None, n) for n in caps]
    plans = {'dflt': [], **plans}
    for p in plans.values(): p += [(None, 400, n) for n in rom] + [(None, 200, n) for n in div]
    nop = {t: c.raw(f'  sub {G[x]} by {G[x]};', False)[0] for t, x in zip(plans, CONS)}             # a different idle lookup keeps the features apart
    fea = 'languagesystem DFLT dflt;\nlanguagesystem latn dflt;\n' + ''.join(f'languagesystem latn {t};\n' for t in plans if t != 'dflt')
    fea += 'table GDEF { GlyphClassDef , , [drop cap hmute], ; } GDEF;\n' + '\n'.join(c.out)
    fea += '\nfeature locl {\n  script DFLT;\n    language dflt; lookup ' + nop['dflt'] + ';\n  script latn;\n    language dflt; lookup ' + nop['dflt'] + ';\n' \
        + ''.join(f'    language {t} exclude_dflt; lookup {nop[t]};\n' for t in plans if t != 'dflt') + '} locl;\n'
    install.fea = fea
    bl = Builder(font, StringIO(fea)); bl.build(tables={'GSUB'}); idx = {n: l.lookup_index for n, l in bl.named_lookups_.items()}
    gd = font['GDEF'].table; ms = ot.MarkGlyphSetsDef(); ms.MarkSetTableFormat = 1; cv = ot.Coverage(); cv.glyphs = ['hmute']; ms.Coverage = [cv]; ms.MarkSetCount = 1; gd.MarkGlyphSetsDef = ms; gd.Version = max(gd.Version, 0x00010002)
    gs = font['GSUB'].table; feat = {}
    for s in gs.ScriptList.ScriptRecord:
        for tag, ls in [('dflt', s.Script.DefaultLangSys)] + [(r.LangSysTag.strip(), r.LangSys) for r in s.Script.LangSysRecord]: feat[tag] = next(i for i in ls.FeatureIndex if gs.FeatureList.FeatureRecord[i].FeatureTag == 'locl')
    on = lambda t, y: sorted({idx[nop[t]]} | {idx[n] for lo, hi, n in plans[t] if (lo is None or y >= lo) and (hi is None or y < hi)})
    for t, i in feat.items(): f = gs.FeatureList.FeatureRecord[i].Feature; f.LookupListIndex = on(t, 2000); f.LookupCount = len(f.LookupListIndex)
    dates = sorted({d for p in plans.values() for lo, hi, _ in p for d in (lo, hi) if d}); norm = lambda y: (y-2000)/1999
    fv = ot.FeatureVariations(); fv.Version = 0x00010000; fv.FeatureVariationRecord = []; start = 1
    axis = [a.axisTag for a in font['fvar'].axes].index('YEAR') if 'fvar' in font else 0
    for d in dates:                                             # the first record that matches wins
        ct = ot.ConditionTable(); ct.Format, ct.AxisIndex, ct.FilterRangeMinValue, ct.FilterRangeMaxValue = 1, axis, -1, norm(d) - 1/16384
        cs = ot.ConditionSet(); cs.ConditionTable = [ct]; cs.ConditionCount = 1; fs = ot.FeatureTableSubstitution(); fs.Version = 0x00010000; fs.SubstitutionRecord = []
        for t, i in sorted(feat.items(), key=lambda x: x[1]):
            sr = ot.FeatureTableSubstitutionRecord(); sr.FeatureIndex = i; fe = ot.Feature(); fe.FeatureParams = None; fe.LookupListIndex = on(t, start); fe.LookupCount = len(fe.LookupListIndex); sr.Feature = fe; fs.SubstitutionRecord.append(sr)
        fs.SubstitutionCount = len(fs.SubstitutionRecord); rec = ot.FeatureVariationRecord(); rec.ConditionSet, rec.FeatureTableSubstitution = cs, fs; fv.FeatureVariationRecord.append(rec); start = d
    fv.FeatureVariationCount = len(fv.FeatureVariationRecord); gs.FeatureVariations = fv; gs.Version = 0x00010001
    return dates

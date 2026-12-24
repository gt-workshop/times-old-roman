"""Shape words with the font itself and compare them with the modern languages.
score.py [tuning|heldout] [lang ...]      a score, and the misses for the tuning list
score.py word <latin> <lang>              the word at every year where it changes"""
import os, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, '..', 'sources'))
import uharfbuzz as hb
LANGS = ['es', 'fr', 'it', 'pt', 'ro']
class Shaper:
    def __init__(s, p=None):
        from fontTools.ttLib import TTFont
        p = p or os.path.join(here, '..', 'fonts', 'TimesOldRoman[YEAR].ttf'); s.face = hb.Face(hb.Blob.from_file_path(p)); s.font = hb.Font(s.face); t = TTFont(p)
        s.names = t.getGlyphOrder(); s.back = {n: chr(c) for c, n in sorted(t.getBestCmap().items(), reverse=True)}
    def __call__(s, word, lang, year=2000, raw=False):
        s.font.set_variations({'YEAR': year}); b = hb.Buffer(); b.add_str(word); b.guess_segment_properties(); b.script = 'Latn'; b.language = lang
        hb.shape(s.font, b, {}); g = [s.names[i.codepoint] for i in b.glyph_infos]
        return ' '.join(g) if raw else ''.join(s.back.get(n, '·' if n == 'interpunct' else f'<{n}>') for n in g if n not in ('drop', 'cap', 'hmute'))
def rows(name):
    L = [l.rstrip('\n').split('\t') for l in open(os.path.join(here, name + '.tsv'), encoding='utf-8')]; return [dict(zip(L[0], r + ['']*9)) for r in L[1:]]
if __name__ == '__main__':
    sh = Shaper()
    if sys.argv[1] == 'word':
        w, l = sys.argv[2:4]; last = None
        for y in range(1, 2001):
            r = sh(w, l, y)
            if r != last: print(y, r, end='  ')
            last = r
        print()
    else:
        name = sys.argv[1]; R = rows(name); known = {r['latin'] for r in rows('tuning')} if name != 'tuning' else set(); R = [r for r in R if r['latin'] not in known]; tot = [0, 0]
        for l in sys.argv[2:] or LANGS:
            c = [(r['latin'], r[l], sh(r['latin'], l)) for r in R if r[l]]; ok = sum(a == b for _, a, b in c); tot[0] += ok; tot[1] += len(c)
            print(f'{l}  {ok}/{len(c)}  {100*ok/len(c):.0f}%'); 
            if name == 'tuning': print('   ', '  '.join(f'{w}>{b} ({a})' for w, a, b in c if a != b))
        print('all', f'{tot[0]}/{tot[1]}  {100*tot[0]/tot[1]:.0f}%', len(R), 'Latin words')

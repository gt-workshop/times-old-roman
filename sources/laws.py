"""The sound laws. Dates are approximate: a law is dated by its first good evidence or by the century that
handbooks give it. Laws run in the order written, which is not always the order of their dates."""
class Law:
    def __init__(s, start, name, *rules, end=None): s.start, s.name, s.rules, s.end = start, name, list(rules), end
class Language:
    def __init__(s, tag, name, laws, h=None, **spell): s.tag, s.name, s.laws, s.h, s.spell = tag, name, laws, h, spell

GEM = lambda cs, date, name='double consonants become single': Law(date, name, *[f'{x} {x} > {x} 0' for x in cs.split()])
def every(rule, xs): return [rule.replace('@', x) for x in xs.split()]

# ---- what the languages share --------------------------------------------------
def opening(final_s=True, us=True, keep_h=True):
    a = [Law(80, 'h falls silent', 'h > H' if keep_h else 'h > 0'),
         Law(100, 'final m is lost', "m > n / S _ #", 'm > 0 / U _ #'),
         Law(150, 'e and i before a vowel become y', "'ĭ {ĕ ŏ} > j {'ĕ 'ŏ} / C _ C V", 't t ŭ > t 0 0 / _ ŏ' if not us else 't t ŭ > t t 0 / _ ŏ', '{ĕ ĭ} > j / C _ V', 'ŭ > 0 / C _ V'),
         Law(200, 'n is lost before s', 'n > 0 / V _ s'), Law(200, 'qu after o becomes c', 'kw > k / {ŏ \'ŏ} _'), Law(200, 'ae and oe become e', '%æ > %ĕ', '%œ > %ē'),
         Law(250, 'w becomes v', 'w > v', "'ō > 'ŏ / _ v ŭ"), Law(300, 'final t, d and k are lost', '{t d k} > 0 / V _ #'),
         Law(320, 'unstressed vowels between consonants drop out', '{ŭ ŏ} > 0 / V {t k g} _ l V | V C {t k g} _ l V', 't > k / V _ l V | V C _ l V', '{ĭ ĕ} > 0 / S {l r} _ d'),
         Law(340, 'final -gis becomes -is', 'g ĭ > j 0 / S _ s #'),
         Law(330, 'final -er becomes -re', 'ĕ r > r ĕ / V C1-3 _ #', 'ŏ r > r ŏ / V C1-3 _ #')]
    if us: a.append(Law(350, 'the case ending -s is lost', 's > 0 / U _ #' if final_s else 's > 0 / ŭ _ #'))
    return a
FUGIRE = Law(360, 'short u before a stressed long i closes', "ŭ > ū / _ C 'ī")
TEENS = Law(370, 'the numbers from eleven to sixteen shorten', "'ŏ > 'ō / _ d ĕ k ĭ #", 'ĕ > 0 / S C0-1 d _ k ĭ #')
X = Law(None, 'ks is written x', 'k s > =x 0')
ROMAN = Law(None, 'Roman letters', 'k > =c', 'g > =g', 'j > =i', 'w > =v', end=400)
MERGE = Law(400, 'vowel length is lost: short i and long e meet in e, short u and long o in o',
            "{'ă 'ā 'ĕ 'ĭ 'ē 'ī 'ŏ 'ŭ 'ō 'ū} > {'a 'a 'ɛ 'e 'e 'i 'ɔ 'o 'o 'u}", '{ă ā ĕ ĭ ē ī ŏ ŭ ō ū} > {a a e e e i o o o u}')
PROTHESIS = Law(420, 'words that begin with s and a consonant gain an e', 's > e s / # _ C')
def infinitive(ir):
    "The pattern  stem + ĕrĕ  belongs to verbs only; nouns in -erem still had their m when it was set."
    shift = "{'ă 'ĕ 'ĭ 'ŏ 'ŭ 'ā 'ē 'ī 'ō 'ū 'æ 'au} > {ă ĕ ĭ ŏ ŭ ā ē ī ō ū æ au} / _ C1-3 ĕ r ĕ #"
    return Law(60, 'verbs in -ere move the stress to the ending', shift, *(["ĕ > 'ī / {ī ŭ ū} C _ r ĕ #"] if ir else []), "ĕ > 'ē / U C1-3 _ r ĕ #")

# ---- Spanish -------------------------------------------------------------------
spanish = [infinitive(True)] + opening(final_s=False) + [
    Law(300, 'pt, ps and mn even out', 'p > t / _ t', 'p > s / _ s V', 'm > n / _ n', 'r > s / _ s V', 'n > n ĕ / m ĕ _ #'), FUGIRE, TEENS, MERGE, PROTHESIS,
    Law(450, 'k before t and s softens to y', 'k > 0 / n _ t', 'k > j / V _ t', 'k s > j X / V _ V', 'k > j / V _ s #', 'l > j / %o _ t'),
    Law(460, 'k and t soften before y and front vowels', 'k k j > 0 ç 0', '{k t} j > ç 0', 'k > c / _ F', 's c > c 0 / V _ F', 'g > 0 / # _ F', 'g > 0 / V _ F'),
    Law(500, 'l, n and d melt into y', 'n g l > ñ 0 0 / _ V', '%o > %u / _ {b v} j', 'l j > L 0', '{k g} l > L 0 / V _ V', 'n j > ñ 0', 'g n > ñ 0 / V _ V', '{d g} j > y 0', '{k p} l > č 0 / {n m s r} _', 'r j > j r', 's j > j s', 'j > 0 / %i _ s', 'p j > j p',
        'j > J / # _ {%o %ɔ %u}', 'j > y / # _ %a', "%e > %i / _ X"),
    Law(520, 'vowels that now touch fuse', "e > 0 / 'e _ {t d}", "e > j / 'e _ #", "i > e / _ {c n d t g s} 'i"),
    Law(550, 'original d weakens between vowels', 'd > ð / V _ V'),
    Law(600, 'p, t and k between vowels become b, d and g', '{p t k kw f} > {b d g gw b} / W _ V | W _ R'),
    Law(680, 'o before ñ and y rises to u', '%o > %u / _ {ñ j}', 'o > u / _ L'),
    Law(700, 'the vowel after the stress drops out', '{e o} > 0 / V {p b t d k g v s} _ R V | V t t _ r V | V s _ n V | V m _ n V | V n _ {g d} V | V c _ m V', "e > 0 / V {r l n v b} _ d S | S {v b} _ d V"),
    Law(750, 'stressed open e and o break into ie and ue', "'ɛ > j 'e / _ ! _ {j L y}", "'ɔ > w 'e / _ ! _ {j L y m}"),
    Law(780, 'ai becomes ei, then e', '%a > %e / _ j ! _ j s #'), Law(800, 'au becomes o', '%au > %o'),
    Law(900, 'yt becomes ch', 't > č / j _', '{%ɛ %ɔ} > {%e %o}', 'j > 0 / {%e %o %u} _ {č X r} | {%e %o} _ s V'),
    Law(930, 'the old ll turns to a new sound, written j', 'L > J'),
    Law(950, 'd between vowels is lost', "ð > d / {'i 'u} _ o", 'ð > 0', "e > 0 / 'e _ #", "e > i / _ {o a}", "v > 0 / 'i _ {o a}"),
    Law(960, 'double consonants become single', 'l l > L 0', 'n n > ñ 0', *every('@ @ > @ 0', 'p t k b d g s m f')),
    Law(1000, 'pl and cl become ll', '{p k} l > L 0 / # _ V', "f l > L 0 / # _ 'a"),
    Law(1050, 'final e is lost', 'e > 0 / V {r l n s d c ç} _ #', "L e > l 0 / {'e 'i} _ #", 'e > 0 / y _ #', 'd c > 0 c'),
    Law(1100, 'the second r of a pair becomes l', 'r > l / r C U _ #'),
    Law(1150, 'mn becomes mbr', 'n > b r / m _', 'r > b r / m _', 'n r > r n'), Law(1160, 'cinque becomes cinco', 'kw e > k o / n _ #'),
    Law(1200, 'ie and ue settle after some consonants', "j > 0 / {J L č ñ y} _ 'e ! _ 'e L", "w > 0 / f R _ 'e"),
    Law(1300, 'iello becomes illo', "j 'e > 0 'i / _ L"),
    Law(1400, 'b and v before d dissolve', 'v > w / V _ d', 'b > 0 / V _ d'),
    Law(1500, 'f before a vowel becomes h', 'f > h / # _ V | # _ j'),
    Law(1726, 'the Academy retires ç', 'ç > c'), Law(1815, 'the Academy writes j for x and cu for qu', 'X > J', 'kw > =c =u / _ %a'),
    Law(None, 'accents', "{'a 'e 'i 'o 'u} > {'a/ 'e/ 'i/ 'o/ 'u/} / _ C0-4 V C0-4 V | V C1-3 _ # | V C0-3 _ {n s} # | _ C1-3 V {l r d c ç J} #",
        "{'i 'u} > {'i/ 'u/} / _ {a e o} | {a e o} _ C V | {a e o} _ C #"),
    X, ROMAN, Law(None, 'spelling', 'H j > =h =i / # _ S', 'H > 0 / # _ w', 'j > =y / # _ S', 'kw > =q =u', 'k > =q =u / _ F', 'k > =c', 'g > =g =u / _ F', 'c > =c / _ F', 'c > =z', "ç > =c / _ F", 'ç > =ç', 'j > =y / V _ #', 'w > =h =u / # _', 'L > =l / _ #')]

# ---- Portuguese ----------------------------------------------------------------
NAS = lambda s: s.format('{%a %e %ɛ %i %o %ɔ %u}', '{%ã %ẽ %ẽ %ĩ %õ %õ %ũ}')
portuguese = [infinitive(False)] + opening(final_s=False) + [
    Law(300, 'pt, ps and mn even out', 'p > t / _ t', 'p > s / _ s V', 'm > n / _ n', 'r > s / _ s V', 'n > 0 / m ĕ _ #'), FUGIRE, TEENS, MERGE, PROTHESIS,
    Law(450, 'k before t and s softens to y', 'k > 0 / n _ t', 'k > j / V _ t', 'k s > j X / V _ V', 'k > j / V _ s #', 'l > j / %o _ t'),
    Law(460, 'k and t soften before y and front vowels', 'k k j > 0 ç 0', "t j > z 0 / V _ S", '{k t} j > ç 0', 'k > c / _ F', 's c > j X / V _ F', 'g > J / # _ F', 'g > 0 / V _ F'),
    Law(500, 'l, n and d melt into y', 'n g l > ñ 0 0 / _ V', '%o > %u / _ {b v} j', '{b v} j > j v / V _', 'l j > L 0', '{k g} l > L 0 / V _ V', 'n j > ñ 0', 'g n > ñ 0 / V _ V', '{k p} l > č 0 / {n m s r} _', 'r j > j r', 's j > s 0 / %i _', 's j > j J', 'p j > j p', 'd j > J 0 / _ e', '{d g} j > y 0', 'j > J / # _ V'),
    Law(520, 'vowels that now touch fuse', "e > 0 / 'e _ {t d}", "e > j / 'e _ #", "'ɛ > 'e / _ o", "o > w / 'e _ #"),
    Law(540, 'b between vowels becomes v', 'b > v / V _ V | r _ V ! # b V _', 'd > ð / V _ V'),
    Law(600, 'p, t and k between vowels become b, d and g', '{p t k kw f} > {b d g gw v} / W _ V | W _ R'),
    Law(680, 'o before ñ rises to u', '%o > %u / _ ñ | _ j t', 'o > u / _ L', '%e > %i / _ n gw'),
    Law(700, 'the vowel after the stress drops out', '{e o} > 0 / V {p b t d} _ r V | V t t _ r V | V s _ n V | V n _ g V', "e > 0 / V {r l n v b} _ d S"),
    Law(780, 'ai becomes ei and au becomes ou', '%a > %e / _ j ! _ j s #', "'au > 'o w", 'au > o', "j > 0 / %u _ t | {%ɔ %o %u} _ X"),
    Law(900, 'final e is lost', 'e > 0 / S {r l s c z} _ # | V n _ #', "l l e > l 0 0 / 'i _ #", 'd c > 0 z', 'c > z / V _ V | V _ #', 'ð > 0'),
    Law(950, 'l between vowels is lost', 'l > 0 / V _ V'),
    Law(980, 'n between vowels leaves a nasal vowel', NAS('{} n > {} 0 / _ V'), NAS('{} n > {} 0 / _ #')),
    GEM('p t k b d g m n f l', 1000), Law(1050, 'pl, cl and fl become ch', '{p k} l > č 0 / # _ V', "f l > č 0 / # _ 'a"),
    Law(1100, 'b and v before d are lost', '{v b} > 0 / V _ d'),
    Law(1250, 'a nasal i grows an nh', "%ĩ > %i ñ / _ {a o}"),
    Law(1300, 'nasal vowels before a vowel clear', "{ã ẽ ĩ õ ũ} > {a e i o u} / _ S", "{%ẽ %õ %ũ} > {%e %o %u} / _ a", '%ẽ > %e / _ o'),
    Law(1350, 'vowels that touch fuse', "e > 0 / _ {'e 'i} | 'ɛ _ # | 'i _ o", "a > 0 / _ 'e {t s}", "o > 0 / _ 'o | 'u _ # | o _", "i > 0 / _ 'i", "o > w / {'ɛ 'a} _ #", "a > 0 / 'ã _ #"),
    Law(1400, 'final an and on both become ão', "'ã > 'ã o / _ #", "'õ > 'ã o / _ #", "o > 0 / {'õ 'ũ} _ #"),
    Law(1160, 'cinque becomes cinco', 'kw e > k o / n _ #'), Law(1550, 'a y grows between e and a', "'e > 'e j / _ {a o}"),
    Law(None, 'accents', "{'a 'ɛ 'e 'i 'ɔ 'o 'u} > {'a^ 'e^ 'e^ 'i/ 'o^ 'o^ 'u/} / _ {m n} V C0-3 V", "{'a 'ɛ 'e 'i 'ɔ 'o 'u} > {'a/ 'e/ 'e/ 'i/ 'o/ 'o/ 'u/} / _ C0-4 V C0-4 V | _ gw V #  | _ n gw V #",
        "{'a 'ɛ 'e 'ɔ 'o} > {'a/ 'e/ 'e^ 'o/ 'o/} / _ # | _ s #", "'ɛ > 'e/ / _ w #"),
    X, ROMAN, Law(None, 'spelling', "{'õ õ} > =o =m / _ #", "{'ẽ ẽ} > =e =m / _ #", "{'ĩ ĩ} > =i =m / _ #", "{'ũ ũ} > =u =m / _ #", 'kw > =q =u', 'k > =q =u / _ F', 'k > =c', 'g > =g =u / _ F', 'c > =c', 'ç > =c / _ F', 'ç > =ç')]

# ---- Italian -------------------------------------------------------------------
italian = opening(keep_h=False) + [
    Law(320, 'fare, dire and bere shorten', "k ĕ > 0 0 / {'ă 'ī} _ r ĕ #", "b ĕ > 0 0 / 'ĭ _ r ĕ #"),
    Law(300, 'pt, ps and mn even out', 'p > t / _ t', 'p > s / _ s', 'm > n / _ n', 'k s > j 0 / S _ #', 'k > s / V _ s V', 'n > 0 / m ĕ _ #', "s > 0 / S _ # | S j _ #", 'g > 0 / V _ t | V _ {ĭ ĕ} t', '{ĭ ĕ} > 0 / S _ t', 'g > d / V _ d', 'ĭ > ī / k _ #'), FUGIRE, MERGE,
    Law(460, 'k and t soften before y and front vowels', 'k k j > c c j', 'k > c c / V _ j', "t j > G j / V _ S", 't j > z z / V _ V', 't j > z 0', 'k > c / _ F', 's j > c j / V _ V',
        'd j > G G j / V _ V', 'j j > G G j', 'r j > j 0 / V _ V', 'l l j > L 0 0', 'l j > L 0', 'n j > ñ 0', 'g n > ñ 0', 'v j > b b j', 'p > p p / V _ j', 'b > b b / V _ j', 'm > m m / V _ j', 'j > G j / # _ {%a %ɔ %o %u}', 'j > G / # _ F',
        "g > 0 / U _ {'e 'i 'ɛ}", 'g > G G / S _ F', 'g > G / _ F', "i > 0 / _ {'e 'i}"),
    Law(500, 'b between vowels becomes v', 'b > v / V _ V'),
    Law(600, 'kt evens out to tt', 'k > t / V _ t', 'k > 0 / n _ t', 'kw > k kw / V _ V'),
    Law(650, 'open e and o break into ie and uo', "'ɛ > j 'e / _ C V # | _ T r V # | _ V # | _ {r l} # ! T r _ | _ v e # | _ L V #", "'ɔ > w 'ɔ / _ C V # | _ T r V # | _ V # | _ {r l} # ! T r _ | _ v e # | _ {L ñ} V #",
        "r > r e / {'ɔ 'ɛ 'e} _ #", "l > l e / {'ɔ 'ɛ 'e 'a} _ #"),
    Law(700, 'tr after a softens to dr', "t > d / 'a _ r", "k > g / {a e i} _ 'a", "g > 0 / 'e _ r"),
    Law(800, 'l after a consonant becomes i', 'k > k k / V _ l V', 'l > j / {p b f k g} _', '%au > %o', 'e > 0 / j _ #'),
    Law(1000, 'e and o rise before some consonants', "'e > 'i / _ {n} {k g gw kw G c} | _ L", "{'o 'ɔ} > {'u 'u} / _ n {g gw G}", "'o > 'u / _ n {k kw} | _ ñ", 'e > i / S C1-3 _ {n t c d m s} V'),
    Law(1200, 'e before the stress rises to i', "e > i / # C1-2 _ C S ! # C1-2 _ C {'a 'e 'i} r e #"),
    Law(1300, 'final -tate and -tute shorten', "e > i / C _ t {'a 'u} t e #", "t e > 0 0 / V C1-2 {'a 'u} _ #"),
    Law(1900, 'giuoco is written gioco', "w > 0 / j _ 'ɔ"),
    Law(None, 'accents', "{'a 'e 'i 'o 'u} > {'a\\ 'e/ 'i\\ 'o\\ 'u\\} / V C1-3 _ #"),
    X, ROMAN, Law(None, 'spelling', 'k kw > =c kw', 'kw > =q =u', 'k > =c =h / _ F', 'k > =c', 'g > =g =h / _ F', 'c > =c', 'G > =g', 'L > =g =l / _ {i \'i}', 'L > =g =l =i', 'ñ > =g =n')]

# ---- French --------------------------------------------------------------------
french = opening(us=False) + [
    Law(480, 'aqua takes its own road', "'ă kw ă > ə 'ă w / _ #"),
    Law(350, 'the ending -us shortens to -s', 'ŭ > 0 / V C1-3 _ s #'),
    Law(320, 'the vowel between p or b and l drops out', '{ŭ ŏ} > 0 / V {p b} _ l V', '{ĭ ĕ} > 0 / S {g k} _ t V'),
    Law(310, 'the vowel of -ere and -bere drops out', 'ĕ > j / S b _ r ĕ #', 'b > 0 / S _ j r', 'ĕ > 0 / S {k g d t} _ r ĕ #'),
    Law(300, 'pt and ps even out', 'p > t / _ t', 'n > 0 / m ĕ _ #'), FUGIRE, TEENS, MERGE, PROTHESIS,
    Law(450, 'k before t, s and r softens to y', 'n k t > j n t', '{k g} > j / V _ t', 'k s > j z / V _ #', 'k s > j s s / V _ V', '{k g} > j / V _ r'),
    Law(460, 'k, t and g soften before y and front vowels', 'k k j > c c 0', 'k j > c c / V _', 't j > c c / V _ a', "t j > j z / V _ V", '{k t} j > c 0', 'k > j z / V _ F', 'k > c / _ F', 'g > j / V _ F', 'l j > L 0', '{k g} l > L 0 / V _ V', 'n j > ñ 0', 'g n > ñ g / V _ {e o} #', 'g n > ñ 0 / V _ V',
        'r j > j r', 's j > j z', 'm j > n G', '{b v} j > G 0', 'p j > č 0', '{d g} j > j 0', 'j > J / # _', "i > e / _ C0-2 'i", "'a j r o > j 'ę r 0", 's c > j s s / V _ F'),
    Law(500, 'p and b between vowels become v', '{p b} > v / V _ V | V _ r', "v > 0 / V _ {'o 'u}", '{k g} > j / {%a %e %i %ɛ} _ %a', '{k g} > 0 / {%o %u %ɔ} _ %a | V _ {%o %u}', 'kw > v / V _ V',
        '{t d} > ð / V _ V | V _ r'),
    Law(550, 'k before a becomes ch', 'k k > k č / _ %a', 'k > č / # _ {%a %au} | C _ %a', 'g > J / # _ {%a %au} | C _ %a'),
    Law(570, 'the vowel after the stress drops out', '{e o u i} > ə / S C1-2 V C1-2 _ #', 'e > ə / j r _ #', '{e o u i} > 0 / S C1-2 _ C V', 'ð > t / s p _', 'ð > d / C _', 'r > d r / {n l} _', 'r > b r / m _'),
    Law(600, 'stressed vowels break in open syllables', "'e > 'i / {c z} _ C V", "'e > 'e j / _ C V | _ T R V | _ V | _ # | _ s # ! _ {L ñ j c G} V", "'a > j 'e / {č J c z} _ {m n} V", "'a > 'a j / _ {m n} V",
        "'a > j 'ę / {č J c z ñ L} _ C V | {č J c z ñ L} _ T r V", "'a > 'ę / _ C V | _ T r V | _ V | _ {r l} # ! _ {L ñ j}", "'ɛ > j 'ö / _ o #", "'ɛ > j 'e / _ C V | _ T R V | _ V | _ {r l n} # | _ L ! _ {ñ j} V",
        "'ɔ > 'ö / _ C V | _ T R V | _ V | _ {r l} # | _ L ! _ {m n ñ j} V", "'o > 'ö / _ C V | _ T R V | _ V ! _ {m n ñ j L z c G} V"),
    Law(700, 'final vowels fall, a becomes e', "a > ə / _ # | _ s #", "{e o u i} > 0 / V C1-2 _ C S", '{e o u i} > ə / T R _ # | m n _ # | d c _ # | {G č} _ #', '{e i u o} > 0 / _ #',
        "a > ə / {č J} _ C V", 'p > 0 / s _ t', 'v > 0 / _ {d n}', 'k > 0 / _ č', "t > 0 / 'ɛ j _ s #", 'm n > m m'),
    Law(710, 'dz becomes z', 'd c > 0 dz'), Law(800, 'au becomes o', '%au > %ɔ', "'ɔ > 'ö / _ #"), Law(850, 'final v becomes f', 'v > f / _ #'),
    Law(900, 'ei and oi close before y', "'ɛ j > 'i 0", "'ɔ j > 'u j", "'i j > 'i 0", '{e \'e} > a / _ n {g gw č c}'),
    Law(960, 'double consonants become single', *every('@ @ > @ 0', 'p k b d g f v c'), *every('@ @ > @ 0 / _ C | _ #', 't s n m r')),
    Law(1050, 'th between vowels is lost', "ð > 0 / 'ę _ r", 'ð > r / _ r', 'ð > 0'),
    Law(1080, 'l before a consonant becomes u', 'l > w / V _ {p b t d k g f s z m n v c č}', "'o w > 'ʊ 0", "l l > l 0 / {'a 'i} _ #"),
    Law(1100, 'closed o becomes ou', "'o > 'ʊ / _ ! _ {m n j ñ L}", "o > ʊ / # C0-2 _ C S | # C0-2 _ S ! # C0-2 _ {m n} V", "c > z / 'ʊ _ #", 'c > s / _ #', "'o L > 'ʊ 0 / _ #", 'ñ > j n / _ # | _ g #'),
    Law(1120, 'ey before a vowel becomes i', "e j > i 0 / _ 'ę"), Law(1150, 'ei becomes oi', "%e > %o / _ j ! _ j {m n}"),
    Law(1200, 'n and m double after o', "j > 0 / u _ 'i", '{n m} > {n m} {n m} / {%o %ɔ} _ {ə \'ę \'ö}'),
    Law(1300, 'ie shortens after ch', "j > 0 / {č J} _ 'ę", "e > 0 / _ {'o 'i 'ʊ}", "e 'u > 0 'u^", 'r r > r 0 / j _'),
    Law(1350, 'final el becomes eau', "'ɛ l l > =e 'a w / _ #", "'e l l > 'ö 0 0 / _ #", "'ɔ l l > 'ʊ 0 0 / _ #"),
    Law(1740, 's before a consonant is dropped for an accent', "{'a 'ɛ 'e 'i 'ɔ 'o 'u 'ʊ} s > {'a^ 'e^ 'e^ 'i^ 'o^ 'o^ 'u^ 'ʊ^} 0 / _ C ! _ s s", "{e ɛ} s > {e/ e/} 0 / # _ C ! _ s s", '{a e o ʊ} s > {a^ e^ o^ ʊ^} 0 / # C1-2 _ C ! _ s s'),
    Law(None, 'accents', "{'ę 'e} > 'e/ / _ # | _ ə", "{'ę 'e 'ɛ} > 'e\\ / _ C ə | _ T R ə ! _ {L ñ}", "s > Z / 'ę _ #"),
    X, ROMAN, Law(None, 'spelling', "H > 0 / # _ {a 'a} | # _ 'u j", "'ö > =e =u / H _", 'j > =y / V _ S', "L > =l =l / %i _ V", "L > =l / %i _", "L > =i =l =l / _ V", "L > =i =l", "'ö > =œ / # _ =i", "'ö > =œ =u / # _ | k _", "'u > =h =u / # _ j", 'z > =x / {j w \'i i \'ö \'ʊ} _ #', 'z > =s', 'kw > =q / _ #', 'kw > =q =u',
        'k > =q =u / _ F', 'k > =c', 'č > =c =h', 'J > =g / _ {ə %e %i %ɛ %ę j}', 'J > =j', 'G > =g', 'c > =c / _ F', 'c > =ç', 'ñ > =g =n')]

# ---- Romanian ------------------------------------------------------------------
romanian = opening(keep_h=False) + [
    Law(300, 'consonant groups even out', "k s > s e / 'ĕ _ #", 'k s > s s', "s > j / S _ #", 's > 0 / j _ #', 'n > 0 / m ĕ _ #'),
    Law(400, 'vowel length is lost: short i and long e meet in e', "{'ă 'ā 'ĕ 'ĭ 'ē 'ī 'ŏ 'ŭ 'ō 'ū} > {'a 'a 'ɛ 'e 'e 'i 'o 'u 'o 'u}", '{ă ā ĕ ĭ ē ī ŏ ŭ ō ū} > {a a e e e i o u o u}'),
    Law(430, 'kt becomes pt, gn becomes mn, qu becomes p', 'k > p / V _ t', 'g > m / _ n', 'kw > p / _ %a', 'gw > b / _ %a', 'kw > k', 'n > m / _ b'),
    Law(440, 'sk before e and i becomes sht', 's k > ș t / _ F', 'v > b / r _'), Law(450, 'e rises to i before a nasal', "'ɛ > 'e / _ {m n}", "'e > 'ɨ / {p b v m f} _ n {o u a} | {p b v m f} _ n C {o u a}", "{t d s} > {ț dz ș} / _ 'i", "'e > 'i / _ {m n} ! _ m n", "'i > 'ɨ / # r _", '%o > %u / _ {m n} ! _ m n', "'a > 'ɨ / _ n ! _ n n", 'a > ɨ / _ n C', "'a > 'ɨ / _ m {p b}"),
    Law(500, 'e breaks into ie', "'ɛ > j 'e", "j > 0 / {k v} _ 'e", 'k k j > 0 ț 0', '{k t} j > ț 0', 'd j > dz 0', 's j > ș 0', 'r j > r 0', 'l l j > j 0 0', '{l n} j > j 0', 'j > J / # _ {%o %u %a}', 'j j > j 0', 'k > c / _ F'),
    Law(550, 'l after k and g becomes i', 'l > j / {k g} _', "'a > 'e / k j _ v e", 'a > e / j _', "j > 0 / %i _"),
    Law(650, 'stressed e and o open before a and e', "'e > 'a / {j ș ț} _ C1-3 a", "'e > 'a / ș _ C1-3 e", "'e > e 'a / _ C1-3 a", "'o > o 'a / _ C1-3 {a e}"),
    Law(700, 'l between vowels becomes r', 'l l > 0 0 / _ a #', "a > 0 / 'a _ #", "l l > 0 0 / _ 'i", 'l > r / V _ V'), GEM('p t k b d g s m n f l r', 750),
    Law(1550, 'the ending -re of verbs is lost', "'e r e > e 'a 0 / V C1-3 _ # ! j _", "r e > 0 0 / V C1-4 {'a 'i} _ # | S C0-3 e _ #"),
    Law(800, 'b and v between vowels are lost', "b > v / a _ {'e e}", "{b v} > 0 / V _ V ! a _ {'e e}", "a > 0 / _ 'a", "'e > 'e j / k j _ e", "'e e > e 'a", "'e > 'ʌ / {p b v m f} _ C u"),
    Law(900, 'unstressed a becomes ă', 'a > ʌ / C _', 'a > ʌ / _ #', "o > u / # C1-2 _ C1-3 S", 'au > u / # _', 'e > i / S C1-2 _ n', 'o > u / _ #'),
    Law(1400, 'final u is lost', 'u > 0 / C _ # ! T R _ #'),
    Law(1500, 'e is lost after a lip sound', "e > 0 / {m p b f v} _ 'a C"),
    Law(1700, 'câne becomes câine', "'ɨ > 'ɨ j / _ n e #"),
    X, ROMAN, Law(None, 'spelling', "k j > =c =h / _ F", 'k j > =c =h =i', "g j > =g =h / _ F", 'k > =c', 'c > =c', "{'ɨ ɨ} > =î / # _ | _ #")]

LANGUAGES = {'es': Language('ESP', 'Spanish', spanish, 1500, X='x'), 'fr': Language('FRA', 'French', french, 1500), 'it': Language('ITA', 'Italian', italian, None),
             'pt': Language('PTG', 'Portuguese', portuguese, 1500, L='lh', ñ='nh'), 'ro': Language('ROM', 'Romanian', romanian, None)}

# Times Old Roman

Times Old Roman is a serif typeface with a year axis. You type a Latin word, and the font draws the word as it was spelled in a given year in Portuguese, Spanish, French, Italian or Romanian. The text stays Latin the whole time. The changes happen inside the font, in its OpenType substitution rules.

| year | `noctem` in French |
| --- | --- |
| 1 | NOCTEM |
| 100 | NOCTE |
| 400 | nocte |
| 450 | noite |
| 700 | noit |
| 900 | nuit |

## Use

```html
<style>
  @font-face { font-family: "Times Old Roman"; src: url("TimesOldRoman.woff2"); }
  p { font-family: "Times Old Roman"; font-variation-settings: "YEAR" 1080; }
</style>
<p lang="fr">noctem</p>
```

- `lang` chooses the descendant: `pt`, `es`, `fr`, `it` or `ro`. With any other language the font is an ordinary serif.
- `YEAR` runs from 1 to 2000 and defaults to 2000. It also changes the drawing, from wide and even letters to narrow and sharp ones.
- `font-feature-settings: "locl" 0` turns the sound changes off, for text that is already in one of the five languages.
- Type the accusative (`noctem` for `nox`), because most modern words come from it. Mark long vowels (`lūnam`), because the rules depend on them.
- Before 400 the text is in Roman capitals, with V for U and I for J. Before 200 a small triangle stands between words.

## The drawing

Every outline comes from `sources/letters.py`. No outline is copied from another font. The structure follows Times New Roman: the upright stance, the bracketed serifs and the strong contrast. The narrow, tall lowercase and the sharp joins follow newer serifs such as Instrument Serif. One set of formulas draws both ends of the axis, so every shape in between is valid.

## How accurate it is

The rules were written against 200 Latin words and then frozen. After that they were scored once on 126 words they had not been tuned on. A form counts only when it matches the modern spelling exactly, accents included.

| | Words it was tuned on | Other words |
| --- | --- | --- |
| Spanish | 179 of 195 | 71 of 96 |
| French | 149 of 178 | 44 of 86 |
| Italian | 172 of 191 | 73 of 101 |
| Portuguese | 170 of 194 | 60 of 94 |
| Romanian | 128 of 149 | 37 of 68 |
| All | 798 of 907 (88%) | 285 of 445 (64%) |

Many of the misses are words that did not follow the regular sound changes. French `loup` and Spanish `cruz` are two of them. The dates are approximate, because sound changes spread over generations.

`tests/heldout.md` records how the second list was made. Both lists are in `tests/`.

## How it works

`sources/laws.py` holds the sound changes, one line each:

```python
Law(100, 'final m is lost', 'm > n / S _ #', 'm > 0 / U _ #')
```

`sources/engine.py` turns them into substitution lookups. The first lookups read Latin spelling into sounds and place the stress. The dated laws follow in order, and the last lookups turn sounds back into letters. Feature variations on the `YEAR` axis decide which laws are on. A sound that disappears becomes a zero-width mark, which the other rules skip.

## Build

```sh
python3 -m venv .venv && .venv/bin/pip install fonttools brotli uharfbuzz skia-pathops cu2qu
.venv/bin/python sources/build.py                      # fonts/ and site/
.venv/bin/python tests/score.py tuning                 # the score and every miss
.venv/bin/python tests/score.py word noctem fr         # one word, year by year
```

`site/index.html` is the demo page. It has no dependencies and no word list.

The browser checks in `tools/*.cjs` need `npm install --no-save playwright-core` and a Playwright Chromium.

## License

The font is under the SIL Open Font License 1.1, in `OFL.txt`. Times New Roman is a trademark of The Monotype Corporation. This project is not connected to Monotype.

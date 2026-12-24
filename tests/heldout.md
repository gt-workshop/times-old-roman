Built on 2026-12-24 without opening anything else in this repository: every concept in the Swadesh table of Wiktionary's Appendix:Romance_Swadesh_lists was taken in order, and it was kept when the first-listed word in at least two of the five languages is inherited from the same Latin word; pronouns, articles and forms built after Latin were skipped, the form covering the most languages was used, and ties kept both rows.
Every filled cell was checked against the Latin entry and the modern word's own entry on Wiktionary, and a cell is empty when the word is borrowed, semi-learned, archaic or regional only, or continues a different Latin form; unattested sound variants stay filled and are noted in the source column.
The table alone gave 182 rows for 170 concepts, over the planned 130, so no everyday vocabulary was added; 16 rows have a Latin form that Wiktionary marks as reconstructed, and their source cell says "reconstructed".

## How it is scored

Fixed on 2026-12-24, before the rules had been run on any word.

- Every row counts, except Latin words that also appear in `tuning.tsv`.
- One cell is one word in one language. It scores 1 when the font's letters at year 2000 equal the modern spelling, accents included, and 0 otherwise.
- The rules are written against `tuning.tsv` only. The held-out score is read after they are frozen, and the rules are not changed afterwards to improve it.

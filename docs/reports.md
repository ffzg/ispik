# Human-review reports

`scripts/report.py` writes these files to `data/reports/`. All CSV files use
`|` as the delimiter and UTF-8 with BOM (so Excel opens them correctly).

## `summary.md`

High-level counts and the top programmes by missing courses / unmatched
outcomes. Start here.

## `unmatched_programs.csv`

Site study programmes that have **no matching CSV group**. Mostly doctoral
and specialist programmes, plus a few renamed programmes. Columns:

`sifra | nazivHr | vrstaProgramaHr | jednopredmetni | sifraUpisnikUSP |
sifraZapisUSP | broj_predmeta | broj_ishoda | razlog`

**Action:** decide whether these programmes should be filled from another
source, or left empty.

## `placeholder_iu_programs.csv`

Programmes whose IU list is **empty or a placeholder** (`pum`, `jud`, or no
entries). Outcomes cannot be mapped until the IU list is defined. Columns:

`sifra | nazivHr | vrstaProgramaHr | broj_ishoda | opisi | razlog`

**Action:** define the programme-level IU list first (probably via Tablica
2.2 or the programme setup), then re-run the import.

## `missing_predmeti.csv`

Site courses that are **not in the matching CSV group**. Mostly shared
courses (languages, PE, methodology) that the CSV does not cover for that
programme. Columns:

`sifra_programa | naziv_programa | vrsta_programa | sifPredmet |
sifPredmetIzvSustav | nazPredmet | razlog`

**Action:** check whether the course appears in another CSV programme and
whether its outcomes can be reused. Otherwise leave it empty.

## `unmatched_outcomes.csv`

CSV outcome descriptions that **do not match any site IU description** for
that programme. Columns:

`sifra_programa | naziv_programa | vrsta_programa | sifPredmet |
sifPredmetIzvSustav | opis_ishoda_csv | razlog`

**Action:** compare the CSV wording with the site IU list. If the site IU
list is incomplete, add the missing IU. If the wording differs, decide
whether to map manually.

## `unique_unmatched_outcomes.csv`

The same unmatched outcomes **grouped by description**, with counts and the
affected programmes/courses. Useful for spotting systematic wording
differences. Columns:

`opis_ishoda_csv | broj_pojavljivanja | broj_programa | programi | predmeti`

## `ambiguous_outcomes.csv`

Matches that succeeded only after **case-insensitive / trailing-punctuation**
normalisation. These need a human check because the site may have two IU
entries that differ only in capitalisation. Columns:

`sifra_programa | naziv_programa | vrsta_programa | sifPredmet |
sifPredmetIzvSustav | oznaka | opis_csv | opis_site | match`

**Action:** confirm the chosen IU label is the intended one.

## `zero_outcomes.csv`

Courses that would be saved with an **empty outcome list** because none of
their CSV outcomes matched. Columns:

`sifra_programa | naziv_programa | vrsta_programa | sifPredmet |
sifPredmetIzvSustav | nazPredmet | csv_outcome_count | razlog`

**Action:** review these before applying the import; they may indicate a
missing IU or a wording mismatch.

## `site_only_outcomes.csv`

Site IU entries that have **no matching CSV outcome** for the programme.
These are programme-level outcomes that exist on the site but are not in the
CSV (or use different wording). Columns:

`sifra_programa | naziv_programa | oznaka | opis_ishoda_site |
broj_predmeta | razlog`

**Action:** decide whether these IUs should be linked to courses manually.

## `verify_mismatches.csv`

Written by `scripts/verify.py`. Compares the import plan with the current
site state. Columns:

`sifra_programa | naziv_programa | sifPredmet | sifPredmetIzvSustav |
nazPredmet | plan_ishodi | site_ishodi | razlog`

**Action:** after `import_csv.py --apply`, re-run `export_site.py` and
`verify.py`. An empty file (or only header) means the site matches the plan.

## `shared_missing_predmeti.csv`

Missing courses **grouped by course code**, with the number of programmes
that list the course and the programme names. Useful for spotting shared
courses (physical education, language courses, methodology) that the CSV
does not cover. Columns:

`sifPredmetIzvSustav | nazPredmet | broj_programa | programi`

**Action:** decide whether these shared courses should be filled from a
central source or left empty.

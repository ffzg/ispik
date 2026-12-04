# ISPiK — Filozofski fakultet u Zagrebu: Tablica 2.1 import

This folder documents how we fill **ISPiK** (`https://ispik.srce.hr`) with
learning-outcome data for the Faculty of Humanities and Social Sciences
(Filozofski fakultet u Zagrebu), using the source file
`03 Matrica ishoda.csv`.

## Goal

For the re-accreditation procedure `postupak-reakreditacije/60`, open
**Tema II → Tablica 2.1** and, for every study programme, link each course
(*predmet*) to the programme-level learning outcomes (*ishodi učenja*)
listed in the source CSV.

## Login

The site uses AAI@EduHr. Credentials are provided separately and are not
stored in this repository.

After login the browser stores a JWT in `localStorage` under `jwt_token`.
All `client-api` calls need `Authorization: Bearer <jwt_token>`.

## How the site works (discovered)

- The UI is a React/Ant Design SPA.
- The page calls `client-api` endpoints. The important ones for Tablica 2.1:

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/client-api/reakreditacija/studijskiProgrami/60?jezik=hr&offset=0&limit=0` | list study programmes |
| GET | `/client-api/pokazatelji/tablica2_1/60/{sifraStudProg}?jezik=hr` | current Tablica 2.1 data |
| POST | `/client-api/pokazatelji/tablica2_1/60/{sifraStudProg}` | save Tablica 2.1 (replaces whole programme) |
| DELETE | `/client-api/pokazatelji/tablica2_1/60/{sifraStudProg}` | clear Tablica 2.1 |
| GET | `/client-api/reakreditacija/ishodiUcenja/60/{sifraStudProg}` | programme IU list |
| GET | `/client-api/reakreditacija/predmeti/60?sifraStudProg={sifraStudProg}` | courses |

- `tablica2_1` response shape:

```json
{
  "sifStudProg": 1993,
  "predmetIshodiDTOLista": [
    {"sifPredmet": 245791, "nazPredmet": "Akademske vještine",
     "sifPredmetIzvSustav": "266062", "ishodiUcenja": []}
  ],
  "ishodiDTOLista": [
    {"oznIshodUcenja": "IU01", "opisIshodUcenja": "...",
     "sifIshodUcenja": 41978, "brojPredmeta": 0, "labela": null}
  ]
}
```

- Save payload is an array of `{sifPredmet, ishodiUcenja: [sifIshodUcenja...]}`.
  **The POST replaces the whole programme**, so include every course you want
  to keep.

## Data model

- **Study programme** (`sifraStudProg`): the site has 130 programmes. The CSV
  has 167 programme rows because it lists *smjer* (track) variants and some
  old/new ISVU codes.
- **Course** (`sifPredmet` internal, `sifPredmetIzvSustav` = ISVU code): the
  site's programme course list is the union of all tracks. The CSV only
  covers a subset of courses (mostly programme-specific ones).
- **Learning outcome** (`sifIshodUcenja` internal, `oznIshodUcenja` = IU01…):
  the programme-level IU list. The CSV's `opisIshodaUcenja_HR` is matched to
  `opisIshodUcenja` by text.

## Matching strategy

1. **Study programme**: match by base name + level + single/double major.
   - CSV base name = text before `, smjer` / `; smjer`.
   - Site base name = `nazivHr` with ` (dvopredmetni)`, ` (jednopredmetni)`,
     ` (dvopredmetni studij)`, ` - dvopredmetni` stripped.
   - Level: `Prijediplomski` → `Sveučilišni prijediplomski studij`, etc.
   - Predmetnost: `Jednopredmetni`/`Dvopredmetni` → `jednopredmetni` bool.
2. **Course**: match by ISVU code (`sifraPredmetaISVU` ↔ `sifPredmetIzvSustav`)
   within the matching CSV programme group(s). If a course appears in several
   tracks, the union of outcomes is used.
3. **Outcome**: exact normalized text first, then case-insensitive and
   trailing-punctuation tolerant. Ambiguous matches are reported.

## Known problems (see `data/reports/`)

- **32 site programmes have no CSV match** — mostly doctoral and
  specialist programmes, plus a few renamed programmes. See
  `unmatched_programs.csv`.
- **37 programmes have an empty or placeholder IU list** (e.g. `pum`, `jud`).
  Outcomes cannot be mapped until the IU list is defined. See
  `placeholder_iu_programs.csv`.
- **2947 site courses are not in the matching CSV group** — mostly shared
  courses (languages, PE, methodology) that the CSV does not cover for that
  programme. See `missing_predmeti.csv`.
- **495 CSV outcomes have no matching site IU description** — often because
  the site IU list is incomplete or uses different wording. See
  `unmatched_outcomes.csv`.
- **71 case-insensitive matches** need a human check (capitalisation or
  trailing punctuation differences). See `ambiguous_outcomes.csv`.
- **104 courses would be saved with an empty outcome list** because none of
  their CSV outcomes matched. See `zero_outcomes.csv`.

## Scripts

All scripts live in `scripts/` and use CDP on the running Chrome at
`127.0.0.1:9333` to read the JWT from `localStorage`.

| Script | Purpose |
|--------|---------|
| `cdp.py` | minimal CDP client; `get_token()` reads `jwt_token` |
| `api.py` | `IspikAPI` wrapper for the endpoints above |
| `export_site.py` | export all programmes' Tablica 2.1 to `data/site_export.json` |
| `export_csv.py` | export site Tablica 2.1 to `data/site_tablica21.csv` |
| `mapping.py` | build `data/import_plan.json` from CSV + site export |
| `report.py` | write human-review reports to `data/reports/` |
| `import_csv.py` | dry-run / `--apply` the plan to ISPiK |
| `verify.py` | compare plan vs site; `--refresh` re-exports first |

### Typical workflow

```bash
cd scripts
python3 export_site.py          # snapshot current site state
python3 mapping.py              # build import plan
python3 report.py               # human-review reports
python3 import_csv.py           # dry-run
python3 import_csv.py --apply   # write to ISPiK
python3 export_site.py          # re-snapshot
python3 verify.py               # compare plan vs site
```

### Notes

- The JWT expires (about 24h). If `get_token()` fails, log in again in the
  browser on port 9333.
- `import_csv.py --apply` replaces each programme's Tablica 2.1. Courses not
  in the plan keep their current outcomes.
- Use `--only 1993,4073` to limit to specific programmes.
- Use `--skip-empty` to omit courses with no outcomes from the payload.

## Documentation index

- `docs/README.md` — this overview
- `docs/api.md` — client-api endpoints and save payload
- `docs/data-model.md` — CSV vs site data model and mapping rules
- `docs/troubleshooting.md` — problems found and solutions
- `docs/reports.md` — what each human-review report means

# Data model: source CSV vs ISPiK

## Source CSV: `03 Matrica ishoda.csv`

- Delimiter: `|`
- Encoding: UTF-8 with BOM
- 11,991 rows, 12 columns.

Columns:

| Column | Meaning |
|--------|---------|
| `sifraStudijaObeliks` | internal study code (Obeliks) |
| `sifraStudijaISVU` | ISVU study code |
| `nazivStudijskogPrograma` | programme name, may include `, smjer ...` |
| `vrstaStudijskogPrograma` | always `Sveučilišni` in this file |
| `razina` | `Prijediplomski`, `Diplomski`, `Integrirani prijediplomski i diplomski` |
| `predmetnost` | `Dvopredmetni`, `Jednopredmetni` |
| `nazivPredmeta_HR` | course name (Croatian) |
| `nazivPredmeta_EN` | course name (English) |
| `sifraPredmetaISVU` | ISVU course code |
| `redniBrojIshoda` | outcome ordinal within the course |
| `opisIshodaUcenja_HR` | outcome description (Croatian) |
| `opisIshodaUcenja_EN` | outcome description (English) |

Key facts:

- 167 distinct programme rows, but only **98 distinct (base name, level,
  predmetnost) groups**. The extra rows are `smjer` (track) variants and
  old/new ISVU codes.
- 1,934 distinct course codes; 683 appear in more than one programme.
- 578 course codes have **different outcome sets** in different programmes.
- The CSV covers only a subset of courses; shared courses (languages, PE,
  methodology) are often missing for a given programme.

## ISPiK site

- 130 study programmes for procedure 60.
- Each programme has:
  - a **course list** (`predmetIshodiDTOLista`), which is the union of all
    tracks for that programme;
  - a **programme-level IU list** (`ishodiDTOLista`), also a union of all
    tracks.
- Course identity: `sifPredmet` (internal) + `sifPredmetIzvSustav` (ISVU
  code, matches the CSV's `sifraPredmetaISVU`).
- IU identity: `sifIshodUcenja` (internal) + `oznIshodUcenja` (display label
  IU01, IU02, ...).
- The IU description (`opisIshodUcenja`) is the text matched against the
  CSV's `opisIshodaUcenja_HR`.

## Mapping rules

1. **Programme**: base name + level + predmetnost (see
   `docs/troubleshooting.md` §3).
2. **Course**: ISVU code within the matching CSV group(s).
3. **Outcome**: exact text, then case-insensitive + trailing-punctuation
   tolerant. Ambiguous matches are reported.

## Why the union of tracks?

The site's programme is the `upisnik` level, while the CSV lists `zapis`
(track) variants. The site's course list and IU list are unions of the
tracks. For a course that appears in several tracks, the union of its CSV
outcomes is the set of programme-level IUs it contributes to.

Example: Anglistika (dvopredmetni) diplomski (site `4073`) has 59 courses
and 70 IUs. The CSV's five dvopredmetni Anglistika tracks have 55 distinct
courses and 62 distinct outcomes. The site's lists are the union plus a few
extra entries.

## Data-quality issues found

- **Placeholder IU lists**: `2982` and `2983` (Povijest umjetnosti
  diplomski) have a single IU `pum`; `4380` (Judaistika diplomski) has a
  single IU `jud`. Outcomes cannot be mapped.
- **Empty IU lists**: 33 programmes (mostly doctoral/specialist) have no
  courses and no IUs.
- **Wording differences**: some programmes (e.g. Povijest i geografija
  `4534`) use different wording in the CSV and the site IU list, so many
  outcomes do not match even case-insensitively.
- **Duplicate IU entries**: some programmes (e.g. Grčki `4011`) have two IU
  entries that differ only in capitalisation or a trailing period. The
  import prefers the exact-case match and reports the rest as ambiguous.

# Troubleshooting and known issues

This page records problems found while building the Tablica 2.1 import and
the solutions/workarounds.

## 1. `client-api` returns 403 without the JWT

**Problem:** `fetch('/client-api/...')` from the page returns
`403 Forbidden` even with `credentials: 'include'`.

**Cause:** the API expects `Authorization: Bearer <jwt_token>`. The token is
in `localStorage.jwt_token`, not in a cookie.

**Solution:** read the token via CDP (`scripts/cdp.py`) and send it as a
Bearer header (`scripts/api.py`).

## 2. JWT expiry

**Problem:** after ~24h the token expires and API calls return 401/403.

**Solution:** log in again in the browser on port 9333. `get_token()` reads
the fresh token. The token payload has `iat`/`exp`; check with:

```bash
python3 -c "import base64,json; t=open('/dev/stdin').read().strip().split('.')[1]; print(json.loads(base64.urlsafe_b64decode(t+'==')))"
```

## 3. Study-program names do not match between CSV and site

**Problem:** the CSV has 167 programme rows (track/`smjer` variants and
old/new ISVU codes), the site has 130 programmes (the `upisnik` level).

**Solution:** match by base name + level + single/double major:
- CSV base name = text before `, smjer` / `; smjer`.
- Site base name = `nazivHr` with ` (dvopredmetni)`, ` (jednopredmetni)`,
  ` (dvopredmetni studij)`, ` - dvopredmetni` stripped.
- Level map: `Prijediplomski` → `Sveučilišni prijediplomski studij`, etc.
- Predmetnost: `Jednopredmetni`/`Dvopredmetni` → `jednopredmetni` bool.

This matches 98 of 130 programmes. The remaining 32 are doctoral,
specialist, or renamed programmes with no CSV group.

## 4. Site programme course list is a union of tracks

**Problem:** a site programme (e.g. Anglistika dvopredmetni diplomski) lists
courses from several CSV tracks. The same course code can have different
outcome sets in different tracks.

**Solution:** for each site course, take the **union** of CSV outcomes across
all matching tracks. This is the only interpretation consistent with the
site's programme-level IU list, which is also a union.

## 5. Empty or placeholder IU lists

**Problem:** some programmes have an empty IU list or a placeholder such as
`pum` (Povijest umjetnosti) or `jud` (Judaistika). Outcomes cannot be mapped.

**Solution:** report them in `data/reports/placeholder_iu_programs.csv` and
leave them for manual completion (the IU list must be defined first, probably
via Tablica 2.2 or the programme setup).

## 6. Case and punctuation differences

**Problem:** the CSV uses lowercase outcome descriptions, the site IU list
sometimes uses capitalised versions or trailing periods. Exact matching
misses them.

**Solution:** exact match first, then case-insensitive + trailing-punctuation
tolerant. Ambiguous matches are reported in
`data/reports/ambiguous_outcomes.csv` for human review.

## 7. Missing courses (shared courses)

**Problem:** the site programme lists shared courses (languages, PE,
methodology) that the CSV does not cover for that programme. 2947 courses
have no CSV row in the matching group.

**Solution:** report them in `data/reports/missing_predmeti.csv`. They are
left empty. If the same course appears in another CSV programme, its outcomes
could be reused, but the programme-level IU descriptions differ, so this
needs manual review.

## 8. Save replaces the whole programme

**Problem:** `POST /pokazatelji/tablica2_1/60/{prog}` replaces the entire
programme's Tablica 2.1. Sending only some courses clears the others.

**Solution:** `import_csv.py` builds the payload from the full site course
list. Courses not in the plan keep their current outcomes.

## 9. Ant Design dropdowns are virtualised

**Problem:** the study-program dropdown only renders ~9 options at a time,
so scraping the DOM misses most options.

**Solution:** use the `client-api` endpoints instead of the UI. The API
returns the full list.

## 10. Browser automation vs API

**Problem:** clicking through 130 programmes × ~50 courses in the UI is slow
and fragile.

**Solution:** use the API directly. The UI and API share the same data model;
the save payload was verified against the UI's `saveTablica21Data` action.

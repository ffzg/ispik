# ISPiK client-api reference (Tablica 2.1)

All endpoints are under `https://ispik.srce.hr/client-api` and require
`Authorization: Bearer <jwt_token>` (token in `localStorage.jwt_token`).

The procedure id used here is `60` (`postupak-reakreditacije/60`).

## Study programmes

```
GET /reakreditacija/studijskiProgrami/60?jezik=hr&offset=0&limit=0
```

Returns `{ "data": [ ... ] }`. Each item:

```json
{
  "sifra": 1993,
  "nazivHr": "Anglistika (dvopredmetni)",
  "nazivEn": "English Language and Literature",
  "vrstaProgramaHr": "Sveučilišni prijediplomski studij",
  "vrstaProgramaEn": "University undergraduate study programme",
  "jednopredmetni": false,
  "tipProgramaHr": "Sveučilišni",
  "sifraUpisnikUSP": "148",
  "sifraZapisUSP": "3036",
  "izvoditeljKratkiNaziv": "Filozofski fakultet u Zagrebu",
  "ulaziUAnalitiku": true
}
```

## Tablica 2.1 (read)

```
GET /pokazatelji/tablica2_1/60/{sifraStudProg}?jezik=hr
```

Returns:

```json
{
  "sifStudProg": 1993,
  "nazStudProg": null,
  "vrstaStudProg": null,
  "sifraUpisnik": null,
  "sifraZapis": null,
  "predmetIshodiDTOLista": [
    {
      "sifPredmet": 245791,
      "nazPredmet": "Akademske vještine",
      "sifPredmetIzvSustav": "266062",
      "ishodiUcenja": [
        {"sifIshodUcenja": 41978, "oznakaIshodaUcenja": "01",
         "opisIshodaUcenjaHr": null, "opisIshodaUcenjaEn": null, "labela": null}
      ]
    }
  ],
  "ishodiDTOLista": [
    {
      "oznIshodUcenja": "IU01",
      "opisIshodUcenja": "argumentirati svoje mišljenje ...",
      "brojPredmeta": 0,
      "sifIshodUcenja": 41978,
      "labela": null
    }
  ]
}
```

- `predmetIshodiDTOLista` = courses on the programme and their selected IUs.
- `ishodiDTOLista` = programme-level IU list (the legend).

## Tablica 2.1 (save)

```
POST /pokazatelji/tablica2_1/60/{sifraStudProg}
Content-Type: application/json

[
  {"sifPredmet": 245791, "ishodiUcenja": [41978, 41980, 41981]},
  {"sifPredmet": 245792, "ishodiUcenja": []}
]
```

**The POST replaces the whole programme.** Include every course you want to
keep. The response body is empty on success.

## Tablica 2.1 (delete)

```
DELETE /pokazatelji/tablica2_1/60/{sifraStudProg}
```

Clears the whole programme's Tablica 2.1.

## Programme IU list

```
GET /reakreditacija/ishodiUcenja/60/{sifraStudProg}
```

Returns the programme-level IU list (same shape as `ishodiDTOLista`).

## Courses

```
GET /reakreditacija/predmeti/60?sifraStudProg={sifraStudProg}
```

Returns the courses for the programme.

## Save courses on programme

```
POST /reakreditacija/predmetiNaStudProg/60/{sifraStudProg}
```

Used by the UI to attach courses to a programme (not needed for Tablica 2.1
if the courses already exist).

## CSV export endpoints (UI buttons)

```
GET /reakreditacija/predmeti/csv/60/export
GET /reakreditacija/ishodiUcenja/csv/60/export
```

## How the endpoints were found

The SPA bundle is `/assets/index-87dea11b.js`. Searching it for
`tablica2_1` and `saveTablica21Data` gives the action definitions:

```js
zut = e => ht(`/pokazatelji/tablica2_1/${e.sifraPostReak}/${e.sifraStudProg}?jezik=${Wr}`, true)
Tut = e => ta(`/pokazatelji/tablica2_1/${e.sifraPostReak}/${e.sifraStudProg}`, true, e.request)
Nut = e => ma(`/pokazatelji/tablica2_1/${e.sifraPostReak}/${e.sifraStudProg}`, true)
```

where `ht` = GET, `ta` = POST, `ma` = DELETE.

The save payload is built in the `Ybe` component:

```js
C.map(w => ({ sifPredmet: w.key, ishodiUcenja: w.value.map(_ => _.sifIshodUcenja) }))
```

## Notes

- `jezik=hr` returns Croatian descriptions. `jezik=en` returns English.
- The `sifIshodUcenja` ids are internal; `oznIshodUcenja` is the display
  label (IU01, IU02, ...).
- `brojPredmeta` in `ishodiDTOLista` is the number of courses linked to that
  IU (0 when nothing is saved).

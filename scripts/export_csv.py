"""Export ISPiK Tablica 2.1 data to a human-readable CSV.

Columns mirror the source CSV enough to compare:
  sifra_programa|naziv_programa|vrsta_programa|sifPredmet|sifPredmetIzvSustav|
  nazPredmet|oznaka_ishoda|opis_ishoda
"""
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
OUT = os.path.join(DATA, "site_tablica21.csv")


def main():
    with open(os.path.join(DATA, "site_export.json"), encoding="utf-8") as f:
        site = json.load(f)
    rows = []
    for sp in site["study_programs"]:
        t21 = sp["tablica21"]
        iu_by_id = {iu["sifIshodUcenja"]: iu for iu in t21["ishodiDTOLista"]}
        for pr in t21["predmetIshodiDTOLista"]:
            if not pr["ishodiUcenja"]:
                rows.append({
                    "sifra_programa": sp["sifra"],
                    "naziv_programa": sp["nazivHr"],
                    "vrsta_programa": sp["vrstaProgramaHr"],
                    "sifPredmet": pr["sifPredmet"],
                    "sifPredmetIzvSustav": pr["sifPredmetIzvSustav"],
                    "nazPredmet": pr["nazPredmet"],
                    "oznaka_ishoda": "",
                    "opis_ishoda": "",
                })
                continue
            for iu in pr["ishodiUcenja"]:
                full = iu_by_id.get(iu["sifIshodUcenja"], {})
                rows.append({
                    "sifra_programa": sp["sifra"],
                    "naziv_programa": sp["nazivHr"],
                    "vrsta_programa": sp["vrstaProgramaHr"],
                    "sifPredmet": pr["sifPredmet"],
                    "sifPredmetIzvSustav": pr["sifPredmetIzvSustav"],
                    "nazPredmet": pr["nazPredmet"],
                    "oznaka_ishoda": full.get("oznIshodUcenja", ""),
                    "opis_ishoda": full.get("opisIshodUcenja", ""),
                })
    with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=[
            "sifra_programa", "naziv_programa", "vrsta_programa",
            "sifPredmet", "sifPredmetIzvSustav", "nazPredmet",
            "oznaka_ishoda", "opis_ishoda",
        ], delimiter="|")
        w.writeheader()
        w.writerows(rows)
    print("wrote", OUT, "rows", len(rows))


if __name__ == "__main__":
    main()

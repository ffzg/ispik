"""Verify that the site matches the import plan.

Compares data/import_plan.json with a fresh export (data/site_export.json).
Writes data/reports/verify_mismatches.csv and prints a summary.
"""
import csv
import json
import os
import sys
from api import IspikAPI

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
REPORTS = os.path.join(DATA, "reports")


def load(name):
    with open(os.path.join(DATA, name), encoding="utf-8") as f:
        return json.load(f)


def main():
    refresh = "--refresh" in sys.argv
    if refresh:
        import export_site
        export_site.main()
    plan = load("import_plan.json")
    site = load("site_export.json")
    site_by_sifra = {p["sifra"]: p for p in site["study_programs"]}

    mismatches = []
    checked = 0
    for prog_plan in plan["programs"]:
        sifra = prog_plan["sifra"]
        sp = site_by_sifra.get(sifra)
        if not sp:
            continue
        site_pred = {p["sifPredmet"]: p for p in sp["tablica21"]["predmetIshodiDTOLista"]}
        for pr in prog_plan["predmeti"]:
            checked += 1
            sp_pred = site_pred.get(pr["sifPredmet"])
            if not sp_pred:
                mismatches.append({
                    "sifra_programa": sifra,
                    "naziv_programa": prog_plan["nazivHr"],
                    "sifPredmet": pr["sifPredmet"],
                    "sifPredmetIzvSustav": pr["sifPredmetIzvSustav"],
                    "nazPredmet": pr["nazPredmet"],
                    "plan_ishodi": ",".join(map(str, pr["ishodiUcenja"])),
                    "site_ishodi": "MISSING",
                    "razlog": "Predmet nije pronađen na siteu",
                })
                continue
            site_ids = sorted(iu["sifIshodUcenja"] for iu in sp_pred["ishodiUcenja"])
            plan_ids = sorted(pr["ishodiUcenja"])
            if site_ids != plan_ids:
                mismatches.append({
                    "sifra_programa": sifra,
                    "naziv_programa": prog_plan["nazivHr"],
                    "sifPredmet": pr["sifPredmet"],
                    "sifPredmetIzvSustav": pr["sifPredmetIzvSustav"],
                    "nazPredmet": pr["nazPredmet"],
                    "plan_ishodi": ",".join(map(str, plan_ids)),
                    "site_ishodi": ",".join(map(str, site_ids)),
                    "razlog": "Razlika između plana i sitea",
                })
    os.makedirs(REPORTS, exist_ok=True)
    out = os.path.join(REPORTS, "verify_mismatches.csv")
    with open(out, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=[
            "sifra_programa", "naziv_programa", "sifPredmet",
            "sifPredmetIzvSustav", "nazPredmet", "plan_ishodi",
            "site_ishodi", "razlog",
        ], delimiter="|")
        w.writeheader()
        w.writerows(mismatches)
    print(f"checked {checked} predmeti, mismatches {len(mismatches)}")
    print("wrote", out)


if __name__ == "__main__":
    main()

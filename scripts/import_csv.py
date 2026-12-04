"""Import the CSV-derived plan into ISPiK Tablica 2.1.

Usage:
  python3 import_csv.py                 # dry-run: print what would be saved
  python3 import_csv.py --apply         # actually POST to ISPiK
  python3 import_csv.py --apply --only 1993,4073
  python3 import_csv.py --apply --skip-empty

The save endpoint replaces the whole program's Tablica 2.1, so the payload
includes every site predmet. Predmeti not in the plan keep their current
outcomes (usually empty).
"""
import argparse
import json
import os
import sys
from api import IspikAPI

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")


def load(name):
    with open(os.path.join(DATA, name), encoding="utf-8") as f:
        return json.load(f)


def build_payload(prog_plan, site_prog, skip_empty=False):
    """Build the POST payload for one program."""
    plan_by_predmet = {p["sifPredmet"]: p for p in prog_plan["predmeti"]}
    payload = []
    for pr in site_prog["tablica21"]["predmetIshodiDTOLista"]:
        sif = pr["sifPredmet"]
        if sif in plan_by_predmet:
            outcomes = plan_by_predmet[sif]["ishodiUcenja"]
        else:
            outcomes = [iu["sifIshodUcenja"] for iu in pr["ishodiUcenja"]]
        if skip_empty and not outcomes:
            continue
        payload.append({"sifPredmet": sif, "ishodiUcenja": outcomes})
    return payload


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true", help="actually save to ISPiK")
    ap.add_argument("--only", default="", help="comma-separated program sifra list")
    ap.add_argument("--skip-empty", action="store_true",
                    help="omit predmeti with no outcomes from the payload")
    args = ap.parse_args()

    plan = load("import_plan.json")
    site = load("site_export.json")
    site_by_sifra = {p["sifra"]: p for p in site["study_programs"]}
    only = {int(x) for x in args.only.split(",") if x.strip()} if args.only else None

    api = IspikAPI() if args.apply else None
    total_pred = 0
    total_out = 0
    for prog_plan in plan["programs"]:
        sifra = prog_plan["sifra"]
        if only and sifra not in only:
            continue
        site_prog = site_by_sifra.get(sifra)
        if not site_prog:
            print(f"SKIP {sifra}: not in site export", file=sys.stderr)
            continue
        payload = build_payload(prog_plan, site_prog, args.skip_empty)
        n_pred = len(payload)
        n_out = sum(len(p["ishodiUcenja"]) for p in payload)
        total_pred += n_pred
        total_out += n_out
        print(f"{'APPLY' if args.apply else 'DRY'} {sifra} {prog_plan['nazivHr']} "
              f"({prog_plan['vrstaProgramaHr']}): {n_pred} predmeta, {n_out} ishoda")
        if args.apply:
            try:
                api.save_tablica21(sifra, payload)
                print(f"  saved {sifra}")
            except Exception as e:
                print(f"  ERROR saving {sifra}: {e}", file=sys.stderr)
    print(f"TOTAL: {total_pred} predmeta, {total_out} ishoda")


if __name__ == "__main__":
    main()

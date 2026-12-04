"""Export current ISPiK Tablica 2.1 data for all study programs to data/site_export.json."""
import json
import os
import sys
from api import IspikAPI

OUT = os.path.join(os.path.dirname(__file__), "..", "data", "site_export.json")


def main():
    api = IspikAPI()
    progs = api.study_programs()
    out = {"post_reak": api.post_reak, "study_programs": []}
    for i, p in enumerate(progs, 1):
        sifra = p["sifra"]
        try:
            t = api.tablica21(sifra)
        except Exception as e:
            print(f"[{i}/{len(progs)}] {sifra} {p['nazivHr']}: ERROR {e}", file=sys.stderr)
            continue
        out["study_programs"].append({
            "sifra": sifra,
            "nazivHr": p["nazivHr"],
            "vrstaProgramaHr": p["vrstaProgramaHr"],
            "jednopredmetni": p["jednopredmetni"],
            "sifraUpisnikUSP": p["sifraUpisnikUSP"],
            "sifraZapisUSP": p["sifraZapisUSP"],
            "tablica21": t,
        })
        print(f"[{i}/{len(progs)}] {sifra} {p['nazivHr']}: "
              f"{len(t['predmetIshodiDTOLista'])} predmeta, "
              f"{len(t['ishodiDTOLista'])} ishoda")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print("wrote", OUT)


if __name__ == "__main__":
    main()

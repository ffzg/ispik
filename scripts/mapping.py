"""Map CSV study programs to ISPiK study programs and build the import plan.

Matching strategy:
  1. Study program: base name + level + predmetnost.
  2. Predmet: by ISVU code (sifPredmetIzvSustav) within the matching CSV group(s).
  3. Outcome: exact normalized text first, then case-insensitive + trailing
     punctuation tolerant. Ambiguous matches are reported.
"""
import csv
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CSV_PATH = os.path.join(ROOT, "03 Matrica ishoda.csv")
SITE_PATH = os.path.join(ROOT, "data", "site_export.json")

LEVEL_MAP = {
    "Prijediplomski": "Sveučilišni prijediplomski studij",
    "Diplomski": "Sveučilišni diplomski studij",
    "Integrirani prijediplomski i diplomski": "Sveučilišni integrirani prijediplomski i diplomski studij",
}


def csv_base_name(name):
    for sep in [", smjer", "; smjer"]:
        if sep in name:
            return name.split(sep)[0].strip()
    return name.strip()


def site_base_name(name):
    n = name.strip()
    for suffix in [" (dvopredmetni studij)", " (dvopredmetni)", " (jednopredmetni)", " - dvopredmetni"]:
        if n.endswith(suffix):
            n = n[: -len(suffix)].strip()
    return n


def norm(s):
    return re.sub(r"\s+", " ", (s or "").strip())


def norm_ci(s):
    """Case-insensitive, trailing-punctuation tolerant key."""
    s = norm(s).lower()
    s = s.rstrip(" .;:")
    return s


def load_csv():
    with open(CSV_PATH, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter="|"))


def load_site():
    with open(SITE_PATH, encoding="utf-8") as f:
        return json.load(f)


def csv_groups(rows):
    groups = {}
    for x in rows:
        key = (csv_base_name(x["nazivStudijskogPrograma"]), x["razina"], x["predmetnost"])
        groups.setdefault(key, []).append(x)
    return groups


def match_site_to_csv(site_prog, groups):
    base = site_base_name(site_prog["nazivHr"])
    level = site_prog["vrstaProgramaHr"]
    predmetnost = "Jednopredmetni" if site_prog["jednopredmetni"] else "Dvopredmetni"
    matches = []
    for (gbase, grazina, gpred) in groups:
        if gbase != base:
            continue
        if LEVEL_MAP.get(grazina) != level:
            continue
        if gpred != predmetnost:
            continue
        matches.append((gbase, grazina, gpred))
    return matches


def build_iu_index(ishodi):
    """Build exact and case-insensitive indexes for the site IU list."""
    exact = {}
    ci = {}
    for iu in ishodi:
        d = norm(iu["opisIshodUcenja"])
        exact.setdefault(d, []).append(iu)
        ci.setdefault(norm_ci(d), []).append(iu)
    return exact, ci


def resolve_outcome(desc, exact, ci):
    """Return (iu, match_type) or (None, reason)."""
    d = norm(desc)
    if d in exact:
        return exact[d][0], "exact"
    k = norm_ci(desc)
    if k in ci:
        cands = ci[k]
        # prefer candidate whose original case matches the CSV description
        for c in cands:
            if norm(c["opisIshodUcenja"]) == d:
                return c, "exact"
        return cands[0], "case-insensitive"
    return None, "unmatched"


def build_plan():
    rows = load_csv()
    site = load_site()
    groups = csv_groups(rows)

    group_by_predmet = {}
    for key, grp in groups.items():
        idx = {}
        for x in grp:
            idx.setdefault(x["sifraPredmetaISVU"], []).append(x)
        group_by_predmet[key] = idx

    plan = {"post_reak": site["post_reak"], "programs": []}
    unmatched_site = []
    for sp in site["study_programs"]:
        matches = match_site_to_csv(sp, groups)
        if not matches:
            unmatched_site.append(sp)
            continue
        t21 = sp["tablica21"]
        exact, ci = build_iu_index(t21["ishodiDTOLista"])
        prog_plan = {
            "sifra": sp["sifra"],
            "nazivHr": sp["nazivHr"],
            "vrstaProgramaHr": sp["vrstaProgramaHr"],
            "jednopredmetni": sp["jednopredmetni"],
            "csv_groups": [list(m) for m in matches],
            "predmeti": [],
            "unmatched_outcomes": [],
            "ambiguous_outcomes": [],
            "missing_predmeti": [],
        }
        for pr in t21["predmetIshodiDTOLista"]:
            code = pr["sifPredmetIzvSustav"]
            csv_rows = []
            for key in matches:
                csv_rows.extend(group_by_predmet[key].get(code, []))
            if not csv_rows:
                prog_plan["missing_predmeti"].append({
                    "sifPredmet": pr["sifPredmet"],
                    "sifPredmetIzvSustav": code,
                    "nazPredmet": pr["nazPredmet"],
                })
                continue
            descs = []
            seen = set()
            for x in csv_rows:
                d = norm(x["opisIshodaUcenja_HR"])
                if d not in seen:
                    seen.add(d)
                    descs.append(d)
            iu_ids = []
            for d in descs:
                iu, how = resolve_outcome(d, exact, ci)
                if iu is None:
                    prog_plan["unmatched_outcomes"].append({
                        "sifPredmet": pr["sifPredmet"],
                        "sifPredmetIzvSustav": code,
                        "opis": d,
                    })
                else:
                    if how == "case-insensitive":
                        prog_plan["ambiguous_outcomes"].append({
                            "sifPredmet": pr["sifPredmet"],
                            "sifPredmetIzvSustav": code,
                            "opis_csv": d,
                            "oznaka": iu["oznIshodUcenja"],
                            "opis_site": norm(iu["opisIshodUcenja"]),
                            "match": how,
                        })
                    iu_ids.append(iu["sifIshodUcenja"])
            prog_plan["predmeti"].append({
                "sifPredmet": pr["sifPredmet"],
                "sifPredmetIzvSustav": code,
                "nazPredmet": pr["nazPredmet"],
                "ishodiUcenja": sorted(set(iu_ids)),
                "csv_outcome_count": len(descs),
            })
        plan["programs"].append(prog_plan)

    return plan, unmatched_site


if __name__ == "__main__":
    plan, unmatched = build_plan()
    out = os.path.join(ROOT, "data", "import_plan.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(plan, f, ensure_ascii=False, indent=2)
    print("matched programs:", len(plan["programs"]))
    print("unmatched site programs:", len(unmatched))
    total_pred = sum(len(p["predmeti"]) for p in plan["programs"])
    total_missing = sum(len(p["missing_predmeti"]) for p in plan["programs"])
    total_unmatched_out = sum(len(p["unmatched_outcomes"]) for p in plan["programs"])
    total_ambig = sum(len(p["ambiguous_outcomes"]) for p in plan["programs"])
    print("predmeti to fill:", total_pred)
    print("predmeti missing from CSV:", total_missing)
    print("unmatched outcomes:", total_unmatched_out)
    print("case-insensitive matches:", total_ambig)
    print("wrote", out)

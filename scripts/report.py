"""Generate human-review reports for unmatched/error cases.

Reads data/import_plan.json and data/site_export.json and writes CSV reports
plus a Markdown summary into data/reports/.
"""
import csv
import json
import os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
REPORTS = os.path.join(DATA, "reports")


def load(name):
    with open(os.path.join(DATA, name), encoding="utf-8") as f:
        return json.load(f)


def write_csv(path, fieldnames, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, delimiter="|")
        w.writeheader()
        for r in rows:
            w.writerow(r)


def main():
    plan = load("import_plan.json")
    site = load("site_export.json")
    os.makedirs(REPORTS, exist_ok=True)

    # 1. Site programs with no CSV match
    matched_sifre = {p["sifra"] for p in plan["programs"]}
    unmatched_programs = []
    for sp in site["study_programs"]:
        if sp["sifra"] not in matched_sifre:
            unmatched_programs.append({
                "sifra": sp["sifra"],
                "nazivHr": sp["nazivHr"],
                "vrstaProgramaHr": sp["vrstaProgramaHr"],
                "jednopredmetni": sp["jednopredmetni"],
                "sifraUpisnikUSP": sp["sifraUpisnikUSP"],
                "sifraZapisUSP": sp["sifraZapisUSP"],
                "broj_predmeta": len(sp["tablica21"]["predmetIshodiDTOLista"]),
                "broj_ishoda": len(sp["tablica21"]["ishodiDTOLista"]),
                "razlog": "Nema odgovarajuće grupe u CSV-u (doktorski/specijalistički ili drugi naziv)",
            })
    write_csv(os.path.join(REPORTS, "unmatched_programs.csv"),
              ["sifra", "nazivHr", "vrstaProgramaHr", "jednopredmetni",
               "sifraUpisnikUSP", "sifraZapisUSP", "broj_predmeta", "broj_ishoda", "razlog"],
              unmatched_programs)

    # 2. Placeholder / empty IU lists (cannot map outcomes)
    placeholder = []
    for sp in site["study_programs"]:
        ius = sp["tablica21"]["ishodiDTOLista"]
        if len(ius) <= 1:
            placeholder.append({
                "sifra": sp["sifra"],
                "nazivHr": sp["nazivHr"],
                "vrstaProgramaHr": sp["vrstaProgramaHr"],
                "broj_ishoda": len(ius),
                "opisi": " ; ".join(i["opisIshodUcenja"] for i in ius),
                "razlog": "IU lista je prazna ili sadrži samo placeholder",
            })
    write_csv(os.path.join(REPORTS, "placeholder_iu_programs.csv"),
              ["sifra", "nazivHr", "vrstaProgramaHr", "broj_ishoda", "opisi", "razlog"],
              placeholder)

    # 3. Missing predmeti (site predmet not found in matching CSV group)
    missing_predmeti = []
    for p in plan["programs"]:
        for m in p["missing_predmeti"]:
            missing_predmeti.append({
                "sifra_programa": p["sifra"],
                "naziv_programa": p["nazivHr"],
                "vrsta_programa": p["vrstaProgramaHr"],
                "sifPredmet": m["sifPredmet"],
                "sifPredmetIzvSustav": m["sifPredmetIzvSustav"],
                "nazPredmet": m["nazPredmet"],
                "razlog": "Predmet nije u CSV grupi za ovaj studijski program",
            })
    write_csv(os.path.join(REPORTS, "missing_predmeti.csv"),
              ["sifra_programa", "naziv_programa", "vrsta_programa",
               "sifPredmet", "sifPredmetIzvSustav", "nazPredmet", "razlog"],
              missing_predmeti)

    # 4. Unmatched outcomes (CSV outcome description not in site IU list)
    unmatched_outcomes = []
    for p in plan["programs"]:
        for u in p["unmatched_outcomes"]:
            unmatched_outcomes.append({
                "sifra_programa": p["sifra"],
                "naziv_programa": p["nazivHr"],
                "vrsta_programa": p["vrstaProgramaHr"],
                "sifPredmet": u["sifPredmet"],
                "sifPredmetIzvSustav": u["sifPredmetIzvSustav"],
                "opis_ishoda_csv": u["opis"],
                "razlog": "Opis ishoda iz CSV-a nema podudaranje u IU listi programa",
            })
    write_csv(os.path.join(REPORTS, "unmatched_outcomes.csv"),
              ["sifra_programa", "naziv_programa", "vrsta_programa",
               "sifPredmet", "sifPredmetIzvSustav", "opis_ishoda_csv", "razlog"],
              unmatched_outcomes)

    # 5. Ambiguous (case-insensitive) matches
    ambiguous = []
    for p in plan["programs"]:
        for a in p["ambiguous_outcomes"]:
            ambiguous.append({
                "sifra_programa": p["sifra"],
                "naziv_programa": p["nazivHr"],
                "vrsta_programa": p["vrstaProgramaHr"],
                "sifPredmet": a["sifPredmet"],
                "sifPredmetIzvSustav": a["sifPredmetIzvSustav"],
                "oznaka": a["oznaka"],
                "opis_csv": a["opis_csv"],
                "opis_site": a["opis_site"],
                "match": a["match"],
            })
    write_csv(os.path.join(REPORTS, "ambiguous_outcomes.csv"),
              ["sifra_programa", "naziv_programa", "vrsta_programa",
               "sifPredmet", "sifPredmetIzvSustav", "oznaka", "opis_csv",
               "opis_site", "match"],
              ambiguous)

    # 6. Predmeti with zero outcomes after mapping
    zero_outcomes = []
    for p in plan["programs"]:
        for pr in p["predmeti"]:
            if not pr["ishodiUcenja"]:
                zero_outcomes.append({
                    "sifra_programa": p["sifra"],
                    "naziv_programa": p["nazivHr"],
                    "vrsta_programa": p["vrstaProgramaHr"],
                    "sifPredmet": pr["sifPredmet"],
                    "sifPredmetIzvSustav": pr["sifPredmetIzvSustav"],
                    "nazPredmet": pr["nazPredmet"],
                    "csv_outcome_count": pr["csv_outcome_count"],
                    "razlog": "CSV ima ishode, ali nijedan se ne podudara s IU listom",
                })
    write_csv(os.path.join(REPORTS, "zero_outcomes.csv"),
              ["sifra_programa", "naziv_programa", "vrsta_programa",
               "sifPredmet", "sifPredmetIzvSustav", "nazPredmet",
               "csv_outcome_count", "razlog"],
              zero_outcomes)

    # 7. Summary
    total_pred = sum(len(p["predmeti"]) for p in plan["programs"])
    total_missing = len(missing_predmeti)
    total_unmatched_out = len(unmatched_outcomes)
    total_ambig = len(ambiguous)
    total_zero = len(zero_outcomes)
    lines = []
    lines.append("# ISPiK import: unmatched/error report\n")
    lines.append("Generated from `data/import_plan.json` and `data/site_export.json`.\n")
    lines.append("## Summary\n")
    lines.append(f"- Matched study programs: **{len(plan['programs'])}**")
    lines.append(f"- Unmatched site study programs: **{len(unmatched_programs)}**")
    lines.append(f"- Programs with empty/placeholder IU list: **{len(placeholder)}**")
    lines.append(f"- Predmeti to fill (matched): **{total_pred}**")
    lines.append(f"- Missing predmeti (not in CSV group): **{total_missing}**")
    lines.append(f"- Unmatched CSV outcomes: **{total_unmatched_out}**")
    lines.append(f"- Case-insensitive (ambiguous) matches: **{total_ambig}**")
    lines.append(f"- Predmeti with zero mapped outcomes: **{total_zero}**")
    # current site state
    total_site_pred = 0
    filled_site_pred = 0
    total_site_out = 0
    for sp in site["study_programs"]:
        for pr in sp["tablica21"]["predmetIshodiDTOLista"]:
            total_site_pred += 1
            if pr["ishodiUcenja"]:
                filled_site_pred += 1
                total_site_out += len(pr["ishodiUcenja"])
    lines.append("")
    lines.append("## Current site state (from site_export.json)\n")
    lines.append(f"- Total site courses: **{total_site_pred}**")
    lines.append(f"- Courses with at least one outcome: **{filled_site_pred}**")
    lines.append(f"- Courses still empty: **{total_site_pred - filled_site_pred}**")
    lines.append(f"- Outcome links saved: **{total_site_out}**")
    lines.append("")
    lines.append("## Reports\n")
    lines.append("- `unmatched_programs.csv` — site programs with no CSV match")
    lines.append("- `placeholder_iu_programs.csv` — programs whose IU list is empty or a placeholder")
    lines.append("- `missing_predmeti.csv` — site predmeti not found in the matching CSV group")
    lines.append("- `unmatched_outcomes.csv` — CSV outcome descriptions not found in the site IU list")
    lines.append("- `ambiguous_outcomes.csv` — case-insensitive matches that need review")
    lines.append("- `zero_outcomes.csv` — predmeti that would be saved with an empty outcome list")
    lines.append("- `unique_unmatched_outcomes.csv` — unmatched outcomes grouped by description")
    lines.append("- `site_only_outcomes.csv` — site IU entries with no CSV match")
    lines.append("- `shared_missing_predmeti.csv` — missing courses grouped by course code")
    lines.append("")
    lines.append("## Programs with empty/placeholder IU list\n")
    for r in placeholder:
        lines.append(f"- {r['sifra']} {r['nazivHr']} ({r['vrstaProgramaHr']}): {r['broj_ishoda']} IU")
    lines.append("")
    lines.append("## Programs with most missing predmeti\n")
    by_prog = Counter(r["sifra_programa"] for r in missing_predmeti)
    for sifra, n in by_prog.most_common(15):
        name = next((p["nazivHr"] for p in plan["programs"] if p["sifra"] == sifra), "")
        lines.append(f"- {sifra} {name}: {n}")
    lines.append("")
    lines.append("## Programs with most unmatched outcomes\n")
    by_prog2 = Counter(r["sifra_programa"] for r in unmatched_outcomes)
    for sifra, n in by_prog2.most_common(15):
        name = next((p["nazivHr"] for p in plan["programs"] if p["sifra"] == sifra), "")
        lines.append(f"- {sifra} {name}: {n}")
    with open(os.path.join(REPORTS, "summary.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print("wrote reports to", REPORTS)
    print("unmatched programs:", len(unmatched_programs))
    print("placeholder IU programs:", len(placeholder))
    print("missing predmeti:", total_missing)
    print("unmatched outcomes:", total_unmatched_out)
    print("ambiguous outcomes:", total_ambig)
    print("zero outcomes:", total_zero)


def extra_reports():
    """Additional cross-cutting reports for human review."""
    import csv as _csv
    from collections import defaultdict

    plan = load("import_plan.json")
    site = load("site_export.json")

    # unique unmatched outcomes with counts
    counts = defaultdict(lambda: {"count": 0, "programs": set(), "predmeti": set()})
    for p in plan["programs"]:
        for u in p["unmatched_outcomes"]:
            c = counts[u["opis"]]
            c["count"] += 1
            c["programs"].add(f"{p['sifra']} {p['nazivHr']}")
            c["predmeti"].add(u["sifPredmetIzvSustav"])
    rows = []
    for opis, c in sorted(counts.items(), key=lambda kv: -kv[1]["count"]):
        rows.append({
            "opis_ishoda_csv": opis,
            "broj_pojavljivanja": c["count"],
            "broj_programa": len(c["programs"]),
            "programi": "; ".join(sorted(c["programs"])),
            "predmeti": "; ".join(sorted(c["predmeti"])),
        })
    write_csv(os.path.join(REPORTS, "unique_unmatched_outcomes.csv"),
              ["opis_ishoda_csv", "broj_pojavljivanja", "broj_programa",
               "programi", "predmeti"], rows)

    # site-only IU descriptions (not present in CSV for matched programs)
    import csv as _csv
    import re as _re
    csv_path = os.path.join(ROOT, "03 Matrica ishoda.csv")
    with open(csv_path, encoding="utf-8-sig", newline="") as f:
        csv_rows = list(_csv.DictReader(f, delimiter="|"))

    def _base(n):
        for sep in [", smjer", "; smjer"]:
            if sep in n:
                return n.split(sep)[0].strip()
        return n.strip()

    def _norm(s):
        return _re.sub(r"\s+", " ", (s or "").strip()).lower().rstrip(" .;:")

    # CSV descriptions per (base, razina, predmetnost)
    csv_desc = defaultdict(set)
    for x in csv_rows:
        key = (_base(x["nazivStudijskogPrograma"]), x["razina"], x["predmetnost"])
        csv_desc[key].add(_norm(x["opisIshodaUcenja_HR"]))

    site_only = []
    for p in plan["programs"]:
        sp = next((x for x in site["study_programs"] if x["sifra"] == p["sifra"]), None)
        if not sp:
            continue
        # union of CSV descriptions across matching groups
        descs = set()
        for g in p["csv_groups"]:
            descs |= csv_desc.get(tuple(g), set())
        for iu in sp["tablica21"]["ishodiDTOLista"]:
            if _norm(iu["opisIshodUcenja"]) not in descs:
                site_only.append({
                    "sifra_programa": p["sifra"],
                    "naziv_programa": p["nazivHr"],
                    "oznaka": iu["oznIshodUcenja"],
                    "opis_ishoda_site": iu["opisIshodUcenja"],
                    "broj_predmeta": iu.get("brojPredmeta", 0),
                    "razlog": "IU na siteu nema podudaranje u CSV-u za ovaj program",
                })
    write_csv(os.path.join(REPORTS, "site_only_outcomes.csv"),
              ["sifra_programa", "naziv_programa", "oznaka",
               "opis_ishoda_site", "broj_predmeta", "razlog"], site_only)

    # shared missing predmeti grouped by course code
    missing_rows = []
    for p in plan["programs"]:
        for m in p["missing_predmeti"]:
            missing_rows.append((m["sifPredmetIzvSustav"], m["nazPredmet"],
                                 f"{p['sifra']} {p['nazivHr']}"))
    grouped = defaultdict(lambda: {"nazPredmet": "", "programs": set()})
    for code, name, prog in missing_rows:
        g = grouped[code]
        g["nazPredmet"] = name
        g["programs"].add(prog)
    shared = []
    for code, g in sorted(grouped.items(), key=lambda kv: -len(kv[1]["programs"])):
        shared.append({
            "sifPredmetIzvSustav": code,
            "nazPredmet": g["nazPredmet"],
            "broj_programa": len(g["programs"]),
            "programi": "; ".join(sorted(g["programs"])),
        })
    write_csv(os.path.join(REPORTS, "shared_missing_predmeti.csv"),
              ["sifPredmetIzvSustav", "nazPredmet", "broj_programa", "programi"],
              shared)

    print("extra reports: unique_unmatched_outcomes.csv, site_only_outcomes.csv, shared_missing_predmeti.csv")


if __name__ == "__main__":
    main()
    extra_reports()

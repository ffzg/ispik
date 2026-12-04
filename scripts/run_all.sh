#!/usr/bin/env bash
# Full workflow: export -> plan -> reports -> dry-run -> apply -> verify.
set -euo pipefail
cd "$(dirname "$0")"

echo "== export site =="
python3 export_site.py

echo "== build plan =="
python3 mapping.py

echo "== reports =="
python3 report.py

echo "== dry-run =="
python3 import_csv.py

if [[ "${1:-}" == "--apply" ]]; then
  echo "== apply =="
  python3 import_csv.py --apply
  echo "== re-export =="
  python3 export_site.py
  echo "== verify =="
  python3 verify.py
fi

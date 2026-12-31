#!/usr/bin/env bash
# Contrôles du dépôt, lancés par Baguette : les programmes se lisent, et les archives sont complètes.
set -euo pipefail
cd "$(dirname "$0")/.."

for programme in ./*.py tools/*.py; do
    python3 -c 'import ast, sys; ast.parse(open(sys.argv[1], encoding="utf-8").read(), sys.argv[1])' "$programme"
done
python3 tools/verifier.py

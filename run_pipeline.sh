#!/usr/bin/env bash
set -euo pipefail

echo "═══════════════════════════════════════════════"
echo "  Syracuse Vacant Properties — Full Pipeline"
echo "═══════════════════════════════════════════════"
echo

echo "Step 1/4 — Cleaning raw data …"
python src/process_data.py

echo "Step 2/4 — Running analysis and generating charts …"
python src/analyze_data.py

echo "Step 3/4 — Building stakeholder report …"
python src/build_report.py

echo "Step 4/4 — Running tests …"
python -m pytest tests/ -v --tb=short

echo
echo "═══════════════════════════════════════════════"
echo "  ✓ Pipeline complete. See outputs/ for results."
echo "═══════════════════════════════════════════════"

#!/bin/bash
# Builds dist/comparison.zip for upload at claude.ai → Settings → Capabilities → Skills
set -e
cd "$(dirname "$0")"
python3 comparison/scripts/build_sheet.py --example > /tmp/_cmp_example.json
python3 comparison/scripts/build_sheet.py --input /tmp/_cmp_example.json --output /tmp/_cmp_test.xlsx >/dev/null
mkdir -p dist
rm -f dist/comparison.zip
zip -rq dist/comparison.zip comparison -x '*/__pycache__/*' '*.pyc'
echo "Built dist/comparison.zip (self-test passed)"
unzip -l dist/comparison.zip

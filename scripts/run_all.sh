#!/usr/bin/env bash
# Reproduce scenario outputs + controls and verify digests.
# Pinned-source checks need a postfiatd checkout at the pinned commit:
#   python3 scripts/ci_check.py --pinned-src <checkout>
set -euo pipefail
cd "$(dirname "$0")/.."
python3 scripts/simulator.py
python3 scripts/build_controls.py
python3 scripts/verify_digests.py

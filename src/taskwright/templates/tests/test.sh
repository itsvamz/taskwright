#!/bin/bash
# Harbor verifier entrypoint. All logic lives in run_tests.py (stdlib + pytest only).
set -uo pipefail
mkdir -p /logs/verifier
python3 /tests/run_tests.py || echo 0 > /logs/verifier/reward.txt

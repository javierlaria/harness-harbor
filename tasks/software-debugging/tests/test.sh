#!/usr/bin/env bash
set -u

mkdir -p /logs/verifier
if PYTHONPATH=/workspace pytest -v /tests/test_state.py; then
    echo "1.0" > /logs/verifier/reward.txt
else
    echo "0.0" > /logs/verifier/reward.txt
fi

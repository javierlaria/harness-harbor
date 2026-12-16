set -u

mkdir -p /logs/verifier

if pytest -v /tests/test_state.py; then
    echo "1.0" > logs/verifier/reward.txt
else
    echo "0.0" > /logs/verifier/reward.txt
fi
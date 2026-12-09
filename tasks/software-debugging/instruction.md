# Software-Debugging

The `harbor` Python package in `/workspace/harbor` is a small in-memory inventory
service. Your task is to debug the codebase so that its behavior, public API,
typing, and serialization satisfy the test suite.

Read the examples in `/workspace/examples.md` and inspect the implementation.
Do not weaken, delete, or bypass tests. Do not hard-code test-specific outputs.
Preserve the documented public API and implement the intended general behavior.

Run the checks with:

```bash
PYTHONPATH=/workspace pytest -v /tests/test_state.py
```

The package must remain importable as `harbor`. All stock quantities and prices
are integers; prices are expressed in cents. SKU matching and text search are
case-insensitive. Mutations must be validated and must not partially update
state when rejected.

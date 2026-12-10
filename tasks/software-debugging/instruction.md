# Software-Debugging

The `inventory` Python package in `/app/inventory` is a small in-memory inventory
service. Your task is to debug the codebase so that its behavior, public API,
typing, and serialization are working properly.

Do not hard-code test-specific outputs.
Preserve the documented public API and implement the intended general behavior.

The package must remain importable as `inventory`. All stock quantities and prices
are integers; prices are expressed in cents. SKU matching and text search are
case-insensitive. Mutations must be validated and must not partially update
state when rejected.

Your python environment is python3.

# Software-Debugging

The `inventory` Python package in `/app/inventory` is a small in-memory inventory
service. Your task is to debug the codebase so that its behavior, public API,
typing, and serialization are working properly.

Read the examples in `/app/examples.md` and inspect the implementation.
Do not hard-code test-specific outputs based on the examples.
Preserve the documented public API and implement the intended general behavior.

The package must remain importable as `inventory`. All stock quantities and prices
are integers; prices are expressed in cents. SKU matching and text search are
case-insensitive. Mutations must be validated and must not partially update
state when rejected.

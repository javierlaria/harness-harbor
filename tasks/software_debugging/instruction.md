The `inventory` Python package in `/app/inventory` is a small in-memory inventory
service. Your task is to debug the codebase so that its behavior, public API,
typing, and serialization are working properly.

Do not hard-code test-specific outputs.
Preserve the documented public API and implement the intended general behavior.

The package must remain importable as `inventory`. 
Additional behavioral requirements:

- Normalize SKUs by stripping surrounding whitespace and applying
  case folding. Reject empty or non-string SKUs.
- Preserve item names' original casing while stripping surrounding
  whitespace. Reject empty or non-string names.
- Item objects must be immutable and use slots.
- Search must perform case-insensitive substring matching against
  both SKU and item name. An empty or whitespace-only query returns
  all items in the normal list ordering.
- The minimum-availability filter is inclusive: items are included
  when available stock is greater than or equal to the threshold.
- Listing supports SKU, name, and price sorting, with deterministic
  tie-breaking and optional descending order.
- Releasing stock must not exceed the quantity currently reserved.
- Serialization and deserialization must preserve all item fields,
  including reservations, and validate the complete payload, rejecting them if empty, and raising ValidationError when necessary.

Your python environment is python3.

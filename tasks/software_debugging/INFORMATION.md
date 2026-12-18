# Software Debugging

This task requires models to read a small codebase, debug for errors and fix the errors.


### Environment

The environment contains an /app workspace, which is where the codebase is contained. The Docker container is a python 3.12 environment. It will have this same codebase to work with, ignoring the original folder where the original functional codebase is saved.

#### Codebase

The codebase is a typed inventory, full of decorators, datatypes and classes that the model must identify, recognise and fix whenever required. The inventory allows for items to be initialized with a SKU (Stock-Keeping Unit). It handles duplicates, errors, and mismatches, allowing the items to be handled both via the reserved and in hand, checking for any numbers that might be out of place. It comes as well with its own error types to raise whenever necessary.

#### Examples

The series of examples are there to aid the model when using the few-shot technique. Since the task is code oriented, not logic oriented What it needs as examples are the functionality expected from the code, and how it will be evaluated. So there are 4 examples that show the usage of the Inventory class.

#### Additional instructions

Contains more specific instructions and guides to work the problem.

#### Dockerfile 

The Dockerfile sets up the environment in python 3.12, copies the codebase and examples and installs pytest 8.3.5 which I (harbor) use to run the tests

### Tests

The tests file checks all these functionalities:

1. All classes required are in the code
2. Inventories are properly populated
3. Adding and getting items from the Inventory works 
4. Case sensisivity
5. Invalid cases (marks based on the number of ValidationErrors, less is better, 5 marks)
6. Missing items -> ItemNotFoundError
7. Availability and reserved items functinoality
8. Release and restock functionality
9. Positive integer requirements
10. Case sensitive searching plus identifier matching (marks per ValidationError, 4 marks)
11. Deterministic search filters
12. Removal and reservation are separated
13. Serialization restores properly
14. Invalid item /s management on restore (mark per ValidationError, 5 marks)
15. Items are slotted and immutable classes
16. Annotations for each method

By itself the code already passes 9 of the 25 tests:

```sh
test_add_and_get_normalize_sku_and_preserve_name FAILED               [  4%]
test_duplicate_sku_is_case_insensitive_and_non_mutating FAILED        [  8%]
test_add_rejects_invalid_values[-1-1] PASSED                          [ 12%]
test_add_rejects_invalid_values[ok--1-1] PASSED                       [ 16%]
test_add_rejects_invalid_values[ok-1--1] PASSED                       [ 20%]
test_add_rejects_invalid_values[ok-True-1] PASSED                     [ 24%]
test_add_rejects_invalid_values[ok-1-True] PASSED                     [ 28%]
test_missing_sku_raises_specific_key_error FAILED                     [ 32%]
test_available_stock_and_reservation_boundaries FAILED                [ 36%]
test_release_and_restock FAILED                                       [ 40%]
test_stock_mutators_require_positive_integer[0] FAILED                [ 44%]
test_stock_mutators_require_positive_integer[-1] FAILED               [ 48%]
test_stock_mutators_require_positive_integer[True] FAILED             [ 52%]
test_stock_mutators_require_positive_integer[1.5] FAILED              [ 56%]
test_search_is_case_insensitive_and_matches_sku_or_name FAILED        [ 60%]
test_list_filters_and_sorts_deterministically FAILED                  [ 64%]
test_remove_refuses_active_reservations FAILED                        [ 68%]
test_round_trip_serialization_includes_reservations FAILED            [ 72%]
test_from_dict_rejects_invalid_payload[payload0] FAILED               [ 76%]
test_from_dict_rejects_invalid_payload[payload1] PASSED               [ 80%]
test_from_dict_rejects_invalid_payload[payload2] PASSED               [ 84%]
test_from_dict_rejects_invalid_payload[payload3] PASSED               [ 88%]
test_from_dict_rejects_invalid_payload[payload4] PASSED               [ 92%]
test_item_is_immutable_and_slotted FAILED                             [ 96%]
test_public_api_has_type_annotations FAILED                           [100%]
```
### Solution

The solution is the fixed codebase.
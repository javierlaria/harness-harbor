# Software Debugging

This task requires models to read a small codebase, debug for errors and fix the errors.


### Environment

The environment contains an /app workspace, which is where the codebase is contained. The Docker container is a python 3.12 environment. It will have this same codebase to work with, ignoring the original folder where the original functional codebase is saved.

#### Codebase

The codebase is a typed inventory, full of decorators, datatypes and classes that the model must identify, recognise and fix whenever required. The inventory allows for items to be initialized with a SKU (Stock-Keeping Unit). It handles duplicates, errors, and mismatches, allowing the items to be handled both via the reserved and in hand, checking for any numbers that might be out of place. It comes as well with its own error types to raise whenever necessary.

#### Examples

The series of examples are there to aid the model when using the few-shot technique. Since the task is code oriented, not logic oriented What it needs as examples are the functionality expected from the code, and how it will be evaluated. So there are 4 examples that show the usage of the Inventory class.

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

### Solution

The solution is the fixed codebase.
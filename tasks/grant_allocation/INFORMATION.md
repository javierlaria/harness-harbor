# Grant Allocation

This task requires models to read a policy, and apply it to grant prizes based on the information in a csv file. It is requested for a new csv file with the results and a summary.md file with the information relevant to the task. Both are evaluated.


### Environment

The environment contains an /app workspace, which is where the policy and csv files ares contained. The Docker container is an Ubuntu:24.04 environment. 

#### Policy

The policy is a simple set of rules that apply directly to the information contained in the csv file. The rules lead to a specific deterministic result, based on eligibility, scores and exceptions.

#### Examples

The series of examples contain more information on the way the policy is applied, this being edge cases and additional insight into exceptions.

#### Dockerfile 

The Dockerfile sets up the environment in Ubuntu:24.04, installs basic packages and sets up the environment files. The additional files are removed after loading.

### Tests

The test encode all necessary information that is specified in the request (self explanatory):

```sh
test_decisions_file_has_all_applications_and_required_columns PASSED [ 11%]
test_award_selection_matches_policy PASSED       [ 22%]
test_award_amounts_are_full_requests PASSED      [ 33%]
test_rural_reserve_is_fulfilled PASSED           [ 44%]
test_ineligible_application_is_not_awarded_and_rank_is_blank PASSED [ 55%]
test_general_ranking_positions PASSED            [ 66%]
test_one_award_per_organization PASSED           [ 77%]
test_all_decisions_have_rationale_and_valid_amounts PASSED [ 88%]
test_summary_totals_and_awarded_ids PASSED       [100%]

```

### Solution

The solution generates both hardcoded files witht their respective solutions.

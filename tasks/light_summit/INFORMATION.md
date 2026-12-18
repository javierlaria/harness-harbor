# Light Summit

This task requires models to read a series of csv files containing information such as timetables, requirements, speakers, etc, in order to create a proper schedule and report of a summit.

### Environment

The environment contains an /app workspace, where all content is found.  The docker container is Ubuntu:24.04 with python3 and base packages.

#### Content

The content is divided into 6 csv and 1 markdown file.

- `sessions.csv` — session metadata, required presenters, attendance, features, time eligibility, preferences, and priority weights.
- `slots.csv` — the ordered event schedule and exact day/time labels.
- `rooms.csv` — room capacities, equipment, and closures.
- `speakers.csv` — presenter availability.
- `dependencies.csv` — required session ordering.
- `audience_conflicts.csv` — pairs that must not run in parallel.
- `program_rules.md` — the complete hard constraints and preference-scoring method.

#### Examples

The examples show some more detail on the content that the model will find in the files, so that it doesnt get too confused or misinterpret things. 

#### Additional instructions

The additional instructions are used to give the model more information on the structure and form of the deliverables, since it seems to be the section that gives it trouble. It goes into detail on the specifics of what it wants. These additional instructions are only used with the instruction based template.

#### Dockerfile

The Dockerfile sets up the environment in Ubuntu:24.04, installs basic packages and sets up the environment files. The additional files are removed after loading.

### Tests

THe tests check the schedule and report, where the base solution used by the oracle agent passes all.

```sh
test_schedule_has_exact_required_columns PASSED  [  4%]
test_every_source_session_is_scheduled_once PASSED [  9%]
test_session_metadata_matches_the_source_register PASSED [ 13%]
test_slot_day_and_times_match_the_slot_register PASSED [ 18%]
test_room_name_matches_the_room_register PASSED  [ 22%]
test_every_assignment_respects_allowed_and_locked_slots PASSED [ 27%]
test_a_room_never_hosts_two_sessions_in_one_slot PASSED [ 31%]
test_no_slot_exceeds_its_open_room_count PASSED  [ 36%]
test_each_room_has_sufficient_capacity PASSED    [ 40%]
test_each_room_supplies_all_required_features PASSED [ 45%]
test_no_room_is_used_during_a_closure PASSED     [ 50%]
test_track_sessions_do_not_overlap PASSED        [ 54%]
test_all_presenters_exist_and_are_available PASSED [ 59%]
test_no_presenter_is_double_booked PASSED        [ 63%]
test_audience_conflict_pairs_are_in_different_slots PASSED [ 68%]
test_session_dependencies_are_respected PASSED   [ 72%]
test_preference_score_meets_threshold_and_report_matches PASSED [ 77%]
test_report_allocation_summary_is_complete_and_correct PASSED [ 81%]
test_rules_define_each_audited_hard_constraint_family PASSED [ 86%]
test_report_has_one_passing_audit_row_per_hard_constraint PASSED [ 90%]
test_report_documents_every_preference_exception_independently PASSED [ 95%]
test_program_grid_is_complete_canonical_and_matches_schedule PASSED [100%]
```
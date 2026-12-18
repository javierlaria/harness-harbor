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

The additional instructions used with the instruction based template specify the model to avoid editing the csv files, and consider the content as written, without speculating.

#### Dockerfile

The Dockerfile sets up the environment in Ubuntu:24.04, installs basic packages and sets up the environment files. The additional files are removed after loading.

### Tests

THe tests check the schedule and report, where the base solution used by the oracle agent passes all.

```sh
test_schedule_has_exact_required_columns PASSED  [  5%]
test_every_source_session_is_scheduled_once PASSED [ 10%]
test_session_metadata_matches_the_source_register PASSED [ 15%]
test_slot_day_and_times_match_the_slot_register PASSED [ 21%]
test_room_name_matches_the_room_register PASSED  [ 26%]
test_every_assignment_respects_allowed_and_locked_slots PASSED [ 31%]
test_a_room_never_hosts_two_sessions_in_one_slot PASSED [ 36%]
test_no_slot_exceeds_its_open_room_count PASSED  [ 42%]
test_each_room_has_sufficient_capacity PASSED    [ 47%]
test_each_room_supplies_all_required_features PASSED [ 52%]
test_no_room_is_used_during_a_closure PASSED     [ 57%]
test_track_sessions_do_not_overlap PASSED        [ 63%]
test_all_presenters_exist_and_are_available PASSED [ 68%]
test_no_presenter_is_double_booked PASSED        [ 73%]
test_audience_conflict_pairs_are_in_different_slots PASSED [ 78%]
test_session_dependencies_are_respected PASSED   [ 84%]
test_preference_score_meets_threshold_and_report_matches PASSED [ 89%]
test_report_documents_all_preference_exceptions PASSED [ 94%]
test_report_contains_audit_and_a_complete_program_grid PASSED [100%]
```
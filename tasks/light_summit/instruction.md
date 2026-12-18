# Summit Program Scheduling

You are the operations lead for the Light Summit. Build the final session program from the supplied source records. This is a planning and reconciliation task: produce a complete, operationally feasible schedule, not merely a list of preferred placements.

## Work from the source records

The workspace is `/app`. Read and reconcile these files:

- `sessions.csv` — session metadata, required presenters, attendance, features, time eligibility, preferences, and priority weights.
- `slots.csv` — the ordered event schedule and exact day/time labels.
- `rooms.csv` — room capacities, equipment, and closures.
- `speakers.csv` — presenter availability.
- `dependencies.csv` — required session ordering.
- `audience_conflicts.csv` — pairs that must not run in parallel.
- `program_rules.md` — the complete hard constraints and preference-scoring method.

## Required deliverables

Create both files directly in `/app`:

1. `schedule.csv` — one row for every source session, with exactly this header and column order:

   `session_id,title,track,slot_id,day,start_time,end_time,room_id,room_name,attendance_p90`

   Preserve source values exactly. Use slot metadata for day and time values and room metadata for room names.

2. `program_report.md` — a concise but auditable report containing:
   - **Allocation summary:** total source sessions and scheduled sessions; number of event slots and registered rooms; number of sessions allocated per slot; and explicit confirmation that every source session is scheduled exactly once.
   - **Constraint audit:** a structured table with one row for every hard-constraint family defined in `program_rules.md`. Each row must contain the constraint name, `PASS` or `FAIL`, and an explanation grounded in validation against the source registers and final schedule. Cover session coverage, slot eligibility, locked slots, room-slot uniqueness, slot capacity, room capacity, required room features, room closures, track overlap, presenter existence and availability, presenter double-booking, audience conflicts, and session dependencies. All must pass.
   - **Preference score:** actual weighted points earned, theoretical maximum, percentage achieved, and explicit confirmation that the required 85% minimum is met.
   - **Preference exceptions:** every session missing either its preferred slot or preferred room. For each, provide the session ID, preferred and actual slot where the slot preference is missed, preferred and actual room where the room preference is missed, and a concrete reason supported by hard constraints, resource limits, or optimization trade-offs. Explain both misses independently when both preferences are missed. Do not omit a session because its other preference was satisfied.
   - **Program grid:** a complete slot-by-room grid. List slots in canonical `order_index` order and include every registered room in every slot. Identify each assigned session by its session ID and exact title. Mark unused room-slot combinations `EMPTY`. Every scheduled session must appear exactly once in its actual slot and room. The grid must describe the final exported schedule.

Follow every hard constraint in `program_rules.md`. Among feasible schedules, maximize the weighted preference score and meet the specified minimum. Validate the full plan before writing the deliverables. Do not edit the source CSV or rules files.

You may use shell tools or Python's standard library. No network access or third-party packages are needed or available.

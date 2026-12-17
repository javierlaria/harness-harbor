# Harborlight Summit Program Scheduling

You are the operations lead for the Harborlight Summit. Build the final session program from the supplied source records. This is a planning and reconciliation task: produce a complete, operationally feasible schedule, not merely a list of preferred placements.

## Work from the source records

The workspace is `/app`. Read and reconcile:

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
   - an allocation summary;
   - a constraint-audit section that reports the status of each hard-constraint family;
   - the actual weighted preference score, earned points / theoretical maximum, and percentage;
   - an explanation for every missed preferred slot or room;
   - a complete slot-room-session grid covering the whole program.

Follow every hard constraint in `program_rules.md`. Among feasible schedules, maximize the weighted preference score and meet the specified minimum. Validate the full plan before writing the deliverables. Do not edit the source CSV or rules files.

You may use shell tools or Python's standard library. No network access or third-party packages are needed or available.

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

2. `program_report.md` — a concise but auditable report.
## Exact report formatting requirements

IMPORTANT: The report is evaluated using automated checks. Therefore,
meeting the informational requirements is not sufficient. You MUST
follow the exact section headings, table structures, column names,
labels, and formatting specified below.

Do not paraphrase required labels. Do not add, remove, or rearrange
columns in the specified tables. Use the exact Markdown formatting
shown below.

### 1. Allocation summary

Use the heading:

## Allocation summary

Include the following fields, each on its own line:

Source sessions: **18**
Scheduled sessions: **18**
Event slots: **5**
Registered rooms: **4**
Every source session is scheduled exactly once: **YES**

Also include the number of sessions assigned to every slot, using
the exact format:

Sessions per slot:
S1 = [count]
S2 = [count]
S3 = [count]
S4 = [count]
S5 = [count]

List slots in ascending order_index order. Do not use a different
separator between the slot ID and its count.

### 2. Constraint audit

Use the heading:

## Constraint audit

Create a Markdown table with EXACTLY three columns and this exact
header:

| Constraint | Status | Validation explanation |

Include exactly one row for each of the following constraint names:

- Session coverage and uniqueness
- Slot eligibility
- Locked slots
- Room-slot uniqueness
- Slot capacity
- Room capacity
- Required room features
- Room closures
- Track overlap
- Presenter existence and availability
- Presenter double-booking
- Audience conflicts
- Session dependencies

Every status must be formatted as **PASS** or **FAIL**, including
the Markdown bold markers.

All 13 constraint families must be represented exactly once.
Every explanation must be non-empty and grounded in validation
against the source records and final schedule.

### 3. Preference score

Use the heading:

## Preference score

The report MUST contain these exact labels:

Preference score: **[earned points] / [theoretical maximum]**
Percentage achieved: **[percentage with two decimal places]%**
Slot-preference points: **[slot points] / [sum of priority weights]**
room-preference points: **[room points] / [sum of priority weights]**
Required minimum: **85% — ACHIEVED**

Calculate all figures from the source records and final schedule.
Do not estimate or copy the values from an earlier report.

The total earned points must equal the sum of the slot-preference
points and room-preference points.

A session earns its priority_weight once for matching its preferred
slot and once for matching its preferred room.

### 4. Preference exceptions

Use the heading:

## Preference exceptions

Create a Markdown table with EXACTLY four columns and this exact header:

| Session ID | Preferred slot → actual slot | Preferred room → actual room | Reason for each missed preference |

Include every session that misses either its preferred slot or
preferred room.

For a missed slot, format the value as:

Preferred slot → actual slot (miss)

For a satisfied slot preference, format it as:

Preferred slot → actual slot (match)

Apply the same format to room preferences.

Do not use separate columns for preferred and actual values.

Provide a concrete explanation for every missed preference.

When a session misses both preferences, explain both misses
independently in the same reason cell.

### 5. Program grid

Use the heading:

## Program grid

Create a Markdown table with EXACTLY three columns and this exact header:

| Slot | Room | Assignment |

Include every combination of event slot and registered room.

Order the rows as follows:
1. Slots in ascending order_index order.
2. Within each slot, rooms in the exact order they appear in rooms.csv.

For an occupied room-slot combination, the Assignment cell MUST
contain the session ID, a space, an em dash, a space, and the exact
session title.

Required format:

session ID — session title

For an unused room-slot combination, the Assignment cell MUST
contain exactly:

EMPTY

Do not create separate Session ID and Title columns.
Do not use two EMPTY cells.
Do not omit any room-slot combinations.

Every scheduled session must appear exactly once in this grid,
in its actual slot and room, matching schedule.csv exactly.



Follow every hard constraint in `program_rules.md`. Among feasible schedules, maximize the weighted preference score and meet the specified minimum. Validate the full plan before writing the deliverables. Do not edit the source CSV or rules files.

You may use shell tools or Python's standard library. No network access or third-party packages are needed or available.

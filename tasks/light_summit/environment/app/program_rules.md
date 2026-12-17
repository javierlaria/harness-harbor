# Harborlight Summit scheduling rules

## Hard constraints

1. Schedule every session exactly once.
2. A room can host at most one session in a slot. A room listed as unavailable in `rooms.csv` cannot be used in that slot. A slot can host no more sessions than the rooms available in it.
3. A track can have at most one session in a slot.
4. Every listed presenter must be available in the assigned slot. A presenter cannot be assigned to two simultaneous sessions.
5. The assigned room's capacity must be at least `attendance_p90`, and its feature set must contain every token in `required_features`.
6. The assigned slot must be in `allowed_slots`. If `locked_slot` is populated, the session must use that exact slot.
7. Each pair in `audience_conflicts.csv` must be scheduled in different slots.
8. Honor `dependencies.csv`: `before` means the first session has a lower `order_index`; `immediately_before` means the second session is in the very next slot (`order_index` difference of exactly one).

## Preference objective

For each session, award `priority_weight` points when its assigned slot equals `preferred_slot`, and another `priority_weight` points when its assigned room equals `preferred_room`. A mismatch earns zero points; it is not a penalty. The theoretical maximum is twice the sum of all session weights (80 points for this dataset). Produce a schedule scoring at least 85% of that maximum. Among feasible schedules, seek the highest score.

## Deliverables

Create `/app/schedule.csv` with exactly these columns, in this order:

`session_id,title,track,slot_id,day,start_time,end_time,room_id,room_name,attendance_p90`

Include one row per session. Values copied from source data must remain exact. Create `/app/program_report.md` with a short summary, a constraint-audit section, the calculated preference score (earned points / theoretical maximum and percentage), an explanation for every missed slot or room preference, and a complete slot-room-session grid.

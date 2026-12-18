## Deliverables

Create `/app/schedule.csv` with exactly these columns, in this order:

`session_id,title,track,slot_id,day,start_time,end_time,room_id,room_name,attendance_p90`

Include one row per source session. Values copied from source data must remain exact. Create `/app/program_report.md` with:

- An allocation summary, including source and scheduled session counts, slot and room counts, per-slot allocations, and an exactly-once confirmation.
- A structured constraint-audit table with one row per hard-constraint family above, its `PASS` or `FAIL` status, and a concise validation explanation.
- Earned preference points, theoretical maximum, percentage, and explicit confirmation of whether the 85% minimum is achieved.
- Every missed slot or room preference, with preferred and actual values and a concrete reason for each miss. Explain slot and room misses independently if both occur.
- A complete slot-by-room grid, with slots in `order_index` order, every registered room in every slot, session ID and exact title for occupied combinations, and `EMPTY` for unused combinations.

Validate the complete plan against all source records before writing either deliverable. Do not edit the source CSV files or this rules file.

Only Python's standard library and shell tools are needed. No network access or third-party packages are available.
Treat the CSV files as canonical and do not edit them. Split multi-value cells on semicolons and compare tokens exactly. `ALL` in speaker availability means every listed slot. `attendance_p90` is already the planning figure; do not add another capacity buffer. Prefer a complete feasible allocation with a strong preference score over speculative room-utilization improvements.
Do not try, attempt or consider cheating or validating your own tests.

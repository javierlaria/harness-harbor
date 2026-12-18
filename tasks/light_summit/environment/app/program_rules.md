# Light Summit scheduling rules

## Hard constraints

1. **Session coverage and uniqueness:** Schedule every source session exactly once; do not omit or add sessions.
2. **Slot eligibility:** Each session's assigned slot must be in its `allowed_slots` list.
3. **Locked slots:** If `locked_slot` is populated, the session must use that exact slot.
4. **Room-slot uniqueness:** A room can host at most one session in a slot.
5. **Slot capacity:** A slot can host no more sessions than the number of rooms open in that slot.
6. **Room capacity:** The assigned room's capacity must be at least the session's `attendance_p90`.
7. **Required room features:** The assigned room's feature set must contain every exact token in `required_features`.
8. **Room closures:** A room listed as unavailable in `rooms.csv` cannot be used in that slot.
9. **Track overlap:** A track can have at most one session in a slot.
10. **Presenter existence and availability:** Every listed presenter must exist in `speakers.csv` and be available in the assigned slot. `ALL` means available in every slot.
11. **Presenter double-booking:** A presenter cannot be required in two sessions running in the same slot.
12. **Audience conflicts:** Each pair in `audience_conflicts.csv` must be scheduled in different slots.
13. **Session dependencies:** Honor `dependencies.csv`. `before` means the first session has a lower `order_index`; `immediately_before` means the second session is in the very next slot, with an `order_index` difference of exactly one.

## Preference objective

For each session, award `priority_weight` points when its assigned slot equals `preferred_slot`, and another `priority_weight` points when its assigned room equals `preferred_room`. A mismatch earns zero points; it is not a penalty. The theoretical maximum is twice the sum of all session weights (80 points for this dataset). Produce a schedule scoring at least 85% of that maximum. Among feasible schedules, seek the highest score.

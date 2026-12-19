## Allocation summary

Source sessions: **18**
Scheduled sessions: **18**
Event slots: **5**
Registered rooms: **4**
Every source session is scheduled exactly once: **YES**

Sessions per slot:
S1 = 4
S2 = 4
S3 = 4
S4 = 3
S5 = 3

## Constraint audit

| Constraint | Status | Validation explanation |
| --- | --- | --- |
| Session coverage and uniqueness | **PASS** | All 18 source sessions are present exactly once, with no missing or extra session IDs. |
| Slot eligibility | **PASS** | Every assigned slot is in the session allowed_slots list. |
| Locked slots | **PASS** | TR01 has locked_slot S1 and is assigned to S1. |
| Room-slot uniqueness | **PASS** | No room hosts more than one session in a slot. |
| Slot capacity | **PASS** | Slot occupancy is S1=4, S2=4, S3=4, S4=3, S5=3, within the number of open rooms in each slot. |
| Room capacity | **PASS** | Every assigned room capacity is at least the session attendance_p90. |
| Required room features | **PASS** | Every assigned room contains every required feature token for its session. |
| Room closures | **PASS** | No assigned room is listed as unavailable in its assigned slot. |
| Track overlap | **PASS** | No track has more than one session in any slot. |
| Presenter existence and availability | **PASS** | Every listed presenter exists in speakers.csv and is available in the assigned slot. |
| Presenter double-booking | **PASS** | No presenter is assigned to two sessions in the same slot. |
| Audience conflicts | **PASS** | Each audience-conflict pair is assigned to different slots. |
| Session dependencies | **PASS** | AI01 is immediately before AI02; TR02 is immediately before TR03; CL02 precedes CL03; PS02 precedes PS03. |

## Preference score

Preference score: **75 / 80**
Percentage achieved: **93.75%**
Slot-preference points: **35 / 40**
room-preference points: **40 / 40**
Required minimum: **85% — ACHIEVED**

## Preference exceptions

| Session ID | Preferred slot → actual slot | Preferred room → actual room | Reason for each missed preference |
| --- | --- | --- | --- |
| CL05 | S4 → S1 (miss) | FORUM → FORUM (match) | Preferred slot S4 was missed; actual slot is S1 because presenter P12 is available only in S1. |
| PS01 | S4 → S2 (miss) | FORUM → FORUM (match) | Preferred slot S4 was missed; actual slot is S2. FORUM is unavailable in S4, so an S4 placement would require HALL and would miss the preferred room. |
| TR04 | S5 → S4 (miss) | LAB → LAB (match) | Preferred slot S5 was missed; actual slot is S4 because presenter P20 is available only in S4. |

## Program grid

| Slot | Room | Assignment |
| --- | --- | --- |
| S1 | HALL | TR01 — Ornifex's Assurance Standards: The Opening Deployment |
| S1 | FORUM | CL05 — Carhillion's Collaborative Energy Architecture |
| S1 | STUDIO | PS02 — Creighton and Targray's Procurement Framework |
| S1 | LAB | AI03 — Shanalotte's Trusted Data Repository |
| S2 | HALL | AI01 — The Emerald Protocol: Architecture of a New Age |
| S2 | FORUM | PS01 — Nashandra's Identity Protocol: Cross-Agency Authentication |
| S2 | STUDIO | TR02 — Alsanna's Incident Response: Containing the Corruption |
| S2 | LAB | CL02 — Lenigrast's Hardware Workshop: Grid Flexibility |
| S3 | HALL | TR03 — Aldia's Live Red-Team Experiment: Breaking the System |
| S3 | FORUM | CL03 — Wellager's Treasury: Financing Digital Transformation |
| S3 | STUDIO | AI02 — Lucatiel's Distributed Systems: Beyond the Pilot |
| S3 | LAB | PS03 — Forlorn's Open Source Service Architecture |
| S4 | HALL | CL01 — The Silent Oracle: Engineering a Sustainable Grid |
| S4 | FORUM | EMPTY |
| S4 | STUDIO | AI04 — Nashandra's Synthetic Intelligence Framework |
| S4 | LAB | TR04 — The Mytha Protocol: Cross-Border Data Integrity |
| S5 | HALL | PS04 — The Looking Glass Protocol: Emergency Systems Design |
| S5 | FORUM | CL04 — The Ancient Dragon's Metrics: Measuring System Resilience |
| S5 | STUDIO | AI05 — Vengarl's Procurement of Digital Infrastructure |
| S5 | LAB | EMPTY |

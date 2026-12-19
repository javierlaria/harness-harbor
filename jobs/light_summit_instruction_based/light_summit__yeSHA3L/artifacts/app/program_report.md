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
|---|---|---|
| Session coverage and uniqueness | **PASS** | All 18 source sessions appear exactly once in schedule.csv. |
| Slot eligibility | **PASS** | Each assigned slot is in the session's allowed_slots list; TR01 is assigned to locked slot S1. |
| Locked slots | **PASS** | TR01's locked_slot is S1 and its assigned slot is S1. |
| Room-slot uniqueness | **PASS** | No room hosts more than one session in the same slot. |
| Slot capacity | **PASS** | Slot counts are S1=4, S2=4, S3=4, S4=3, S5=3, within the number of open rooms. |
| Room capacity | **PASS** | Every assigned room capacity is at least the session attendance_p90. |
| Required room features | **PASS** | Every required feature token is present in the assigned room's feature set. |
| Room closures | **PASS** | No session uses FORUM in S4 or LAB in S5. |
| Track overlap | **PASS** | No track has more than one session in any slot. |
| Presenter existence and availability | **PASS** | All presenter IDs exist in speakers.csv and are available in their assigned slots. |
| Presenter double-booking | **PASS** | No presenter is required for two sessions in the same slot. |
| Audience conflicts | **PASS** | Every listed audience-conflict pair is assigned to different slots. |
| Session dependencies | **PASS** | All before/immediately_before dependencies follow slot order and immediate adjacency. |

## Preference score

Preference score: **75 / 80**
Percentage achieved: **93.75%**
Slot-preference points: **35 / 40**
room-preference points: **40 / 40**
Required minimum: **85% — ACHIEVED**

## Preference exceptions

| Session ID | Preferred slot → actual slot | Preferred room → actual room | Reason for each missed preference |
|---|---|---|---|
| CL05 | S4 → S1 (miss) | FORUM → FORUM (match) | P12 is available only in S1, so CL05 cannot use preferred slot S4; preferred room FORUM is available and used in S1. |
| PS01 | S4 → S2 (miss) | FORUM → FORUM (match) | FORUM is closed in S4, so PS01 cannot use preferred slot S4 while using preferred room FORUM; it is scheduled in S2 in FORUM. |
| TR04 | S5 → S4 (miss) | LAB → LAB (match) | P20 is available only in S4, so TR04 cannot use preferred slot S5; LAB is available in S4 and used there. |

## Program grid

| Slot | Room | Assignment |
|---|---|---|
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

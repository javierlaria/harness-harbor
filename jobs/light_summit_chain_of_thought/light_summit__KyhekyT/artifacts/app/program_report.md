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
| Session coverage and uniqueness | **PASS** | All 18 source sessions appear exactly once in schedule.csv. |
| Slot eligibility | **PASS** | Every assigned slot is in the session allowed_slots list, and locked sessions use locked_slot. |
| Locked slots | **PASS** | TR01 is locked to S1 and is assigned to S1. |
| Room-slot uniqueness | **PASS** | No room hosts more than one session in the same slot. |
| Slot capacity | **PASS** | Slot counts are S1=4, S2=4, S3=4, S4=3, S5=3, matching the open room counts 4,4,4,3,3. |
| Room capacity | **PASS** | Every assigned room capacity is at least the session attendance_p90. |
| Required room features | **PASS** | Every required feature token is present in the assigned room feature set. |
| Room closures | **PASS** | No assigned room is unavailable in its slot. |
| Track overlap | **PASS** | No track has two sessions in the same slot. |
| Presenter existence and availability | **PASS** | Every presenter exists in speakers.csv and is available in the assigned slot. |
| Presenter double-booking | **PASS** | No presenter is required for two sessions in the same slot. |
| Audience conflicts | **PASS** | Each conflict pair is scheduled in different slots. |
| Session dependencies | **PASS** | All before and immediately_before dependencies have the required slot order. |

## Preference score

Preference score: **75 / 80**
Percentage achieved: **93.75%**
Slot-preference points: **35 / 40**
room-preference points: **40 / 40**
Required minimum: **85% — ACHIEVED**

## Preference exceptions

| Session ID | Preferred slot → actual slot | Preferred room → actual room | Reason for each missed preference |
| --- | --- | --- | --- |
| CL05 | Preferred slot → S1 (miss) | Preferred room → FORUM (match) | Session CL05 is assigned to S1 because presenter P12 is available only in S1, so preferred slot S4 is missed. |
| PS01 | Preferred slot → S2 (miss) | Preferred room → FORUM (match) | Session PS01 is assigned to S2 because preferred slot S4 cannot host its required hybrid feature: FORUM is closed in S4 and HALL is already occupied by CL01. |
| TR04 | Preferred slot → S4 (miss) | Preferred room → LAB (match) | Session TR04 is assigned to S4 because presenter P20 is available only in S4, so preferred slot S5 is missed. |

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

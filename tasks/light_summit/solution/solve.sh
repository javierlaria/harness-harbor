#!/usr/bin/env bash
set -euo pipefail

cd /app

cat > schedule.csv <<'CSV'
session_id,title,track,slot_id,day,start_time,end_time,room_id,room_name,attendance_p90
TR01,Ornifex's Assurance Standards: The Opening Deployment,Trust & Safety,S1,Day 1,09:00,10:15,HALL,Grand Hall,180
CL05,Carhillion's Collaborative Energy Architecture,Climate & Energy,S1,Day 1,09:00,10:15,FORUM,Forum Room,48
PS02,Creighton and Targray's Procurement Framework,Public Systems,S1,Day 1,09:00,10:15,STUDIO,Studio 3,78
AI03,Shanalotte's Trusted Data Repository,AI & Data,S1,Day 1,09:00,10:15,LAB,Digital Lab,48
AI01,The Emerald Protocol: Architecture of a New Age,AI & Data,S2,Day 1,10:45,12:00,HALL,Grand Hall,190
PS01,Nashandra's Identity Protocol: Cross-Agency Authentication,Public Systems,S2,Day 1,10:45,12:00,FORUM,Forum Room,120
TR02,Alsanna's Incident Response: Containing the Corruption,Trust & Safety,S2,Day 1,10:45,12:00,STUDIO,Studio 3,80
CL02,Lenigrast's Hardware Workshop: Grid Flexibility,Climate & Energy,S2,Day 1,10:45,12:00,LAB,Digital Lab,55
TR03,Aldia's Live Red-Team Experiment: Breaking the System,Trust & Safety,S3,Day 1,13:15,14:30,HALL,Grand Hall,110
CL03,Wellager's Treasury: Financing Digital Transformation,Climate & Energy,S3,Day 1,13:15,14:30,FORUM,Forum Room,105
AI02,Lucatiel's Distributed Systems: Beyond the Pilot,AI & Data,S3,Day 1,13:15,14:30,STUDIO,Studio 3,78
PS03,Forlorn's Open Source Service Architecture,Public Systems,S3,Day 1,13:15,14:30,LAB,Digital Lab,52
CL01,The Silent Oracle: Engineering a Sustainable Grid,Climate & Energy,S4,Day 1,15:00,16:15,HALL,Grand Hall,175
AI04,Nashandra's Synthetic Intelligence Framework,AI & Data,S4,Day 1,15:00,16:15,STUDIO,Studio 3,72
TR04,The Mytha Protocol: Cross-Border Data Integrity,Trust & Safety,S4,Day 1,15:00,16:15,LAB,Digital Lab,55
PS04,The Looking Glass Protocol: Emergency Systems Design,Public Systems,S5,Day 2,09:00,10:15,HALL,Grand Hall,155
CL04,The Ancient Dragon's Metrics: Measuring System Resilience,Climate & Energy,S5,Day 2,09:00,10:15,FORUM,Forum Room,82
AI05,Vengarl's Procurement of Digital Infrastructure,AI & Data,S5,Day 2,09:00,10:15,STUDIO,Studio 3,65
CSV

cat > program_report.md <<'MD'
# Light Summit — Final Program

## Allocation summary

- Source sessions: **18**
- Scheduled sessions: **18**
- Event slots: **5**
- Registered rooms: **4** (slot-specific closures are reflected in the grid).
- Sessions per slot: S1 = 4; S2 = 4; S3 = 4; S4 = 3; S5 = 3.
- Every source session is scheduled exactly once: **YES**.

## Constraint audit

| Constraint | Status | Validation explanation |
|---|---|---|
| Session coverage and uniqueness | **PASS** | All 18 source sessions appear exactly once; no extras or duplicate IDs. |
| Slot eligibility | **PASS** | All 18 assignments are in their sessions' allowed_slots. |
| Locked slots | **PASS** | All 1 locked-session requirements are honored: TR01=S1. |
| Room-slot uniqueness | **PASS** | All 18 assignments occupy distinct room-slot combinations. |
| Slot capacity | **PASS** | S1: 4/4 open rooms used; S2: 4/4 open rooms used; S3: 4/4 open rooms used; S4: 3/3 open rooms used; S5: 3/3 open rooms used. |
| Room capacity | **PASS** | All 18 rooms meet P90 attendance; minimum spare capacity is 5 seats. |
| Required room features | **PASS** | All 19 required-feature checks are satisfied by exact feature tokens. |
| Room closures | **PASS** | No assigned session uses a closed room-slot combination; violations found: 0. |
| Track overlap | **PASS** | All 18 track-slot combinations are unique. |
| Presenter existence and availability | **PASS** | All 26 presenter assignments reference registered presenters available in their assigned slots. |
| Presenter double-booking | **PASS** | No presenter is assigned to more than one session in the same slot across 26 presenter assignments. |
| Audience conflicts | **PASS** | All 7 listed conflict pairs are placed in different slots. |
| Session dependencies | **PASS** | All 4 sequencing relationships satisfy their required order_index relationship. |

## Preference score

Preference score: **75 / 80**
Percentage achieved: **93.75%**.
Slot-preference points: **35 / 40**; room-preference points: **40 / 40**.
Required minimum: **85% — ACHIEVED**.
The score is maximal for this dataset: CL05, PS01, and TR04 cannot occupy their preferred slots under presenter or room-feature/capacity constraints (five slot-preference points are therefore unattainable), while every preferred room is honored.

## Preference exceptions

| Session ID | Preferred slot → actual slot | Preferred room → actual room | Reason for each missed preference |
|---|---|---|---|
| CL05 | S4 → S1 (miss) | FORUM → FORUM (match) | P12 is available only in S1, so the required presenter makes preferred slot S4 infeasible; the preferred room FORUM is retained. Room preference is met. |
| PS01 | S4 → S2 (miss) | FORUM → FORUM (match) | At S4, FORUM is closed; STUDIO lacks hybrid; LAB lacks hybrid and has insufficient capacity; HALL is occupied by CL01, the stage-required 175-person session. S2 is therefore used, while preferred room FORUM is retained. Room preference is met. |
| TR04 | S5 → S4 (miss) | LAB → LAB (match) | P20 is available only in S4, so the required presenter makes preferred slot S5 infeasible; the preferred room LAB is retained. Room preference is met. |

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

MD

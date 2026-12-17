#!/usr/bin/env bash
set -euo pipefail

cd /app

cat > schedule.csv <<'CSV'
session_id,title,track,slot_id,day,start_time,end_time,room_id,room_name,attendance_p90
TR01,Assurance Standards: Opening Briefing,Trust & Safety,S1,Day 1,09:00,10:15,HALL,Grand Hall,180
AI03,Trusted Data Collaboration Lab,AI & Data,S1,Day 1,09:00,10:15,LAB,Digital Lab,48
CL05,Community Energy Partnerships,Climate & Energy,S1,Day 1,09:00,10:15,FORUM,Forum Room,48
PS02,Public Procurement Reform,Public Systems,S1,Day 1,09:00,10:15,STUDIO,Studio 3,78
AI01,Applied AI: From Research to Public Value,AI & Data,S2,Day 1,10:45,12:00,HALL,Grand Hall,190
CL02,Grid Flexibility Hands-on Lab,Climate & Energy,S2,Day 1,10:45,12:00,LAB,Digital Lab,55
PS01,Digital Identity Across Agencies,Public Systems,S2,Day 1,10:45,12:00,FORUM,Forum Room,120
TR02,Incident Preparedness and Response,Trust & Safety,S2,Day 1,10:45,12:00,STUDIO,Studio 3,80
TR03,Live Red-Team Exercise: Oversight in Practice,Trust & Safety,S3,Day 1,13:15,14:30,HALL,Grand Hall,110
CL03,Financing the Transition Forum,Climate & Energy,S3,Day 1,13:15,14:30,FORUM,Forum Room,105
AI02,Beyond the Pilot: Operating AI at Scale,AI & Data,S3,Day 1,13:15,14:30,STUDIO,Studio 3,78
PS03,Open Data for Service Design,Public Systems,S3,Day 1,13:15,14:30,LAB,Digital Lab,52
CL01,Industrial Heat: Delivery Roadmap,Climate & Energy,S4,Day 1,15:00,16:15,HALL,Grand Hall,175
AI04,Synthetic Data for Public Services,AI & Data,S4,Day 1,15:00,16:15,STUDIO,Studio 3,72
TR04,Cross-border Data Accountability,Trust & Safety,S4,Day 1,15:00,16:15,LAB,Digital Lab,55
PS04,Emergency Services Design Briefing,Public Systems,S5,Day 2,09:00,10:15,HALL,Grand Hall,155
CL04,Measuring Adaptation Outcomes,Climate & Energy,S5,Day 2,09:00,10:15,FORUM,Forum Room,82
AI05,AI Procurement Roundtable,AI & Data,S5,Day 2,09:00,10:15,STUDIO,Studio 3,65
CSV

cat > program_report.md <<'MD'
# Harborlight Summit — Final Program

## Allocation summary

All 18 sessions are assigned across five slots. Day 1 uses all four rooms in the first three slots; the Forum Room is unavailable in S4, and the Digital Lab is unavailable in S5. Every scheduled room has sufficient capacity and the required equipment.

## Constraint audit

- Session coverage and uniqueness: **PASS**
- Track exclusivity and room double-booking: **PASS**
- Presenter availability and simultaneous-speaker conflicts: **PASS**
- Room capacity, feature requirements, and closure windows: **PASS**
- Audience-conflict pairs: **PASS**
- Required sequencing: **PASS**

## Preference score

Preference score: **75 / 80 (93.75%)**.

The schedule earns 35 / 40 slot-preference points and 40 / 40 room-preference points. Each match earns the session's `priority_weight`; mismatches earn zero.

## Preference exceptions

- **CL05** prefers S4, but presenter P06 is available only in S1 and S5. S1 is the feasible placement after accounting for the five Climate & Energy sessions and the other presenters' availability.
- **PS01** prefers S4, but the Forum Room is closed then and the Grand Hall is required by CL01. No remaining S4 room provides the required hybrid feature.
- **TR04** prefers S5, but presenter P20 is available only in S4. The S4 placement is therefore mandatory.

All preferred rooms are honored. These three slot-preference exceptions account for the five unearned points.

## Program grid

| Slot | Room | Session |
|---|---|---|
| S1 | HALL | TR01 |
| S1 | LAB | AI03 |
| S1 | FORUM | CL05 |
| S1 | STUDIO | PS02 |
| S2 | HALL | AI01 |
| S2 | LAB | CL02 |
| S2 | FORUM | PS01 |
| S2 | STUDIO | TR02 |
| S3 | HALL | TR03 |
| S3 | FORUM | CL03 |
| S3 | STUDIO | AI02 |
| S3 | LAB | PS03 |
| S4 | HALL | CL01 |
| S4 | STUDIO | AI04 |
| S4 | LAB | TR04 |
| S5 | HALL | PS04 |
| S5 | FORUM | CL04 |
| S5 | STUDIO | AI05 |
MD

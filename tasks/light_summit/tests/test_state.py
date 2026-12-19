"""Pytest validation for the Light Summit scheduling task.

Harbor executes this suite with /app as the workspace. HARBORLIGHT_APP can
point the same tests at a local fixture directory during development.
"""

import csv
import math
import os
import re
from collections import Counter, defaultdict
from pathlib import Path

import pytest

APP = Path(os.environ.get("HARBORLIGHT_APP", "/app"))
EXPECTED_COLUMNS = [
    "session_id", "title", "track", "slot_id", "day", "start_time",
    "end_time", "room_id", "room_name", "attendance_p90",
]
EXPECTED_AUDIT_ROWS = {
    "Session coverage and uniqueness",
    "Slot eligibility",
    "Locked slots",
    "Room-slot uniqueness",
    "Slot capacity",
    "Room capacity",
    "Required room features",
    "Room closures",
    "Track overlap",
    "Presenter existence and availability",
    "Presenter double-booking",
    "Audience conflicts",
    "Session dependencies",
}


def read_csv(path: Path):
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def tokens(value):
    return {part.strip() for part in value.split(";") if part.strip()}


def markdown_table_rows(section: str):
    """Return cells for non-header Markdown table rows in a section."""
    rows = []
    for line in section.splitlines():
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        cells = [cell.strip() for cell in stripped.strip("|").split("|")]
        if cells and set("".join(cells)) <= {"-", ":"}:
            continue
        rows.append(cells)
    return rows


def section_between(report: str, heading: str, next_heading: str):
    assert heading in report, f"Missing report heading: {heading}"
    tail = report.split(heading, 1)[1]
    return tail.split(next_heading, 1)[0] if next_heading in tail else tail


@pytest.fixture(scope="session")
def state():
    required_sources = (
        "sessions.csv",
        "slots.csv",
        "rooms.csv",
        "speakers.csv",
        "dependencies.csv",
        "audience_conflicts.csv",
        "program_rules.md",
    )
    for name in required_sources:
        path = APP / name
        assert path.is_file(), f"Missing source file: {path}"

    output_path = APP / "schedule.csv"
    report_path = APP / "program_report.md"
    assert output_path.is_file(), f"Missing {output_path}"
    assert report_path.is_file(), f"Missing {report_path}"

    sessions = read_csv(APP / "sessions.csv")
    slots = read_csv(APP / "slots.csv")
    rooms = read_csv(APP / "rooms.csv")
    speakers = read_csv(APP / "speakers.csv")
    dependencies = read_csv(APP / "dependencies.csv")
    audience_conflicts = read_csv(APP / "audience_conflicts.csv")
    schedule = read_csv(output_path)
    report = report_path.read_text(encoding="utf-8")
    rules = (APP / "program_rules.md").read_text(encoding="utf-8")

    assert schedule, "schedule.csv has no data rows"
    session_by_id = {row["session_id"]: row for row in sessions}
    slot_by_id = {row["slot_id"]: row for row in slots}
    slot_order = {row["slot_id"]: int(row["order_index"]) for row in slots}
    room_by_id = {row["room_id"]: row for row in rooms}
    speaker_by_id = {row["speaker_id"]: row for row in speakers}
    output_by_id = {row.get("session_id", ""): row for row in schedule}

    return {
        "sessions": sessions,
        "slots": slots,
        "rooms": rooms,
        "speakers": speakers,
        "dependencies": dependencies,
        "audience_conflicts": audience_conflicts,
        "schedule": schedule,
        "report": report,
        "rules": rules,
        "session_by_id": session_by_id,
        "slot_by_id": slot_by_id,
        "slot_order": slot_order,
        "room_by_id": room_by_id,
        "speaker_by_id": speaker_by_id,
        "output_by_id": output_by_id,
        "output_path": output_path,
    }


def test_schedule_has_exact_required_columns(state):
    with state["output_path"].open(newline="", encoding="utf-8") as handle:
        reader = csv.reader(handle)
        assert next(reader) == EXPECTED_COLUMNS
        for row in reader:
            assert len(row) == len(EXPECTED_COLUMNS)


def test_every_source_session_is_scheduled_once(state):
    counts = Counter(row.get("session_id", "") for row in state["schedule"])
    assert set(counts) == set(state["session_by_id"])
    assert all(count == 1 for count in counts.values())
    assert len(state["schedule"]) == len(state["sessions"])


def test_session_metadata_matches_the_source_register(state):
    for row in state["schedule"]:
        source = state["session_by_id"][row["session_id"]]
        assert row["title"] == source["title"]
        assert row["track"] == source["track"]
        assert row["attendance_p90"] == source["attendance_p90"]


def test_slot_day_and_times_match_the_slot_register(state):
    for row in state["schedule"]:
        assert row["slot_id"] in state["slot_by_id"]
        slot = state["slot_by_id"][row["slot_id"]]
        assert row["day"] == slot["day"]
        assert row["start_time"] == slot["start_time"]
        assert row["end_time"] == slot["end_time"]


def test_room_name_matches_the_room_register(state):
    for row in state["schedule"]:
        assert row["room_id"] in state["room_by_id"]
        assert row["room_name"] == state["room_by_id"][row["room_id"]]["room_name"]


def test_every_assignment_respects_allowed_and_locked_slots(state):
    for row in state["schedule"]:
        source = state["session_by_id"][row["session_id"]]
        assert row["slot_id"] in tokens(source["allowed_slots"])
        if source["locked_slot"].strip():
            assert row["slot_id"] == source["locked_slot"]


def test_a_room_never_hosts_two_sessions_in_one_slot(state):
    pairs = [(row["slot_id"], row["room_id"]) for row in state["schedule"]]
    assert len(pairs) == len(set(pairs))


def test_no_slot_exceeds_its_open_room_count(state):
    counts = Counter(row["slot_id"] for row in state["schedule"])
    for slot in state["slots"]:
        open_rooms = sum(
            slot["slot_id"] not in tokens(room["unavailable_slots"])
            for room in state["rooms"]
        )
        assert counts[slot["slot_id"]] <= open_rooms


def test_each_room_has_sufficient_capacity(state):
    for row in state["schedule"]:
        room = state["room_by_id"][row["room_id"]]
        session = state["session_by_id"][row["session_id"]]
        assert int(room["capacity"]) >= int(session["attendance_p90"])


def test_each_room_supplies_all_required_features(state):
    for row in state["schedule"]:
        room_features = tokens(state["room_by_id"][row["room_id"]]["features"])
        required = tokens(state["session_by_id"][row["session_id"]]["required_features"])
        assert required.issubset(room_features)


def test_no_room_is_used_during_a_closure(state):
    for row in state["schedule"]:
        unavailable = tokens(state["room_by_id"][row["room_id"]]["unavailable_slots"])
        assert row["slot_id"] not in unavailable


def test_track_sessions_do_not_overlap(state):
    pairs = [(row["track"], row["slot_id"]) for row in state["schedule"]]
    assert len(pairs) == len(set(pairs))


def test_all_presenters_exist_and_are_available(state):
    for row in state["schedule"]:
        session = state["session_by_id"][row["session_id"]]
        for speaker_id in tokens(session["presenter_ids"]):
            assert speaker_id in state["speaker_by_id"]
            availability = state["speaker_by_id"][speaker_id]["available_slots"]
            assert availability.strip() == "ALL" or row["slot_id"] in tokens(availability)


def test_no_presenter_is_double_booked(state):
    assigned = defaultdict(list)
    for row in state["schedule"]:
        session = state["session_by_id"][row["session_id"]]
        for speaker_id in tokens(session["presenter_ids"]):
            assigned[(speaker_id, row["slot_id"])].append(row["session_id"])
    for key, session_ids in assigned.items():
        assert len(session_ids) == 1, f"Presenter clash {key}: {session_ids}"


def test_audience_conflict_pairs_are_in_different_slots(state):
    for conflict in state["audience_conflicts"]:
        slot_a = state["output_by_id"][conflict["session_a"]]["slot_id"]
        slot_b = state["output_by_id"][conflict["session_b"]]["slot_id"]
        assert slot_a != slot_b, conflict["reason"]


def test_session_dependencies_are_respected(state):
    for dependency in state["dependencies"]:
        first = state["output_by_id"][dependency["before_session"]]["slot_id"]
        second = state["output_by_id"][dependency["after_session"]]["slot_id"]
        difference = state["slot_order"][second] - state["slot_order"][first]
        if dependency["relation"] == "immediately_before":
            assert difference == 1
        elif dependency["relation"] == "before":
            assert difference > 0
        else:
            pytest.fail(f"Unknown dependency relation: {dependency['relation']}")


def test_preference_score_meets_threshold_and_report_matches(state):
    weight_sum = sum(int(row["priority_weight"]) for row in state["sessions"])
    maximum = 2 * weight_sum
    earned = 0
    slot_earned = 0
    room_earned = 0
    for row in state["schedule"]:
        source = state["session_by_id"][row["session_id"]]
        weight = int(source["priority_weight"])
        if row["slot_id"] == source["preferred_slot"]:
            earned += weight
            slot_earned += weight
        if row["room_id"] == source["preferred_room"]:
            earned += weight
            room_earned += weight

    assert earned >= math.ceil(maximum * 0.85)
    # The fixture has a 75-point feasible upper bound, attained by the reference plan.
    assert earned == 75
    report = state["report"]
    match = re.search(r"Preference score:\s*\**(\d+)\**\s*/\s*\**(\d+)\**", report)
    assert match is not None, "Report must state 'Preference score: earned / maximum'"
    assert (int(match.group(1)), int(match.group(2))) == (earned, maximum)
    assert f"Percentage achieved: **{100 * earned / maximum:.2f}%**" in report
    assert f"Slot-preference points: **{slot_earned} / {weight_sum}**" in report
    assert f"room-preference points: **{room_earned} / {weight_sum}**" in report
    assert re.search(r"Required minimum: \*\*85%\s*[—-]\s*ACHIEVED\*\*", report)


def test_report_allocation_summary_is_complete_and_correct(state):
    report = state["report"]
    summary = section_between(report, "## Allocation summary", "## Constraint audit")
    assert re.search(rf"Source sessions:\s*\*\*{len(state['sessions'])}\*\*", summary)
    assert re.search(rf"Scheduled sessions:\s*\*\*{len(state['schedule'])}\*\*", summary)
    assert re.search(rf"Event slots:\s*\*\*{len(state['slots'])}\*\*", summary)
    assert re.search(rf"Registered rooms:\s*\*\*?{len(state['rooms'])}\*\*?", summary)
    assert "Every source session is scheduled exactly once: **YES**" in summary
    counts = Counter(row["slot_id"] for row in state["schedule"])
    for slot in sorted(state["slots"], key=lambda item: int(item["order_index"])):
        assert re.search(rf"\b{re.escape(slot['slot_id'])}\s*=\s*{counts[slot['slot_id']]}\b", summary)



def test_rules_define_each_audited_hard_constraint_family(state):
    for name in EXPECTED_AUDIT_ROWS:
        assert f"**{name}:**" in state["rules"], f"Rules are missing hard-constraint family: {name}"

def test_report_has_one_passing_audit_row_per_hard_constraint(state):
    report = state["report"]
    audit = section_between(report, "## Constraint audit", "## Preference score")
    rows = markdown_table_rows(audit)
    assert rows and rows[0] == ["Constraint", "Status", "Validation explanation"]
    entries = {}
    for cells in rows[1:]:
        assert len(cells) == 3
        name, status, explanation = cells
        assert name not in entries, f"Duplicate audit row: {name}"
        entries[name] = (status, explanation)
    assert set(entries) == EXPECTED_AUDIT_ROWS
    for name, (status, explanation) in entries.items():
        assert status == "**PASS**", f"{name} did not pass: {status}"
        assert explanation.strip(), f"{name} has no validation explanation"


def test_report_documents_every_preference_exception_independently(state):
    report = state["report"]
    exceptions = section_between(report, "## Preference exceptions", "## Program grid")
    rows = markdown_table_rows(exceptions)
    assert rows[0] == [
        "Session ID",
        "Preferred slot → actual slot",
        "Preferred room → actual room",
        "Reason for each missed preference",
    ]
    records = {cells[0]: cells[1:] for cells in rows[1:]}
    expected = {"CL05", "PS01", "TR04"}
    assert set(records) == expected

    expected_values = {
        "CL05": ("S4 → S1 (miss)", "FORUM → FORUM (match)"),
        "PS01": ("S4 → S2 (miss)", "FORUM → FORUM (match)"),
        "TR04": ("S5 → S4 (miss)", "LAB → LAB (match)"),
    }
    for session_id, (slot_text, room_text) in expected_values.items():
        actual_slot_text, actual_room_text, reason = records[session_id]
        assert actual_slot_text == slot_text
        assert actual_room_text == room_text
        assert reason.strip()

    assert "P12" in records["CL05"][2] and "S4" in records["CL05"][2]
    assert "FORUM is closed" in records["PS01"][2]
    assert "hybrid" in records["PS01"][2]
    assert "CL01" in records["PS01"][2]
    assert "P20" in records["TR04"][2] and "S5" in records["TR04"][2]


def test_program_grid_is_complete_canonical_and_matches_schedule(state):
    report = state["report"]
    grid = section_between(report, "## Program grid", "\n## ")
    rows = markdown_table_rows(grid)
    assert rows[0] == ["Slot", "Room", "Assignment"]

    actual_rows = rows[1:]
    slots_ordered = sorted(state["slots"], key=lambda item: int(item["order_index"]))
    expected_pairs = [
        (slot["slot_id"], room["room_id"])
        for slot in slots_ordered
        for room in state["rooms"]
    ]
    actual_pairs = [(row[0], row[1]) for row in actual_rows]
    assert actual_pairs == expected_pairs, "Grid must include all slot-room pairs in canonical order"

    schedule_by_pair = {(row["slot_id"], row["room_id"]): row for row in state["schedule"]}
    grid_session_ids = []
    for slot_id, room_id, assignment in actual_rows:
        scheduled = schedule_by_pair.get((slot_id, room_id))
        if scheduled is None:
            assert assignment == "EMPTY"
        else:
            expected_label = f"{scheduled['session_id']} — {scheduled['title']}"
            assert assignment == expected_label
            grid_session_ids.append(scheduled["session_id"])
    assert Counter(grid_session_ids) == Counter(row["session_id"] for row in state["schedule"])
    assert len(grid_session_ids) == len(state["sessions"])

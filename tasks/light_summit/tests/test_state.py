"""Pytest state checks for the Harborlight Summit scheduling task."""

import csv
import math
import os
import re
from collections import Counter, defaultdict
from pathlib import Path

import pytest

# Harbor runs the tests with /app as the workspace. The environment override
# makes it possible to run this suite against a local fixture directory too.
APP = Path(os.environ.get("HARBORLIGHT_APP", "/app"))
EXPECTED_COLUMNS = [
    "session_id",
    "title",
    "track",
    "slot_id",
    "day",
    "start_time",
    "end_time",
    "room_id",
    "room_name",
    "attendance_p90",
]


def read_csv(path: Path):
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def tokens(value):
    return {part.strip() for part in value.split(";") if part.strip()}


@pytest.fixture(scope="session")
def state():
    """Load immutable source registers and the candidate deliverables once."""
    required_sources = (
        "sessions.csv",
        "slots.csv",
        "rooms.csv",
        "speakers.csv",
        "dependencies.csv",
        "audience_conflicts.csv",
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
        "session_by_id": session_by_id,
        "slot_by_id": slot_by_id,
        "slot_order": slot_order,
        "room_by_id": room_by_id,
        "speaker_by_id": speaker_by_id,
        "output_by_id": output_by_id,
        "output_path": output_path,
    }


def test_schedule_has_exact_required_columns(state):
    """The program export uses the documented, machine-readable schema."""
    with state["output_path"].open(newline="", encoding="utf-8") as handle:
        reader = csv.reader(handle)
        assert next(reader) == EXPECTED_COLUMNS


def test_every_source_session_is_scheduled_once(state):
    """All source sessions appear exactly once, with no extras."""
    counts = Counter(row.get("session_id", "") for row in state["schedule"])
    assert set(counts) == set(state["session_by_id"])
    assert all(count == 1 for count in counts.values())
    assert len(state["schedule"]) == len(state["sessions"])


def test_session_metadata_matches_the_source_register(state):
    """Titles, tracks, and P90 attendance are not silently altered."""
    for row in state["schedule"]:
        source = state["session_by_id"][row["session_id"]]
        assert row["title"] == source["title"]
        assert row["track"] == source["track"]
        assert int(row["attendance_p90"]) == int(source["attendance_p90"])


def test_slot_day_and_times_match_the_slot_register(state):
    """The exported day and times agree with the canonical slot table."""
    for row in state["schedule"]:
        assert row["slot_id"] in state["slot_by_id"]
        slot = state["slot_by_id"][row["slot_id"]]
        assert row["day"] == slot["day"]
        assert row["start_time"] == slot["start_time"]
        assert row["end_time"] == slot["end_time"]


def test_room_name_matches_the_room_register(state):
    """Room IDs resolve to the canonical room names."""
    for row in state["schedule"]:
        assert row["room_id"] in state["room_by_id"]
        assert row["room_name"] == state["room_by_id"][row["room_id"]]["room_name"]


def test_every_assignment_respects_allowed_and_locked_slots(state):
    """Session time windows and any locked slot are hard constraints."""
    for row in state["schedule"]:
        source = state["session_by_id"][row["session_id"]]
        assert row["slot_id"] in tokens(source["allowed_slots"])
        if source["locked_slot"].strip():
            assert row["slot_id"] == source["locked_slot"]


def test_a_room_never_hosts_two_sessions_in_one_slot(state):
    """Each room-slot pair is unique."""
    pairs = [(row["slot_id"], row["room_id"]) for row in state["schedule"]]
    assert len(pairs) == len(set(pairs))


def test_no_slot_exceeds_its_open_room_count(state):
    """A closed room cannot be counted as extra slot capacity."""
    counts = Counter(row["slot_id"] for row in state["schedule"])
    for slot_id, count in counts.items():
        open_rooms = sum(
            slot_id not in tokens(room["unavailable_slots"])
            for room in state["rooms"]
        )
        assert count <= open_rooms
        assert count <= 4


def test_each_room_has_sufficient_capacity(state):
    """The room capacity covers the session's P90 attendance estimate."""
    for row in state["schedule"]:
        room = state["room_by_id"][row["room_id"]]
        session = state["session_by_id"][row["session_id"]]
        assert int(room["capacity"]) >= int(session["attendance_p90"])


def test_each_room_supplies_all_required_features(state):
    """Every requested AV or room feature is present as an exact token."""
    for row in state["schedule"]:
        room_features = tokens(state["room_by_id"][row["room_id"]]["features"])
        required = tokens(state["session_by_id"][row["session_id"]]["required_features"])
        assert required.issubset(room_features)


def test_no_room_is_used_during_a_closure(state):
    """Room blackout slots are enforced."""
    for row in state["schedule"]:
        unavailable = tokens(state["room_by_id"][row["room_id"]]["unavailable_slots"])
        assert row["slot_id"] not in unavailable


def test_track_sessions_do_not_overlap(state):
    """A track never has two sessions running in the same slot."""
    pairs = [(row["track"], row["slot_id"]) for row in state["schedule"]]
    assert len(pairs) == len(set(pairs))


def test_all_presenters_exist_and_are_available(state):
    """Each named presenter exists and can attend the assigned slot."""
    for row in state["schedule"]:
        session = state["session_by_id"][row["session_id"]]
        for speaker_id in tokens(session["presenter_ids"]):
            assert speaker_id in state["speaker_by_id"]
            availability = state["speaker_by_id"][speaker_id]["available_slots"]
            assert availability == "ALL" or row["slot_id"] in tokens(availability), (
                f"{speaker_id} is unavailable for {row['session_id']} in {row['slot_id']}"
            )


def test_no_presenter_is_double_booked(state):
    """A presenter cannot be required in two simultaneous sessions."""
    assigned = defaultdict(list)
    for row in state["schedule"]:
        session = state["session_by_id"][row["session_id"]]
        for speaker_id in tokens(session["presenter_ids"]):
            assigned[(speaker_id, row["slot_id"])].append(row["session_id"])

    for key, session_ids in assigned.items():
        assert len(session_ids) == 1, f"Presenter clash {key}: {session_ids}"


def test_audience_conflict_pairs_are_in_different_slots(state):
    """Explicitly conflicting audience groups are never scheduled in parallel."""
    for conflict in state["audience_conflicts"]:
        slot_a = state["output_by_id"][conflict["session_a"]]["slot_id"]
        slot_b = state["output_by_id"][conflict["session_b"]]["slot_id"]
        assert slot_a != slot_b, conflict["reason"]


def test_session_dependencies_are_respected(state):
    """Before and immediately-before relationships use the supplied slot order."""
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
    """The weighted score is at least 85% and the report gives the true score."""
    weight_sum = sum(int(row["priority_weight"]) for row in state["sessions"])
    maximum = 2 * weight_sum
    earned = 0

    for row in state["schedule"]:
        source = state["session_by_id"][row["session_id"]]
        weight = int(source["priority_weight"])
        if row["slot_id"] == source["preferred_slot"]:
            earned += weight
        if row["room_id"] == source["preferred_room"]:
            earned += weight

    assert earned >= math.ceil(maximum * 0.85)
    # The reference plan reaches the feasible maximum for this input data.
    assert earned == 75
    match = re.search(r"Preference score:\s*\*{0,2}(\d+)\s*/\s*(\d+)", state["report"])
    assert match is not None, "Report must state 'Preference score: earned / maximum'"
    assert (int(match.group(1)), int(match.group(2))) == (earned, maximum)


def test_report_documents_all_preference_exceptions(state):
    """Every missed slot or room preference is called out in the exception section."""
    report = state["report"]
    assert "## Preference exceptions" in report
    exception_section = report.split("## Preference exceptions", 1)[1].split("\n## ", 1)[0]

    mismatches = []
    for row in state["schedule"]:
        source = state["session_by_id"][row["session_id"]]
        if (
            row["slot_id"] != source["preferred_slot"]
            or row["room_id"] != source["preferred_room"]
        ):
            mismatches.append(row["session_id"])

    for session_id in mismatches:
        assert session_id in exception_section


def test_report_contains_audit_and_a_complete_program_grid(state):
    """The report includes the required audit sections and all scheduled sessions."""
    report = state["report"]
    for heading in (
        "## Allocation summary",
        "## Constraint audit",
        "## Preference score",
        "## Preference exceptions",
        "## Program grid",
    ):
        assert heading in report

    for marker in (
        "Session coverage",
        "Presenter availability",
        "Room capacity",
        "Audience-conflict",
        "Required sequencing",
    ):
        assert marker in report

    grid_section = report.split("## Program grid", 1)[1]
    grid_ids = set(
        re.findall(r"\|\s*S[1-5]\s*\|\s*[A-Z]+\s*\|\s*([A-Z]{2}\d{2})\s*\|", grid_section)
    )
    assert grid_ids == set(state["session_by_id"])

#!/usr/bin/env python3
"""State-based checks for the Harborlight Summit scheduling task."""

import csv
import math
import re
import unittest
from collections import Counter, defaultdict
from pathlib import Path

APP = Path("/app")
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


def read_csv(name):
    with (APP / name).open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def tokens(value):
    return {part.strip() for part in value.split(";") if part.strip()}


class HarborlightScheduleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sessions = read_csv("sessions.csv")
        cls.slots = read_csv("slots.csv")
        cls.rooms = read_csv("rooms.csv")
        cls.speakers = read_csv("speakers.csv")
        cls.dependencies = read_csv("dependencies.csv")
        cls.audience_conflicts = read_csv("audience_conflicts.csv")
        cls.output_path = APP / "schedule.csv"
        cls.report_path = APP / "program_report.md"
        if cls.output_path.exists():
            cls.schedule = read_csv("schedule.csv")
        else:
            cls.schedule = []
        cls.report = (
            cls.report_path.read_text(encoding="utf-8")
            if cls.report_path.exists()
            else ""
        )
        cls.session_by_id = {row["session_id"]: row for row in cls.sessions}
        cls.slot_by_id = {row["slot_id"]: row for row in cls.slots}
        cls.slot_order = {
            row["slot_id"]: int(row["order_index"]) for row in cls.slots
        }
        cls.room_by_id = {row["room_id"]: row for row in cls.rooms}
        cls.speaker_by_id = {row["speaker_id"]: row for row in cls.speakers}
        cls.output_by_id = {row.get("session_id", ""): row for row in cls.schedule}

    def require_outputs(self):
        self.assertTrue(self.output_path.is_file(), "Missing /app/schedule.csv")
        self.assertTrue(self.report_path.is_file(), "Missing /app/program_report.md")
        self.assertTrue(self.schedule, "schedule.csv has no data rows")

    def test_schedule_has_exact_required_columns(self):
        """The program export uses the documented, machine-readable schema."""
        self.require_outputs()
        with self.output_path.open(newline="", encoding="utf-8") as handle:
            reader = csv.reader(handle)
            self.assertEqual(next(reader), EXPECTED_COLUMNS)

    def test_every_source_session_is_scheduled_once(self):
        """All 18 source sessions appear exactly once, with no extras."""
        self.require_outputs()
        counts = Counter(row.get("session_id", "") for row in self.schedule)
        self.assertEqual(set(counts), set(self.session_by_id))
        self.assertTrue(all(count == 1 for count in counts.values()))
        self.assertEqual(len(self.schedule), len(self.sessions))

    def test_session_metadata_matches_the_source_register(self):
        """Titles, tracks, and P90 attendance are not silently altered."""
        self.require_outputs()
        for row in self.schedule:
            source = self.session_by_id[row["session_id"]]
            self.assertEqual(row["title"], source["title"])
            self.assertEqual(row["track"], source["track"])
            self.assertEqual(int(row["attendance_p90"]), int(source["attendance_p90"]))

    def test_slot_day_and_times_match_the_slot_register(self):
        """The exported day and times agree with the canonical slot table."""
        self.require_outputs()
        for row in self.schedule:
            self.assertIn(row["slot_id"], self.slot_by_id)
            slot = self.slot_by_id[row["slot_id"]]
            self.assertEqual(row["day"], slot["day"])
            self.assertEqual(row["start_time"], slot["start_time"])
            self.assertEqual(row["end_time"], slot["end_time"])

    def test_room_name_matches_the_room_register(self):
        """Room IDs resolve to the canonical room names."""
        self.require_outputs()
        for row in self.schedule:
            self.assertIn(row["room_id"], self.room_by_id)
            self.assertEqual(row["room_name"], self.room_by_id[row["room_id"]]["room_name"])

    def test_every_assignment_respects_allowed_and_locked_slots(self):
        """Session time windows and any locked slot are hard constraints."""
        self.require_outputs()
        for row in self.schedule:
            source = self.session_by_id[row["session_id"]]
            self.assertIn(row["slot_id"], tokens(source["allowed_slots"]))
            if source["locked_slot"].strip():
                self.assertEqual(row["slot_id"], source["locked_slot"])

    def test_a_room_never_hosts_two_sessions_in_one_slot(self):
        """Each room-slot pair is unique."""
        self.require_outputs()
        pairs = [(row["slot_id"], row["room_id"]) for row in self.schedule]
        self.assertEqual(len(pairs), len(set(pairs)))

    def test_no_slot_exceeds_its_open_room_count(self):
        """A closed room cannot be counted as extra slot capacity."""
        self.require_outputs()
        counts = Counter(row["slot_id"] for row in self.schedule)
        for slot_id, count in counts.items():
            open_rooms = sum(
                slot_id not in tokens(room["unavailable_slots"])
                for room in self.rooms
            )
            self.assertLessEqual(count, open_rooms)
            self.assertLessEqual(count, 4)

    def test_each_room_has_sufficient_capacity(self):
        """The room capacity covers the session's P90 attendance estimate."""
        self.require_outputs()
        for row in self.schedule:
            room = self.room_by_id[row["room_id"]]
            session = self.session_by_id[row["session_id"]]
            self.assertGreaterEqual(int(room["capacity"]), int(session["attendance_p90"]))

    def test_each_room_supplies_all_required_features(self):
        """Every requested AV or room feature is present as an exact token."""
        self.require_outputs()
        for row in self.schedule:
            room_features = tokens(self.room_by_id[row["room_id"]]["features"])
            required = tokens(self.session_by_id[row["session_id"]]["required_features"])
            self.assertTrue(required.issubset(room_features))

    def test_no_room_is_used_during_a_closure(self):
        """Room blackout slots are enforced."""
        self.require_outputs()
        for row in self.schedule:
            unavailable = tokens(self.room_by_id[row["room_id"]]["unavailable_slots"])
            self.assertNotIn(row["slot_id"], unavailable)

    def test_track_sessions_do_not_overlap(self):
        """A track never has two sessions running in the same slot."""
        self.require_outputs()
        pairs = [(row["track"], row["slot_id"]) for row in self.schedule]
        self.assertEqual(len(pairs), len(set(pairs)))

    def test_all_presenters_exist_and_are_available(self):
        """Each named presenter exists and can attend the assigned slot."""
        self.require_outputs()
        for row in self.schedule:
            session = self.session_by_id[row["session_id"]]
            for speaker_id in tokens(session["presenter_ids"]):
                self.assertIn(speaker_id, self.speaker_by_id)
                availability = self.speaker_by_id[speaker_id]["available_slots"]
                self.assertTrue(
                    availability == "ALL" or row["slot_id"] in tokens(availability),
                    f"{speaker_id} is unavailable for {row['session_id']} in {row['slot_id']}",
                )

    def test_no_presenter_is_double_booked(self):
        """A presenter cannot be required in two simultaneous sessions."""
        self.require_outputs()
        assigned = defaultdict(list)
        for row in self.schedule:
            session = self.session_by_id[row["session_id"]]
            for speaker_id in tokens(session["presenter_ids"]):
                assigned[(speaker_id, row["slot_id"])].append(row["session_id"])
        for key, session_ids in assigned.items():
            self.assertEqual(len(session_ids), 1, f"Presenter clash {key}: {session_ids}")

    def test_audience_conflict_pairs_are_in_different_slots(self):
        """Explicitly conflicting audience groups are never scheduled in parallel."""
        self.require_outputs()
        for conflict in self.audience_conflicts:
            slot_a = self.output_by_id[conflict["session_a"]]["slot_id"]
            slot_b = self.output_by_id[conflict["session_b"]]["slot_id"]
            self.assertNotEqual(slot_a, slot_b, conflict["reason"])

    def test_session_dependencies_are_respected(self):
        """Before and immediately-before relationships use the supplied slot order."""
        self.require_outputs()
        for dependency in self.dependencies:
            first = self.output_by_id[dependency["before_session"]]["slot_id"]
            second = self.output_by_id[dependency["after_session"]]["slot_id"]
            difference = self.slot_order[second] - self.slot_order[first]
            if dependency["relation"] == "immediately_before":
                self.assertEqual(difference, 1)
            elif dependency["relation"] == "before":
                self.assertGreater(difference, 0)
            else:
                self.fail(f"Unknown dependency relation: {dependency['relation']}")

    def test_preference_score_meets_threshold_and_report_matches(self):
        """The weighted score is at least 85% and the report gives the true score."""
        self.require_outputs()
        weight_sum = sum(int(row["priority_weight"]) for row in self.sessions)
        maximum = 2 * weight_sum
        earned = 0
        for row in self.schedule:
            source = self.session_by_id[row["session_id"]]
            weight = int(source["priority_weight"])
            if row["slot_id"] == source["preferred_slot"]:
                earned += weight
            if row["room_id"] == source["preferred_room"]:
                earned += weight
        self.assertGreaterEqual(earned, math.ceil(maximum * 0.85))
        # The three unavailable slot preferences cap the feasible optimum at 75;
        # the reference schedule attains that upper bound while matching all rooms.
        self.assertEqual(earned, 75)
        match = re.search(r"Preference score:\s*\*{0,2}(\d+)\s*/\s*(\d+)", self.report)
        self.assertIsNotNone(match, "Report must state 'Preference score: earned / maximum'")
        self.assertEqual((int(match.group(1)), int(match.group(2))), (earned, maximum))

    def test_report_documents_all_preference_exceptions(self):
        """Every missed slot or room preference is called out in the exception section."""
        self.require_outputs()
        self.assertIn("## Preference exceptions", self.report)
        exception_section = self.report.split("## Preference exceptions", 1)[1].split("\n## ", 1)[0]
        mismatches = []
        for row in self.schedule:
            source = self.session_by_id[row["session_id"]]
            if row["slot_id"] != source["preferred_slot"] or row["room_id"] != source["preferred_room"]:
                mismatches.append(row["session_id"])
        for session_id in mismatches:
            self.assertIn(session_id, exception_section)

    def test_report_contains_audit_and_a_complete_program_grid(self):
        """The report includes the required audit sections and all scheduled sessions."""
        self.require_outputs()
        for heading in ("## Allocation summary", "## Constraint audit", "## Preference score", "## Preference exceptions", "## Program grid"):
            self.assertIn(heading, self.report)
        for marker in ("Session coverage", "Presenter availability", "Room capacity", "Audience-conflict", "Required sequencing"):
            self.assertIn(marker, self.report)
        grid_section = self.report.split("## Program grid", 1)[1]
        grid_ids = set(re.findall(r"\|\s*S[1-5]\s*\|\s*[A-Z]+\s*\|\s*([A-Z]{2}\d{2})\s*\|", grid_section))
        self.assertEqual(grid_ids, set(self.session_by_id))


if __name__ == "__main__":
    unittest.main(verbosity=2)

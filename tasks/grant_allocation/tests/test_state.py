import csv
from pathlib import Path

OUT = Path("/app/output")
EXPECTED_IDS = {"A101", "A102", "A108"}

def read_decisions():
    with (OUT / "decisions.csv").open(newline="") as f:
        return list(csv.DictReader(f))

def test_decisions_file_has_all_applications_and_required_columns():
    rows = read_decisions()
    assert len(rows) == 8
    assert list(rows[0]) == ["application_id", "organization", "decision", "awarded_amount", "rank", "rationale"]
    assert {r["application_id"] for r in rows} == {f"A{i}" for i in [101,102,103,104,105,106,107,108]}

def test_award_selection_matches_policy():
    rows = read_decisions()
    awarded = {r["application_id"] for r in rows if r["decision"] == "AWARDED"}
    assert awarded == EXPECTED_IDS

def test_award_amounts_are_full_requests():
    rows = {r["application_id"]: r for r in read_decisions()}
    expected = {"A101": 18000, "A102": 15000, "A108": 12000}
    assert {k: int(rows[k]["awarded_amount"]) for k in expected} == expected

def test_rural_reserve_is_fulfilled():
    rows = read_decisions()
    awarded_rural = [r for r in rows if r["decision"] == "AWARDED" and r["application_id"] == "A102"]
    assert len(awarded_rural) == 1

def test_ineligible_application_is_not_awarded_and_rank_is_blank():
    row = next(r for r in read_decisions() if r["application_id"] == "A105")
    assert row["decision"] == "NOT_AWARDED"
    assert int(row["awarded_amount"]) == 0
    assert row["rank"] == ""

def test_general_ranking_positions():
    rows = {r["application_id"]: r for r in read_decisions()}
    expected = {
        "A101": "1",
        "A108": "2",
        "A103": "3",
        "A102": "4",
        "A106": "5",
        "A104": "6",
        "A107": "7",
    }
    for aid, rank in expected.items():
        assert rows[aid]["rank"] == rank

def test_one_award_per_organization():
    rows = [r for r in read_decisions() if r["decision"] == "AWARDED"]
    organizations = [r["organization"] for r in rows]
    assert len(organizations) == len(set(organizations))

def test_all_decisions_have_rationale_and_valid_amounts():
    for row in read_decisions():
        assert row["rationale"].strip()
        assert row["decision"] in {"AWARDED", "NOT_AWARDED"}
        assert int(row["awarded_amount"]) >= 0
        assert (row["decision"] == "AWARDED") == (int(row["awarded_amount"]) > 0)

def test_summary_totals_and_awarded_ids():
    summary = (OUT / "summary.md").read_text()
    assert "Budget: $50,000" in summary
    assert "Total awarded: $45,000" in summary
    assert "Unspent balance: $5,000" in summary
    assert "Number of awards: 3" in summary
    assert "A102, A101, A108" in summary or "A101, A102, A108" in summary or "A102, A108, A101" in summary or "A101, A108, A102" in summary or "A108, A102, A101" in summary or "A108, A101, A102"

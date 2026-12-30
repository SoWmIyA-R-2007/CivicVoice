import csv
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_every_source_row_is_complete_and_its_file_exists():
    with (ROOT / "data" / "sources.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len({r["doc_id"] for r in rows}) == len(rows) >= 7
    for r in rows:
        blank = [k for k, v in r.items() if not v and k != "as_on"]  # as_on may be unknown
        assert not blank, (r["doc_id"], blank)
        assert r["doc_type"] in {"act", "scheme"}
        assert r["source_url"].startswith("https://")
        assert (ROOT / r["path"]).stat().st_size > 0
        date.fromisoformat(r["retrieved_on"])
        if r["as_on"]:
            assert date.fromisoformat(r["as_on"]) <= date.fromisoformat(r["retrieved_on"])


def test_no_raw_document_is_missing_from_the_table():
    with (ROOT / "data" / "sources.csv").open(encoding="utf-8", newline="") as f:
        listed = {r["path"] for r in csv.DictReader(f)}
    assert {f"data/raw/{p.name}" for p in (ROOT / "data" / "raw").iterdir()} == listed

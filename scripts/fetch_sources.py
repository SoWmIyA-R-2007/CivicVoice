"""Downloads the approved official documents into data/raw and writes data/sources.csv.

Run once the team has approved the list: python scripts/fetch_sources.py
Pages in BY_HAND are saved from a browser because their sites block or fail automated access.
as_on is left blank; fill it only from a date printed in the document.
"""
import csv
import sys
import time
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IC = "https://indiacode.gov.in/server/api/core/bitstreams/{}/content"
FIELDS = ["doc_id", "doc_type", "title", "jurisdiction", "path", "source_url", "source_org",
          "as_on", "retrieved_on", "licence_note"]

# doc_id, doc_type, title, jurisdiction, file name, url, source_org
DOWNLOADS = [
    ("rti2005", "act", "Right to Information Act, 2005", "central", "rti2005.pdf",
     IC.format("78f68a27-8902-4081-8d53-a3932264ca52"), "India Code"),
    ("cpa2019", "act", "Consumer Protection Act, 2019", "central", "cpa2019.pdf",
     IC.format("0fafbf84-a511-49f7-a923-9bc4f5c54e68"), "India Code"),
    ("pudhumai_penn", "scheme", "Pudhumai Penn", "tamil_nadu", "pudhumai_penn.html",
     "https://www.tnsocialwelfare.tn.gov.in/en/specilisationswoman-welfare/pudhumai-penn",
     "Social Welfare and Women Empowerment Department, Tamil Nadu"),
    ("tamil_pudhalvan", "scheme", "Tamil Pudhalvan", "tamil_nadu", "tamil_pudhalvan.html",
     "https://www.tnsocialwelfare.tn.gov.in/en/specilisationswoman-welfare/tamil-pudhalvan",
     "Social Welfare and Women Empowerment Department, Tamil Nadu"),
    ("pm_kisan", "scheme", "PM-KISAN", "central", "pm_kisan.pdf",
     "https://pmkisan.gov.in/Documents/RevisedPM-KISANOperationalGuidelines(English).pdf",
     "Ministry of Agriculture and Farmers Welfare"),
    ("pmay_u2", "scheme", "Pradhan Mantri Awas Yojana - Urban 2.0", "central", "pmay_u2.html",
     "https://pmaymis.gov.in/PMAYMIS2_2024/faq.html", "Ministry of Housing and Urban Affairs"),
    ("pmuy", "scheme", "Pradhan Mantri Ujjwala Yojana", "central", "pmuy.html",
     "https://pmuy.gov.in/ujjwala2.html", "Ministry of Petroleum and Natural Gas"),
]
BY_HAND = ["kmut", "cmchis", "pmjay"]  # see docs/sources_to_approve.md


def looks_right(name, body):
    if name.endswith(".pdf"):
        return body.startswith(b"%PDF")
    return b"<html" in body[:5000].lower() and len(body) > 1000


def main():
    raw, table = ROOT / "data" / "raw", ROOT / "data" / "sources.csv"
    rows = {}
    if table.exists():
        with table.open(encoding="utf-8", newline="") as f:
            rows = {r["doc_id"]: r for r in csv.DictReader(f)}
    failed = []
    for doc_id, kind, title, area, name, url, org in DOWNLOADS:
        if (raw / name).exists() and doc_id in rows:
            print("have  ", doc_id)
            continue
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (student research; low volume)"})
            with urllib.request.urlopen(req, timeout=30) as r:
                body = r.read()
            if not looks_right(name, body):
                raise ValueError("unexpected content")
        except Exception as e:
            failed.append(doc_id)
            print("FAILED", doc_id, type(e).__name__, e)
        else:
            (raw / name).write_bytes(body)
            rows[doc_id] = dict(zip(FIELDS, [doc_id, kind, title, area, f"data/raw/{name}", url, org, "",
                                             date.today().isoformat(), "Reproduced with acknowledgement; check site terms"]))
            print("saved ", doc_id, len(body), "bytes")
        time.sleep(3)
    with table.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, FIELDS)
        w.writeheader()
        w.writerows(rows.values())
    print("Still to save by hand:", [d for d in BY_HAND if d not in rows])
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

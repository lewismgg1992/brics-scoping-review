"""Step 2. Clean the raw snapshot and build the universe (Appendix A.2).

1. Drop records whose title does not contain the acronym BRIC or BRICS
   (OpenAlex stems search words, so the query returns some noise).
2. Drop duplicates by normalized title, keeping the most cited record.
3. Flag works that use the BRICS countries only as a statistical sample (E1).

Outputs:
    data/universe.csv       one row per work, without abstracts
    data/cleaning_log.csv   records removed and why

Usage:
    python scripts/02_build_universe.py [path/to/raw.jsonl]
"""

import os
import sys

from common import (ACRONYM_IN_TITLE, DATA, is_statistical_sample, latest_raw,
                    normalize_title, period_of, read_jsonl, write_csv)

FIELDS = ["id", "title", "year", "period", "language", "type", "cited_by_count",
          "subfield", "field_id", "countries", "has_abstract", "statistical_sample_e1"]


def build(records):
    removed, kept = [], []
    for r in records:
        if not ACRONYM_IN_TITLE.search(r.get("title") or ""):
            removed.append({"id": r["id"], "title": r.get("title"), "reason": "acronym_not_in_title"})
        else:
            kept.append(r)

    best = {}
    for r in kept:
        key = normalize_title(r["title"])
        if key not in best or (r["cited_by_count"] or 0) > (best[key]["cited_by_count"] or 0):
            best[key] = r
    keep_ids = {r["id"] for r in best.values()}
    universe = []
    for r in kept:
        if r["id"] in keep_ids:
            universe.append(r)
        else:
            removed.append({"id": r["id"], "title": r["title"], "reason": "duplicate_title",
                            "kept_id": best[normalize_title(r["title"])]["id"]})

    rows = []
    for r in universe:
        rows.append({
            "id": r["id"], "title": r["title"], "year": r["year"],
            "period": period_of(r["year"]), "language": r["language"], "type": r["type"],
            "cited_by_count": r["cited_by_count"], "subfield": r.get("subfield") or "",
            "field_id": r.get("field_id") or "", "countries": ";".join(r.get("countries") or []),
            "has_abstract": int(bool(r.get("abstract"))),
            "statistical_sample_e1": int(is_statistical_sample(r["title"], r.get("abstract"))),
        })
    rows.sort(key=lambda x: (-(x["cited_by_count"] or 0), x["id"]))
    return rows, removed


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else latest_raw()
    records = read_jsonl(path)
    rows, removed = build(records)
    write_csv(os.path.join(DATA, "universe.csv"), rows, FIELDS)
    write_csv(os.path.join(DATA, "cleaning_log.csv"), removed, ["id", "title", "reason", "kept_id"])
    n_noise = sum(1 for r in removed if r["reason"] == "acronym_not_in_title")
    print(f"Raw records: {len(records)}")
    print(f"Removed, acronym not in title: {n_noise}")
    print(f"Removed, duplicate titles: {len(removed) - n_noise}")
    print(f"Universe: {len(rows)} works; flagged E1: {sum(r['statistical_sample_e1'] for r in rows)}")


if __name__ == "__main__":
    main()

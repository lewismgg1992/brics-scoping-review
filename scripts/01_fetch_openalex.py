"""Step 1. Run the OpenAlex query of Appendix A.1 and save a raw snapshot.

Output: data/raw/openalex_YYYY-MM-DD.jsonl, one record per work with the
fields the later steps need. Abstracts are rebuilt from OpenAlex's inverted
index. The raw snapshot is not versioned (see .gitignore) because abstracts
belong to their publishers; anyone can rebuild it with this script.

Usage:
    python scripts/01_fetch_openalex.py [--mailto you@example.org]
"""

import argparse
import datetime
import json
import os
import time
import urllib.parse
import urllib.request

from common import OPENALEX_FILTER, OPENALEX_SELECT, RAW, write_jsonl

API = "https://api.openalex.org/works"


def rebuild_abstract(inverted):
    if not inverted:
        return None
    positions = {}
    for word, idxs in inverted.items():
        for i in idxs:
            positions[i] = word
    return " ".join(positions[i] for i in sorted(positions))


def slim(work):
    topic = work.get("primary_topic") or {}
    countries = sorted({c for a in work.get("authorships") or [] for c in a.get("countries") or []})
    return {
        "id": work["id"].rsplit("/", 1)[-1],
        "title": work.get("display_name"),
        "year": work.get("publication_year"),
        "language": work.get("language"),
        "type": work.get("type"),
        "cited_by_count": work.get("cited_by_count"),
        "subfield": (topic.get("subfield") or {}).get("display_name"),
        "field_id": ((topic.get("field") or {}).get("id") or "").rsplit("/", 1)[-1] or None,
        "countries": countries,
        "abstract": rebuild_abstract(work.get("abstract_inverted_index")),
    }


def fetch(mailto=None):
    cursor, records, total = "*", [], None
    while cursor:
        params = {"filter": OPENALEX_FILTER, "select": OPENALEX_SELECT,
                  "per-page": "200", "cursor": cursor}
        if mailto:
            params["mailto"] = mailto
        url = API + "?" + urllib.parse.urlencode(params)
        with urllib.request.urlopen(url, timeout=60) as r:
            page = json.load(r)
        total = page["meta"]["count"]
        records.extend(slim(w) for w in page["results"])
        cursor = page["meta"].get("next_cursor") if page["results"] else None
        print(f"  {len(records)}/{total}")
        time.sleep(0.2)
    return records, total


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mailto", help="e-mail for OpenAlex's polite pool (optional)")
    args = ap.parse_args()
    records, total = fetch(args.mailto)
    today = datetime.date.today().isoformat()
    path = os.path.join(RAW, f"openalex_{today}.jsonl")
    write_jsonl(path, records)
    print(f"Saved {len(records)} records (OpenAlex count: {total}) to {path}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Scoping review of the BRICS literature: second round of review.

Two tasks requested by the external reviewer:

  A. Affiliation by period: share of works in the universe with at least one
     author affiliated with a Latin American institution, by period and
     regardless of the language of publication.
  B. Robustness check: a random sample of eligible works in the universe,
     outside the 110 already coded, to be coded with the same categories and
     compared with the most cited works (the comparison itself is done by
     07_random_sample_comparison.py).

The script uses only the Python standard library (3.8 or later) and repeats the
article's query and cleaning (section 3.1 and Appendix A.1).

------------------------------------------------------------------------------
HOW TO USE IT
------------------------------------------------------------------------------
Step 1. Download the universe once and save it:

    python scripts/robustness_affiliation.py fetch

    Saves data/raw/openalex_<date>.jsonl. Requires access to api.openalex.org.
    With --until 2026-10-07 (the default) works published after the article's
    query are discarded. Records indexed after that date can still enter, so the
    total will not match the article's 2,880 exactly. On the download of
    November 24, 2026 the same query returned 3,526 records and 3,458 cleaned
    works (26 without the acronym in the title and 42 duplicates): OpenAlex
    expanded its index after October, mainly in 2024-2026 (1,649 works against
    1,134).

    The run of November 24, 2026 was made without a local Python installation:
    from a Chrome tab open on api.openalex.org (driven by Claude in Chrome), the
    pages were downloaded with fetch() in JavaScript, Pyodide was loaded
    (cdn.jsdelivr.net/pyodide) and this same code was run on the JSONL file
    written to Pyodide's file system.

Step 2. Affiliation by period (task A):

    python scripts/robustness_affiliation.py affiliation --snapshot data/raw/openalex_<date>.jsonl

    Writes <out>/affiliation_by_period.csv. For each period it reports:
    - works in the cleaned universe;
    - works with at least one country of affiliation (and the % without data);
    - works with at least one Latin American author, with and without Brazil,
      as % of all works and as % of works with country data;
    - the same counts excluding the works flagged by rule E1;
    - the cross between Latin American affiliation and language (en / es / pt).

Step 3. Random sample (task B):

    python scripts/robustness_affiliation.py sample --snapshot data/raw/openalex_<date>.jsonl \
        --coded-sample data/sample/sample_coded.csv --n 40 --seed 20261124

    Writes <out>/random_sample.csv with an ordered list of candidates, twice
    the quota (n), stratified by period in proportion to the eligible universe,
    with empty columns for screening and coding.

    Rule of use: code in the order of the "order" column within each period. If
    a candidate does not meet the screening criteria, record the reason and move
    to the next one in the same period until the period's quota
    ("period_quota") is filled. Replacements thus follow an order fixed in
    advance that nobody chooses by hand.

    If a period runs out of candidates, more are requested with
    --candidates-per-period PERIOD=N (repeatable). The first 2 x quota do not
    change: the order within each period depends only on the eligible universe
    and the seed. Used on November 24, 2026 with 2009-2015=24 (see
    docs/round4/sampling_notes.md).

Definitions:
- Eligible universe for the random sample: cleaned universe, with abstract, not
  flagged by E1 and outside the 110 works already coded. Screening criteria are
  applied by reading the title and abstract, and confirmed against the full
  text, as in the article.
- Latin America: the 19 countries in LATIN_AMERICA, including Brazil. Results
  are reported with and without Brazil.
- Periods: 2006-2008, 2009-2015, 2016-2020, 2021-2023 and 2024-2026.
- Country: taken from authorships[].countries and
  authorships[].institutions[].country_code. "With country data" means that at
  least one author has a country. Missing data are uneven across periods (48%
  in 2009-2015 and 28% in 2024-2026 on November 24, 2026), so the comparable
  shares are those computed on works with data.

Result of task A (November 24, 2026): data/snapshot_2026-11-24/affiliation_by_period.csv.

This is the English version of the working script used during the review
(robustez_afiliacion.py, SHA-256 5abd665f...). Identifiers, messages and output
column names were translated; the query, cleaning, quotas and random draw are
unchanged and produce the same candidates in the same order.
"""

import argparse
import csv
import datetime
import json
import os
import random
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request

# ---------------------------------------------------------------------------
# The article's query (Appendix A.1): identical to scripts/common.py
# ---------------------------------------------------------------------------
TERMS = [
    "cooperation", "cooperación", "cooperação",
    "institution", "institutional", "institución", "instituição",
    "summit", "cumbre", "cúpula",
    '"global governance"', "gobernanza", "governança",
    "forum", "foro", "club", "grouping",
    '"foreign policy"', '"política exterior"', '"política externa"',
    '"New Development Bank"',
    "multilateralism", "multilateralismo",
    "expansion", "membership",
]


def openalex_filter(until):
    parts = [
        "title.search:BRICS",
        "publication_year:2001-2026",
        "language:en|es|pt",
        "type:article|book-chapter|book|review",
        "primary_topic.field.id:33|20|14",
        "title_and_abstract.search:" + " OR ".join(TERMS),
    ]
    if until:
        parts.append("to_publication_date:" + until)
    return ",".join(parts)


SELECT = ("id,display_name,publication_year,language,type,cited_by_count,"
          "authorships,abstract_inverted_index")

PERIODS = [(2006, 2008, "2006-2008"), (2009, 2015, "2009-2015"), (2016, 2020, "2016-2020"),
           (2021, 2023, "2021-2023"), (2024, 2026, "2024-2026")]

LATIN_AMERICA = {"AR", "BO", "BR", "CL", "CO", "CR", "CU", "DO", "EC", "SV",
                 "GT", "HN", "MX", "NI", "PA", "PY", "PE", "UY", "VE"}

ACRONYM_IN_TITLE = re.compile(r"\bBRICS?\b", re.IGNORECASE)

ECONOMETRIC = [r"panel", r"ardl", r"cointegrat\w*", r"gmm", r"nexus", r"emissions?", r"co2",
               r"carbon", r"ecological footprint", r"granger", r"var model",
               r"vector autoregressi\w*", r"quantile", r"regression", r"econometric\w*",
               r"stock markets?", r"volatility", r"spillovers?", r"garch",
               r"environmental kuznets", r"ekc", r"pollution",
               r"environmental (?:quality|degradation)", r"financial development",
               r"non-?linear", r"load capacity factor"]
POLITICAL = [r"cooperation", r"cooperación", r"cooperação", r"summit", r"cumbre",
             r"cúpula", r"foreign policy", r"política exterior", r"política externa",
             r"global governance", r"gobernanza", r"governança", r"club", r"bloc",
             r"bloque", r"bloco", r"forum", r"foro", r"grouping",
             r"new development bank", r"multilateral\w*", r"geopolitic\w*",
             r"enlargement", r"expansion", r"membership", r"diplomac\w*"]
ECON_RE = re.compile(r"\b(" + "|".join(ECONOMETRIC) + r")\b", re.IGNORECASE)
POL_RE = re.compile(r"\b(" + "|".join(POLITICAL) + r")\b", re.IGNORECASE)


def period_of(year):
    for lo, hi, label in PERIODS:
        if lo <= int(year) <= hi:
            return label
    return None


def normalize_title(t):
    t = unicodedata.normalize("NFKD", t or "")
    t = "".join(c for c in t if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9]+", "", t)


def abstract_text(inv):
    if not inv:
        return ""
    pos = {}
    for word, idx in inv.items():
        for i in idx:
            pos[i] = word
    return " ".join(pos[i] for i in sorted(pos))


def is_e1(title, abstract):
    return bool(ECON_RE.search((title or "") + " " + (abstract or ""))) and not POL_RE.search(title or "")


def countries(work):
    cc = set()
    for a in work.get("authorships") or []:
        for c in a.get("countries") or []:
            cc.add(c.upper())
        for inst in a.get("institutions") or []:
            if inst.get("country_code"):
                cc.add(inst["country_code"].upper())
    return cc


def first_author_countries(work):
    au = work.get("authorships") or []
    if not au:
        return set()
    a = au[0]
    cc = {c.upper() for c in a.get("countries") or []}
    cc |= {i["country_code"].upper() for i in a.get("institutions") or [] if i.get("country_code")}
    return cc


# ---------------------------------------------------------------------------
# Step 1: download
# ---------------------------------------------------------------------------
def fetch(until, mailto, api_key, out_dir):
    """Download by numbered pages (page=1, 2, ...).

    As of November 24, 2026, OpenAlex requires a free key to page with a
    cursor; with page= no key is needed up to 10,000 results, and this universe
    has about 3,500. Results are sorted by year and identifiers repeated across
    pages are discarded.
    """
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, f"openalex_{datetime.date.today().isoformat()}.jsonl")
    page, n, total, seen = 1, 0, None, set()
    with open(out, "w", encoding="utf-8") as f:
        while True:
            q = {"filter": openalex_filter(until), "select": SELECT, "per-page": "200",
                 "page": str(page), "sort": "publication_year:asc"}
            if mailto:
                q["mailto"] = mailto
            if api_key:
                q["api_key"] = api_key
            url = "https://api.openalex.org/works?" + urllib.parse.urlencode(q)
            with urllib.request.urlopen(url, timeout=60) as r:
                data = json.load(r)
            total = data["meta"]["count"]
            for w in data["results"]:
                if w["id"] in seen:
                    continue
                seen.add(w["id"])
                f.write(json.dumps(w, ensure_ascii=False) + "\n")
                n += 1
            if not data["results"] or n >= total:
                break
            page += 1
            time.sleep(0.2)
    print(f"{n} records saved to {out} (OpenAlex reports {total})")
    return out


# ---------------------------------------------------------------------------
# Cleaning (section 3.1, step 2)
# ---------------------------------------------------------------------------
def universe(snapshot):
    raw = [json.loads(l) for l in open(snapshot, encoding="utf-8") if l.strip()]
    with_acronym = [w for w in raw if ACRONYM_IN_TITLE.search(w.get("display_name") or "")]
    by_title = {}
    for w in with_acronym:
        k = normalize_title(w.get("display_name"))
        if k not in by_title or (w.get("cited_by_count") or 0) > (by_title[k].get("cited_by_count") or 0):
            by_title[k] = w
    rows = []
    for w in by_title.values():
        per = period_of(w["publication_year"])
        if not per:
            continue
        ab = abstract_text(w.get("abstract_inverted_index"))
        rows.append({
            "id": w["id"].rsplit("/", 1)[-1], "title": w.get("display_name") or "",
            "year": w["publication_year"], "period": per, "language": w.get("language"),
            "type": w.get("type"), "cited_by_count": w.get("cited_by_count") or 0,
            "abstract": ab, "e1": is_e1(w.get("display_name"), ab),
            "countries": countries(w), "first_author_countries": first_author_countries(w),
        })
    print(f"Records: {len(raw)}; without the acronym in the title: {len(raw) - len(with_acronym)}; "
          f"duplicates: {len(with_acronym) - len(by_title)}; universe: {len(rows)}")
    return rows


# ---------------------------------------------------------------------------
# Step 2: affiliation by period
# ---------------------------------------------------------------------------
def pct(k, n):
    return f"{100 * k / n:.1f}" if n else ""


def affiliation(rows, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    out = []
    for subset_name, subset in (("universe", rows), ("universe_excluding_E1", [r for r in rows if not r["e1"]])):
        for _, _, per in PERIODS + [(0, 0, "Total")]:
            rs = subset if per == "Total" else [r for r in subset if r["period"] == per]
            n = len(rs)
            data = [r for r in rs if r["countries"]]
            la = [r for r in rs if r["countries"] & LATIN_AMERICA]
            la_no_br = [r for r in rs if r["countries"] & (LATIN_AMERICA - {"BR"})]
            br = [r for r in rs if "BR" in r["countries"]]
            fa_la = [r for r in rs if r["first_author_countries"] & LATIN_AMERICA]
            es_pt = [r for r in rs if r["language"] in ("es", "pt")]
            la_en = [r for r in la if r["language"] == "en"]
            la_espt = [r for r in la if r["language"] in ("es", "pt")]
            espt_no_la = [r for r in es_pt if r["countries"] and not (r["countries"] & LATIN_AMERICA)]
            out.append({
                "subset": subset_name, "period": per, "works": n,
                "with_country_data": len(data), "pct_without_country_data": pct(n - len(data), n),
                "with_latin_american_author": len(la), "pct_la_of_all": pct(len(la), n),
                "pct_la_of_works_with_data": pct(len(la), len(data)),
                "la_excluding_brazil": len(la_no_br),
                "pct_la_excluding_brazil_of_works_with_data": pct(len(la_no_br), len(data)),
                "brazil": len(br), "latin_american_first_author": len(fa_la),
                "in_es_or_pt": len(es_pt), "pct_es_or_pt": pct(len(es_pt), n),
                "la_published_in_english": len(la_en), "la_published_in_es_or_pt": len(la_espt),
                "es_or_pt_without_la_author_with_data": len(espt_no_la),
            })
    path = os.path.join(out_dir, "affiliation_by_period.csv")
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    for r in out:
        print(r)
    print("Written:", path)


# ---------------------------------------------------------------------------
# Step 3: stratified random sample
# ---------------------------------------------------------------------------
CODING_COLS = ["screening_result", "exclusion_criterion", "approach", "theme_area", "theme_open_code_es",
               "methodology_group", "conceptualization", "conceptualization_term", "coded_from", "notes_es"]


def parse_candidates(specs):
    """Turn ["2009-2015=24", ...] into {"2009-2015": 24}."""
    out = {}
    valid = {p for _, _, p in PERIODS}
    for spec in specs or []:
        per, _, num = spec.partition("=")
        if per not in valid or not num.isdigit():
            raise SystemExit(f"invalid --candidates-per-period: {spec!r} (format PERIOD=N, e.g. 2009-2015=24)")
        out[per] = int(num)
    return out


def sample(rows, coded_csv, n, seed, out_dir, candidates_per_period=None):
    """Random sample stratified by period.

    candidates_per_period: {period: number} to request, in those periods, a
    different number of candidates instead of 2 x quota. It does not change the
    eligible universe, the seed or the shuffle: shuffle is applied to the whole
    pool of each period, in the order of PERIODS, and the number of candidates
    only decides how many are taken from that shuffled list. The first
    2 x quota are always the same.
    """
    candidates_per_period = candidates_per_period or {}
    coded = set()
    if coded_csv and os.path.exists(coded_csv):
        coded = {r["openalex_id"] for r in csv.DictReader(open(coded_csv, encoding="utf-8"))}
    elig = [r for r in rows if r["abstract"] and not r["e1"] and r["id"] not in coded]
    print(f"Eligible universe: {len(elig)} (with abstract, not flagged by E1, outside the {len(coded)} coded works)")
    rng = random.Random(seed)
    tot = len(elig)
    # Quotas proportional to the eligible universe (largest remainder method)
    sizes = {p: sum(1 for r in elig if r["period"] == p) for _, _, p in PERIODS}
    raw_q = {p: n * s / tot for p, s in sizes.items()}
    quota = {p: int(q) for p, q in raw_q.items()}
    for p in sorted(raw_q, key=lambda p: raw_q[p] - quota[p], reverse=True)[: n - sum(quota.values())]:
        quota[p] += 1
    out = []
    for _, _, p in PERIODS:
        pool = sorted((r for r in elig if r["period"] == p), key=lambda r: r["id"])
        rng.shuffle(pool)
        k_max = candidates_per_period.get(p, 2 * quota[p])
        for k, r in enumerate(pool[:k_max], 1):
            out.append({"period": p, "period_quota": quota[p], "order": k, "openalex_id": r["id"],
                        "year": r["year"], "language": r["language"], "type": r["type"],
                        "cited_by_count": r["cited_by_count"], "title": r["title"], "abstract": r["abstract"],
                        **{c: "" for c in CODING_COLS}})
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "random_sample.csv")
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print("Quotas by period:", quota)
    detail = "twice the quota" + (f", except {candidates_per_period}" if candidates_per_period else "")
    print(f"Candidates: {len(out)} ({detail}). Seed: {seed}. Written: {path}")


# ---------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("fetch")
    d.add_argument("--until", default="2026-10-07", help="latest publication date (empty = no limit)")
    d.add_argument("--mailto", default="", help="e-mail for the OpenAlex polite pool (optional)")
    d.add_argument("--api-key", default="", help="free OpenAlex key (optional)")
    d.add_argument("--out", default="data/raw")
    a = sub.add_parser("affiliation")
    a.add_argument("--snapshot", required=True)
    a.add_argument("--out", default="outputs/round4")
    m = sub.add_parser("sample")
    m.add_argument("--snapshot", required=True)
    m.add_argument("--coded-sample", default="data/sample/sample_coded.csv")
    m.add_argument("--n", type=int, default=40)
    m.add_argument("--seed", type=int, default=20261124)
    m.add_argument("--out", default="outputs/round4")
    m.add_argument("--candidates-per-period", action="append", default=[], metavar="PERIOD=N",
                   help="number of candidates to list in a period instead of 2 x quota; repeatable, "
                        "e.g. --candidates-per-period 2009-2015=24")
    args = ap.parse_args()
    if args.cmd == "fetch":
        fetch(args.until or None, args.mailto, args.api_key, args.out)
    elif args.cmd == "affiliation":
        affiliation(universe(args.snapshot), args.out)
    else:
        sample(universe(args.snapshot), args.coded_sample, args.n, args.seed, args.out,
               parse_candidates(args.candidates_per_period))


if __name__ == "__main__":
    sys.exit(main())

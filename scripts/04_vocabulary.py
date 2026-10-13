"""Step 4. Vocabulary analysis of the universe (section 4.4, Appendix A.5).

Counts the terms with which abstracts explicitly characterize BRICS, among
works that have an abstract and are not flagged as statistical samples (E1).

Reads data/universe.csv and the raw snapshot (for the abstracts). Writes:
    outputs/tableA4_vocabulary.csv
    outputs/vocabulary_matches.csv   one row per work and term, for checking
    outputs/vocabulary_tests.txt
"""

import os
import sys

from common import (COUNTRY_SET_RE, DATA, OUT, PERIOD_LABELS, VOCABULARY,
                    characterizing_terms, chi_square_2x2, fisher_exact,
                    latest_raw, read_csv, read_jsonl, wilson, write_csv)

LABELS = {
    "group_or_grouping": "Group or grouping", "partnership": "Partnership",
    "bloc": "Bloc", "coalition_or_alliance": "Coalition or alliance",
    "platform": "Platform", "organization": "Organization", "forum": "Forum",
    "mechanism": "Mechanism", "club": "Club", "institution": "Institution",
}

# Sample figures used in the comparison (section 4.4): works coded as
# "institution" among those that treat BRICS as a collective actor.
SAMPLE_INSTITUTION, SAMPLE_COLLECTIVE_ACTOR = 5, 71


def share(k, n):
    return f"{100 * k / n:.1f}" if n else "n/a"


def analyse(universe, abstracts):
    base = [r for r in universe if abstracts.get(r["id"]) and not int(r["statistical_sample_e1"])]
    per = {p: {"base": 0, "characterize": 0, "set_of_countries": 0, **{k: 0 for k in VOCABULARY}}
           for p in PERIOD_LABELS}
    matches = []
    for r in base:
        p = r["period"]
        if p not in per:
            continue
        ab = abstracts[r["id"]]
        per[p]["base"] += 1
        terms = characterizing_terms(ab)
        if terms:
            per[p]["characterize"] += 1
        for t in terms:
            per[p][t] += 1
            matches.append({"id": r["id"], "year": r["year"], "term": t})
        if COUNTRY_SET_RE.search(ab):
            per[p]["set_of_countries"] += 1
    return per, matches


def main():
    raw = sys.argv[1] if len(sys.argv) > 1 else latest_raw()
    universe = read_csv(os.path.join(DATA, "universe.csv"))
    abstracts = {r["id"]: r.get("abstract") for r in read_jsonl(raw)}
    per, matches = analyse(universe, abstracts)

    def tot(k):
        return sum(per[p][k] for p in PERIOD_LABELS)

    char = tot("characterize")
    rows = [{"term": "Abstracts analyzed", **{p: per[p]["base"] for p in PERIOD_LABELS}, "total": tot("base"), "pct": ""},
            {"term": "Characterize BRICS", **{p: per[p]["characterize"] for p in PERIOD_LABELS}, "total": char, "pct": ""}]
    for k, label in LABELS.items():
        rows.append({"term": label, **{p: per[p][k] for p in PERIOD_LABELS}, "total": tot(k),
                     "pct": f"{100 * tot(k) / char:.1f}" if char else ""})
    rows.append({"term": "BRICS countries/nations/economies (share of abstracts analyzed)",
                 **{p: per[p]["set_of_countries"] for p in PERIOD_LABELS}, "total": tot("set_of_countries"),
                 "pct": share(tot("set_of_countries"), tot("base"))})
    write_csv(os.path.join(OUT, "tableA4_vocabulary.csv"), rows, ["term", *PERIOD_LABELS, "total", "pct"])
    write_csv(os.path.join(OUT, "vocabulary_matches.csv"), matches, ["id", "year", "term"])

    inst = tot("institution")
    lo, hi = wilson(inst, char)
    p_fisher = fisher_exact(SAMPLE_INSTITUTION, SAMPLE_COLLECTIVE_ACTOR - SAMPLE_INSTITUTION, inst, char - inst)
    recent = "2024-2026"
    bca_recent = sum(1 for m in {(x["id"], x["year"]) for x in matches
                                 if x["term"] in ("bloc", "coalition_or_alliance")}
                     if int(m[1]) >= 2024)
    bca_before = sum(1 for m in {(x["id"], x["year"]) for x in matches
                                 if x["term"] in ("bloc", "coalition_or_alliance")}
                     if 2009 <= int(m[1]) <= 2023)
    char_recent = per[recent]["characterize"]
    char_before = sum(per[p]["characterize"] for p in ("2009-2015", "2016-2020", "2021-2023"))
    chi2, p_chi = chi_square_2x2(bca_recent, char_recent - bca_recent, bca_before, char_before - bca_before)
    lines = [
        f"Institution in the universe: {inst} of {char} characterizing abstracts "
        f"({share(inst, char)}%; 95% Wilson CI {100 * lo:.1f}-{100 * hi:.1f}%)",
        f"Institution in the sample: {SAMPLE_INSTITUTION} of {SAMPLE_COLLECTIVE_ACTOR} "
        f"({100 * SAMPLE_INSTITUTION / SAMPLE_COLLECTIVE_ACTOR:.1f}%); Fisher exact p = {p_fisher:.3f}",
        f"Bloc, coalition or alliance: {bca_recent}/{char_recent} in 2024-2026 "
        f"({share(bca_recent, char_recent)}%) vs {bca_before}/{char_before} in 2009-2023 "
        f"({share(bca_before, char_before)}%); chi2 = {chi2:.1f}, p = {p_chi:.2g}",
    ]
    with open(os.path.join(OUT, "vocabulary_tests.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    for r in rows:
        print(r)
    print("\n".join(lines))


if __name__ == "__main__":
    main()

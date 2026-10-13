"""Step 5. Rebuild the sample selection and check it against the coded sample
(Appendix A.3).

Each stratum is filled with the most cited works of the universe, in citation
order. Works flagged as statistical samples by the keyword rule (E1) do not
enter the candidate pool; the remaining candidates were screened by reading,
and the works excluded at that stage (data/sample/excluded.csv) are skipped.
Strata: 10 works from 2006-2008; 20 from each of 2009-2015, 2016-2020,
2021-2023 and 2024-2026 (any language); 10 in Portuguese; 10 in Spanish.

Citation counts change with every OpenAlex update, so a later snapshot can
rank works differently from the one used in the article (October 7, 2026).
The script reports which coded works would still be selected.

Outputs:
    outputs/sample_candidates.csv   ranked candidates per stratum
    outputs/sample_check.csv        coded works and whether the rule selects them
"""

import os

from common import DATA, OUT, read_csv, write_csv

QUOTAS = [("2006-2008", 10), ("2009-2015", 20), ("2016-2020", 20), ("2021-2023", 20),
          ("2024-2026", 20), ("lang_pt", 10), ("lang_es", 10)]


def members(universe, stratum):
    universe = [r for r in universe if not int(r["statistical_sample_e1"])]
    if stratum == "lang_pt":
        return [r for r in universe if r["language"] == "pt"]
    if stratum == "lang_es":
        return [r for r in universe if r["language"] == "es"]
    return [r for r in universe if r["period"] == stratum]


def select(universe, excluded):
    chosen, candidates = {}, []
    for stratum, quota in QUOTAS:
        pool = sorted(members(universe, stratum), key=lambda r: (-int(r["cited_by_count"] or 0), r["id"]))
        picked = []
        for rank, r in enumerate(pool, 1):
            if len(picked) == quota:
                break
            status = "excluded" if r["id"] in excluded else "already_selected" if r["id"] in chosen else "selected"
            candidates.append({"stratum": stratum, "rank": rank, "id": r["id"], "year": r["year"],
                               "language": r["language"], "cited_by_count": r["cited_by_count"],
                               "status": status, "title": r["title"]})
            if status == "selected":
                picked.append(r["id"])
                chosen[r["id"]] = stratum
    return chosen, candidates


def main():
    universe = read_csv(os.path.join(DATA, "universe.csv"))
    excluded = {r["openalex_id"] for r in read_csv(os.path.join(DATA, "sample", "excluded.csv"))}
    coded = read_csv(os.path.join(DATA, "sample", "sample_coded.csv"))
    chosen, candidates = select(universe, excluded)
    write_csv(os.path.join(OUT, "sample_candidates.csv"), candidates)

    in_universe = {r["id"] for r in universe}
    check = []
    for r in coded:
        wid = r["openalex_id"]
        check.append({"openalex_id": wid, "stratum": r["stratum"], "in_universe": int(wid in in_universe),
                      "selected_by_rule": int(chosen.get(wid) == r["stratum"])})
    write_csv(os.path.join(OUT, "sample_check.csv"), check)
    hits = sum(c["selected_by_rule"] for c in check)
    print(f"Coded works selected again by the rule: {hits} of {len(coded)}")
    print(f"Coded works found in this universe: {sum(c['in_universe'] for c in check)} of {len(coded)}")


if __name__ == "__main__":
    main()

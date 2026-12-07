"""Step 7. Robustness check and mechanism tables (round 4 of review).

Compares the random sample of 40 works with the 90 most cited works of the
period strata (Appendix, Table A6) and tabulates definitions and institutional
mechanisms in the 71 works of the main sample that treat BRICS as a collective
actor (Table 4e). Also writes Table 1b from the affiliation snapshot.

Reads:
    data/sample/sample_coded.csv
    data/sample/definitions_mechanisms.csv
    data/random_sample/random_sample_coded.csv
    data/snapshot_2026-11-24/affiliation_by_period.csv
Writes:
    outputs/tableA6_random_sample_comparison.csv
    outputs/tableA6_by_period.csv
    outputs/table4e_definitions_mechanisms.csv
    outputs/table1b_latin_american_affiliation.csv

Rules (protocol in docs/round4/random_sample_protocol.md, section 7):
- Collective actor: every conceptualization except set_of_countries and acronym.
- `yes_stated` (a definition stated without development) counts as a
  definition; `partial` (a deliberative space named without an effect) counts as
  no mechanism. Both are reported separately.
- Reweighting: the proportion among the most cited works is the sum of the
  per-period proportions weighted by each period's share of the eligible
  universe of the random draw.
- Reading rule, set before the comparison: a result is consistent if the
  reweighted proportion falls within the 95% Wilson interval of the random sample.
"""

import math
import os

from common import DATA, OUT, read_csv, write_csv

PERIODS = ["2006-2008", "2009-2015", "2016-2020", "2021-2023", "2024-2026"]
ELIGIBLE = {"2006-2008": 3, "2009-2015": 364, "2016-2020": 584, "2021-2023": 327, "2024-2026": 1109}
WEIGHT = {p: n / sum(ELIGIBLE.values()) for p, n in ELIGIBLE.items()}
NOT_ACTOR = {"set_of_countries", "acronym"}


def wilson(k, n, z=1.959963984540054):
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return c - h, c + h


def fisher(a, b, c, d):
    r1, r2, c1, n = a + b, c + d, a + c, a + b + c + d

    def prob(x):
        return math.comb(r1, x) * math.comb(r2, c1 - x) / math.comb(n, c1)
    p0 = prob(a)
    return min(1.0, sum(prob(x) for x in range(max(0, c1 - r2), min(r1, c1) + 1) if prob(x) <= p0 * (1 + 1e-7)))


def load():
    mech = {r["openalex_id"]: r for r in read_csv(os.path.join(DATA, "sample", "definitions_mechanisms.csv"))}
    most = []
    for r in read_csv(os.path.join(DATA, "sample", "sample_coded.csv")):
        if r["stratum"] not in PERIODS:
            continue
        d = {"period": r["stratum"], "approach": r["approach"], "methodology": r["methodology_group"],
             "concept": r["conceptualization"]}
        d["actor"] = d["concept"] not in NOT_ACTOR
        if d["actor"]:
            m = mech[r["openalex_id"]]
            d.update(mechanisms=m["mechanisms"], scope=m["mechanism_scope"],
                     definition=m["defines_brics"], concept_def=m["defines_concept"])
        most.append(d)
    rand = []
    for r in read_csv(os.path.join(DATA, "random_sample", "random_sample_coded.csv")):
        if r["screening_result"] != "included":
            continue
        d = {"period": r["period"], "approach": r["approach"], "methodology": r["methodology_group"],
             "concept": r["conceptualization"], "mechanisms": r["mechanisms"],
             "scope": r["mechanism_scope"], "definition": r["defines_brics"],
             "concept_def": r["defines_concept"]}
        d["actor"] = d["concept"] not in NOT_ACTOR
        rand.append(d)
    assert len(most) == 90 and len(rand) == 40, (len(most), len(rand))
    return most, rand, list(mech.values())


INDICATORS = [
    ("Agenda-focused approach", "all", lambda d: d["approach"] == "agenda"),
    ("No explicit procedure", "all", lambda d: d["methodology"] == "qualitative_no_explicit_procedure"),
    ("Institution", "actor", lambda d: d["concept"] == "institution"),
    ("Group, coalition or bloc", "actor", lambda d: d["concept"] == "group"),
    ("Attributes effects to mechanisms", "actor", lambda d: d["mechanisms"] == "yes"),
    ("Analyzes mechanisms", "actor", lambda d: d["mechanisms"] == "yes" and d["scope"] == "analyzed"),
    ("Space named without effect", "actor", lambda d: d["mechanisms"] == "partial"),
    ("Defines BRICS", "actor", lambda d: d["definition"].startswith("yes")),
    ("Definition stated without development", "actor", lambda d: d["definition"] == "yes_stated"),
    ("Defines the concept it applies", "actor", lambda d: d["concept_def"] == "yes"),
]


def reweighted(rows, f):
    num = den = 0.0
    for p in PERIODS:
        g = [d for d in rows if d["period"] == p]
        if g:
            num += WEIGHT[p] * sum(map(f, g)) / len(g)
            den += WEIGHT[p]
    return num / den


def table_a6(most, rand):
    rows, by_period = [], []
    for name, base, f in INDICATORS:
        A = [d for d in rand if base == "all" or d["actor"]]
        M = [d for d in most if base == "all" or d["actor"]]
        ka, km = sum(map(f, A)), sum(map(f, M))
        lo, hi = wilson(ka, len(A))
        rw = reweighted(M, f)
        rows.append({
            "indicator": name, "base": "all included" if base == "all" else "collective actor",
            "random_k": ka, "random_n": len(A), "random_pct": round(100 * ka / len(A), 1),
            "random_ci95_low": round(100 * lo, 1), "random_ci95_high": round(100 * hi, 1),
            "most_cited_k": km, "most_cited_n": len(M), "most_cited_pct": round(100 * km / len(M), 1),
            "most_cited_reweighted_pct": round(100 * rw, 1),
            "fisher_p": round(fisher(ka, len(A) - ka, km, len(M) - km), 3),
            "consistent": "yes" if lo <= rw <= hi else "no",
        })
        for p in PERIODS[1:]:
            a = [d for d in A if d["period"] == p]
            m = [d for d in M if d["period"] == p]
            by_period.append({"indicator": name, "period": p,
                              "random": f"{sum(map(f, a))}/{len(a)}", "most_cited": f"{sum(map(f, m))}/{len(m)}"})
    return rows, by_period


def table_4e(mech):
    order = ["group", "club", "institution", "several", "mechanism", "organization", "forum"]
    out = []
    for c in order + ["total"]:
        g = mech if c == "total" else [r for r in mech if r["conceptualization"] == c]
        out.append({
            "conceptualization": c, "works": len(g),
            "defines_brics": sum(r["defines_brics"].startswith("yes") for r in g),
            "defines_concept": sum(r["defines_concept"] == "yes" for r in g),
            "mechanisms_analyzed": sum(r["mechanisms"] == "yes" and r["mechanism_scope"] == "analyzed" for r in g),
            "mechanisms_asserted": sum(r["mechanisms"] == "yes" and r["mechanism_scope"] == "asserted" for r in g),
            "space_named_only": sum(r["mechanisms"] == "partial" for r in g),
            "no_mechanism": sum(r["mechanisms"] == "no" for r in g),
            "type_spaces": sum(r["mechanisms"] == "yes" and "deliberative_spaces" in r["mechanism_type"] for r in g),
            "type_incentives": sum(r["mechanisms"] == "yes" and "incentives" in r["mechanism_type"] for r in g),
            "type_information": sum(r["mechanisms"] == "yes" and "information" in r["mechanism_type"] for r in g),
        })
    return out


def table_1b():
    out = []
    aff = read_csv(os.path.join(DATA, "snapshot_2026-11-24", "affiliation_by_period.csv"))
    for r in aff:
        if r["subset"] != "universe":
            continue
        no_e1 = [x for x in aff if x["subset"] == "universe_excluding_E1" and x["period"] == r["period"]][0]
        out.append({
            "period": r["period"], "works": r["works"],
            "with_country_data_pct": round(100 - float(r["pct_without_country_data"]), 1),
            "with_latin_american_author": r["with_latin_american_author"],
            "pct_of_works_with_data": r["pct_la_of_works_with_data"],
            "pct_of_works_with_data_excluding_e1": no_e1["pct_la_of_works_with_data"],
            "latin_american_author_published_in_english": r["la_published_in_english"],
        })
    return out


def main():
    most, rand, mech = load()
    assert len(mech) == 71
    a6, a6p = table_a6(most, rand)
    write_csv(os.path.join(OUT, "tableA6_random_sample_comparison.csv"), a6)
    write_csv(os.path.join(OUT, "tableA6_by_period.csv"), a6p)
    write_csv(os.path.join(OUT, "table4e_definitions_mechanisms.csv"), table_4e(mech))
    write_csv(os.path.join(OUT, "table1b_latin_american_affiliation.csv"), table_1b())
    for r in a6:
        print(f"{r['indicator']:40s} {r['random_k']}/{r['random_n']} [{r['random_ci95_low']}-{r['random_ci95_high']}] "
              f"reweighted {r['most_cited_reweighted_pct']} p={r['fisher_p']} consistent={r['consistent']}")


if __name__ == "__main__":
    main()

"""Step 3. Bibliometric description of the universe (section 4.1, Table 1).

Reads data/universe.csv and writes:
    outputs/table1_universe_by_period.csv
    outputs/universe_language.csv, universe_type.csv, universe_subfield.csv,
    outputs/universe_countries.csv
"""

import collections
import os

from common import DATA, OUT, PERIOD_LABELS, read_csv, write_csv

LATAM_EXCL_BRAZIL = {"AR", "BO", "CL", "CO", "CR", "CU", "DO", "EC", "GT", "HN", "MX",
                     "NI", "PA", "PE", "PY", "SV", "UY", "VE"}


def pct(a, b):
    return f"{100 * a / b:.1f}" if b else ""


def main():
    u = read_csv(os.path.join(DATA, "universe.csv"))
    n = len(u)

    rows = []
    for p in PERIOD_LABELS:
        sub = [r for r in u if r["period"] == p]
        es_pt = sum(r["language"] in ("es", "pt") for r in sub)
        e1 = sum(int(r["statistical_sample_e1"]) for r in sub)
        rows.append({"period": p, "works": len(sub), "es_pt": es_pt, "es_pt_pct": pct(es_pt, len(sub)),
                     "statistical_sample_e1": e1, "e1_pct": pct(e1, len(sub))})
    es_pt = sum(r["language"] in ("es", "pt") for r in u)
    e1 = sum(int(r["statistical_sample_e1"]) for r in u)
    rows.append({"period": "Total", "works": n, "es_pt": es_pt, "es_pt_pct": pct(es_pt, n),
                 "statistical_sample_e1": e1, "e1_pct": pct(e1, n)})
    write_csv(os.path.join(OUT, "table1_universe_by_period.csv"), rows)

    for col, name in (("language", "universe_language.csv"), ("type", "universe_type.csv"),
                      ("subfield", "universe_subfield.csv")):
        c = collections.Counter(r[col] or "(missing)" for r in u)
        write_csv(os.path.join(OUT, name),
                  [{col: k, "works": v, "pct": pct(v, n)} for k, v in c.most_common()])

    c = collections.Counter()
    missing = latam = 0
    for r in u:
        cs = [x for x in r["countries"].split(";") if x]
        if not cs:
            missing += 1
        if LATAM_EXCL_BRAZIL & set(cs):
            latam += 1
        c.update(set(cs))
    rows = [{"country": k, "works": v} for k, v in c.most_common()]
    rows.append({"country": "(missing)", "works": missing})
    rows.append({"country": "(Latin America excluding Brazil)", "works": latam})
    write_csv(os.path.join(OUT, "universe_countries.csv"), rows)

    print(f"Universe: {n} works")
    for r in read_csv(os.path.join(OUT, "table1_universe_by_period.csv")):
        print("  ", r)
    print("  Languages:", dict(collections.Counter(r["language"] for r in u)))
    print("  Types:", dict(collections.Counter(r["type"] for r in u)))
    print("  Top countries:", c.most_common(6), "missing:", missing, "LatAm excl. Brazil:", latam)


if __name__ == "__main__":
    main()

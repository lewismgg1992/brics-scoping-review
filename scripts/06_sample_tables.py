"""Step 6. Tables from the coded sample (sections 4.2-4.4, Tables 2a-4b).

Reads data/sample/sample_coded.csv, which holds the verified coding of the
110 works, and writes:
    outputs/table2a_approach_by_period.csv
    outputs/table2b_approach_by_language.csv
    outputs/table3_methodology_by_approach.csv
    outputs/table4a_conceptualization_by_period.csv
    outputs/table4b_conceptualization_by_language.csv
    outputs/sample_themes.csv
These files do not depend on OpenAlex and reproduce the article exactly.
"""

import collections
import os

from common import DATA, OUT, PERIOD_LABELS, period_of, read_csv, write_csv

APPROACHES = ["agenda", "diplomatic", "economic", "theoretical"]
LANGS = ["en", "pt", "es"]
CONCEPTS = ["acronym", "set_of_countries", "group", "club", "forum", "mechanism",
            "organization", "several", "institution"]
METHODS = ["qualitative_no_explicit_procedure", "quantitative_descriptive_data", "comparative",
           "case_study", "document_analysis", "essay", "theoretical_conceptual",
           "historical_descriptive", "other"]


def crosstab(rows, row_key, row_values, col_key, col_values, name):
    c = collections.Counter((r[row_key], r[col_key]) for r in rows)
    out = []
    for rv in row_values:
        line = {name: rv, **{cv: c[(rv, cv)] for cv in col_values}}
        line["total"] = sum(line[cv] for cv in col_values)
        out.append(line)
    total = {name: "total", **{cv: sum(c[(rv, cv)] for rv in row_values) for cv in col_values}}
    total["total"] = sum(total[cv] for cv in col_values)
    out.append(total)
    return out


def main():
    s = read_csv(os.path.join(DATA, "sample", "sample_coded.csv"))
    for r in s:
        r["period"] = period_of(r["year"])
    tables = {
        "table2a_approach_by_period.csv": crosstab(s, "approach", APPROACHES, "period", PERIOD_LABELS, "approach"),
        "table2b_approach_by_language.csv": crosstab(s, "approach", APPROACHES, "language", LANGS, "approach"),
        "table3_methodology_by_approach.csv": crosstab(s, "methodology_group", METHODS, "approach",
                                                       ["economic", "diplomatic", "agenda", "theoretical"], "methodology"),
        "table4a_conceptualization_by_period.csv": crosstab(s, "conceptualization", CONCEPTS, "period", PERIOD_LABELS, "conceptualization"),
        "table4b_conceptualization_by_language.csv": crosstab(s, "conceptualization", CONCEPTS, "language", LANGS, "conceptualization"),
    }
    for name, rows in tables.items():
        write_csv(os.path.join(OUT, name), rows)
        print(name)
        for r in rows:
            print("  ", r)
    themes = collections.Counter(r["theme_area"] for r in s)
    write_csv(os.path.join(OUT, "sample_themes.csv"),
              [{"theme_area": k, "works": v} for k, v in themes.most_common()])
    print("Themes:", themes.most_common())
    actors = [r for r in s if r["conceptualization"] not in ("acronym", "set_of_countries")]
    print(f"Collective actor: {len(actors)} of {len(s)}; institution: "
          f"{sum(r['conceptualization'] == 'institution' for r in s)}")


if __name__ == "__main__":
    main()

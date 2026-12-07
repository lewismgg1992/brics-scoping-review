"""Step 6. Tables from the coded sample (sections 4.2-4.4, Tables 2a-4b).

Reads data/sample/sample_coded.csv, which holds the verified coding of the
110 works, and writes:
    outputs/table2a_approach_by_period.csv
    outputs/table2b_approach_by_language.csv
    outputs/table2c_theme_by_period.csv
    outputs/table3a_methodology_by_period.csv
    outputs/table3_methodology_by_approach.csv
    outputs/table4a_conceptualization_by_period.csv
    outputs/table4b_conceptualization_by_language.csv
    outputs/sample_themes.csv
These files do not depend on OpenAlex and reproduce the article exactly.

Tables by period (2a, 2c, 3a, 4a) follow the revised article (round 4): the
columns are the five period strata (90 works), their subtotal, and the 20 works
of the language strata in a separate column, which are not placed by year of
publication.
"""

import collections
import os

from common import DATA, OUT, PERIOD_LABELS, period_of, read_csv, write_csv

APPROACHES = ["agenda", "diplomatic", "economic", "theoretical"]
LANGS = ["en", "pt", "es"]
CONCEPTS = ["acronym", "set_of_countries", "group", "club", "forum", "mechanism",
            "organization", "several", "institution"]
THEMES = ["global_governance_order", "foreign_policy", "finance_ndb", "trade_economy",
          "education_science_technology", "enlargement", "health", "climate_energy_resources",
          "digital_data", "development_south_south"]
STRATA_COLS = PERIOD_LABELS + ["period_strata", "language_strata"]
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


def by_stratum(rows, row_key, row_values, name):
    """Crosstab by period stratum, with the language strata in a separate column."""
    out = []
    keys = list(row_values) + ["total"]
    for rv in keys:
        sel = rows if rv == "total" else [r for r in rows if r[row_key] == rv]
        line = {name: rv}
        for p in PERIOD_LABELS:
            line[p] = sum(r["stratum"] == p for r in sel)
        line["period_strata"] = sum(line[p] for p in PERIOD_LABELS)
        line["language_strata"] = sum(r["stratum"].startswith("lang_") for r in sel)
        line["total"] = line["period_strata"] + line["language_strata"]
        out.append(line)
    return out


def main():
    s = read_csv(os.path.join(DATA, "sample", "sample_coded.csv"))
    for r in s:
        r["period"] = period_of(r["year"])
    tables = {
        "table2a_approach_by_period.csv": by_stratum(s, "approach", APPROACHES, "approach"),
        "table2b_approach_by_language.csv": crosstab(s, "approach", APPROACHES, "language", LANGS, "approach"),
        "table3_methodology_by_approach.csv": crosstab(s, "methodology_group", METHODS, "approach",
                                                       ["economic", "diplomatic", "agenda", "theoretical"], "methodology"),
        "table2c_theme_by_period.csv": by_stratum(s, "theme_area", THEMES, "theme_area"),
        "table3a_methodology_by_period.csv": by_stratum(s, "methodology_group", METHODS, "methodology"),
        "table4a_conceptualization_by_period.csv": by_stratum(s, "conceptualization", CONCEPTS, "conceptualization"),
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

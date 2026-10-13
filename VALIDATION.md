# Validation run (October 13, 2026)

The article's figures come from a query run on October 7, 2026 (vocabulary analysis:
October 8). The scripts in this repository were run end to end on a new snapshot
taken on October 13, 2026, with the same query. OpenAlex adds and merges records
continuously, so some differences are expected. This file compares both runs.

`06_sample_tables.py` does not depend on OpenAlex: Tables 2a, 2b, 3, 4a and 4b are
reproduced exactly from `data/sample/sample_coded.csv`.

## Universe

| Figure | Article (Oct 7) | Re-run (Oct 13) |
| --- | --- | --- |
| Records returned by the query | 2,983 | 2,982 |
| Removed, acronym not in title | 19 | 19 |
| Removed, duplicate titles | 84 | 70 |
| Universe | 2,880 | 2,893 |
| 2006-2008 / 2009-2015 / 2016-2020 / 2021-2023 / 2024-2026 | 15 / 488 / 751 / 492 / 1,134 | 15 / 487 / 751 / 490 / 1,150 |
| English / Portuguese / Spanish | 2,605 / 184 / 91 | 2,617 / 185 / 91 |
| Spanish or Portuguese, 2009-2015 and 2024-2026 | 16.8% and 5.8% | 16.6% and 5.9% |
| Articles / chapters / books / reviews | 2,384 / 433 / 58 / 5 | 2,389 / 440 / 59 / 5 |
| Political science and IR / Economics and econometrics | 1,130 / 796 | 1,135 / 803 |
| Russia / China / Brazil / India / South Africa / United States | 411 / 249 / 222 / 192 / 179 / 94 | 413 / 249 / 222 / 194 / 182 / 94 |
| Latin America excluding Brazil (Argentina / Chile / Mexico) | 59 (29 / 13 / 10) | 59 (29 / 13 / 10) |
| No country data | 983 | 986 |
| Flagged as statistical sample (E1) | 442 | 449 |
| E1 by period, 2009-2015 to 2024-2026 | 21 / 52 / 100 / 268 | 19 / 52 / 107 / 271 |

Most of the new records belong to 2024-2026. The re-run finds fewer duplicate
titles, probably because OpenAlex merged some duplicate records between the two
dates.

## Vocabulary analysis

| Figure | Article (Oct 8) | Re-run (Oct 13) |
| --- | --- | --- |
| Abstracts analyzed | 2,005 | 2,026 |
| Abstracts that characterize BRICS | 380 | 379 |
| Group or grouping | 187 | 184 |
| Partnership | 43 | 46 |
| Bloc | 42 | 45 |
| Coalition or alliance | 31 | 29 |
| Platform | 30 | 27 |
| Organization | 27 | 27 |
| Forum | 19 | 20 |
| Mechanism | 10 | 10 |
| Club | 8 | 7 |
| Institution | 6 (1.6%; 95% CI 0.7-3.4%) | 8 (2.1%; 95% CI 1.1-4.1%) |
| BRICS countries/nations/economies | 1,018 | 1,016 |
| Institution, sample (5 of 71) vs universe: Fisher's exact test | p = 0.02 | p = 0.04 |
| Bloc, coalition or alliance, 2024-2026 vs 2009-2023 | 34.0% vs 10.5%; χ² = 30.3 | 36.4% vs 9.3%; χ² = 39.7 |

The re-run counts "bloc, coalition or alliance" once per abstract; an abstract that
uses both terms is counted once. The eight abstracts that the re-run codes as
"institution" are listed in `outputs/vocabulary_matches.csv` when the pipeline is
run. The conclusions of section 4.4 hold in both runs: the institutional category is
rare in the universe, the sample does not underestimate it, and the
bloc-coalition-alliance vocabulary grew after the enlargement.

## Sample selection

Applied to the October 13 snapshot, the selection rule of `05_sample.py` selects
again 100 of the 110 coded works. Nine of the other ten fall below the cut-off of
their stratum after six days of citation changes; the tenth is now flagged by the
E1 keyword rule. All 110 coded works are present in the re-run universe.

In both runs, works flagged by the E1 keyword rule do not enter the candidate pool;
the remaining candidates are screened by reading (`data/sample/excluded.csv`).

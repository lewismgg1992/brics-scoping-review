# Random sample of n = 40 for the robustness check (second round of review)

This record was written in Spanish while the work was under way and translated for
the repository. During the work, the candidates were kept in two files,
`muestra_aleatoria_n40_2026-11-24.csv` (80 candidates; SHA-256 d58e060d dfbe6ea5
861b6a9e 3b4b7ad9 ac84ddfa ebe87397 f352eda6 61679034) and
`muestra_aleatoria_n40_extension_2009-2015.csv` (12 candidates; SHA-256 3b24ac3f
81613ffe 14255e81 b16138b4 bab1e4a4 a6fd1c1c d4a64e8e c47ab871). Both hashes refer to
those original candidate files, before screening. In the repository the 92
candidates, with screening and coding, are in
`data/random_sample/random_sample_coded.csv`, without the abstracts. The script used
for the draw was the Spanish working version, `robustez_afiliacion.py` (SHA-256
5abd665f...); `scripts/robustness_affiliation.py` is its English translation and
produces the same candidates in the same order.

## Download and universe

- The download of the morning of November 24, 2026, used to compute affiliation by
  period, was not kept: it was held in the memory of a Chrome tab that was closed.
  The same query was repeated on November 24, 2026 at 12:38 UTC (09:38 in Mendoza),
  with `to_publication_date:2026-10-07` and the same pagination by page number.
- The result was identical to that of the morning: 3,526 records, 26 without the
  acronym in the title, 42 duplicates and 3,458 cleaned works. The affiliation step
  run on the new download reproduced, row by row,
  `data/snapshot_2026-11-24/affiliation_by_period.csv`. Both analyses start from the
  same universe.
- Universe by period: 14 (2006-2008), 483 (2009-2015), 782 (2016-2020), 530
  (2021-2023) and 1,649 (2024-2026). 2,960 works have an abstract; rule E1 flags 530.

## Eligible universe

With an abstract, not flagged by E1 and outside the 110 coded works: 2,387 works.

| Period | Eligible | Quota | Candidates |
|---|---|---|---|
| 2006-2008 | 3 | 0 | 0 |
| 2009-2015 | 364 | 6 | 12 |
| 2016-2020 | 584 | 10 | 20 |
| 2021-2023 | 327 | 5 | 10 |
| 2024-2026 | 1,109 | 19 | 38 |
| Total | 2,387 | 40 | 80 |

Quotas are proportional to the eligible universe (largest remainder method, as
defined in the script). 2006-2008 receives a quota of 0 because its 3 eligible works
amount to 0.05 of the quota.

## The 110 coded works

- The script found 104 of the 110 in the universe and excluded them. None of the 104
  is flagged by E1; 10 have no abstract.
- Six identifiers do not appear in the download of November 24, 2026:
  - W99317892. OpenAlex now redirects it to W4239526852 ("University Expansion in a
    Changing Global Economy: Triumph of the BRICs?"), which is in the universe under
    that other identifier.
  - W4402939462. OpenAlex now redirects it to W4401062493 ("Enhancing BRICS
    Scientific and Educational Potential as a Prerequisite for Knowledge-Based
    Development and Digital Leadership"), which is in the universe under that other
    identifier.
  - W2037893864 ("The BRICS Fallacy"), W2110104098, W2950387673 and W4391723418. They
    exist in OpenAlex, but the query no longer returns them: OpenAlex has changed
    their classification or metadata since October. Two of them (W2110104098 and
    W2950387673) now have Medicine (27) as their main field, which the query's filter
    excludes.
- Because the script excludes by identifier, W4239526852 and W4401062493 remained in
  the eligible universe although they are works already coded. Neither is among the
  candidates actually reviewed. Had they appeared, they would have been treated as
  duplicates.
- No title among the 80 candidates matches that of a coded work.

## Command and seed

Seed: 20261124. Equivalent command, with the English script:

```
python scripts/robustness_affiliation.py sample --snapshot data/raw/openalex_2026-11-24.jsonl \
    --coded-sample data/sample/sample_coded.csv --n 40 --seed 20261124
```

It was run in Chrome (driven by Claude in Chrome), with Pyodide 0.26.4 in a tab on
api.openalex.org: the download was written as JSONL to Pyodide's file system, and the
script's universe and sample functions were then called on it. The script was the
working version, unchanged.

## Added columns

`doi`, `source`, `oa_is_oa`, `oa_url` and `author_countries` were obtained the same
day with an OpenAlex query by identifier (`filter=openalex:...`,
`select=id,doi,primary_location,open_access,authorships`). They do not change the
order of the rows or the quotas.

- `source`: `primary_location.source.display_name`, with `host_organization_name`
  (publisher) in brackets when it is not part of the name.
- `author_countries`: ISO codes separated by semicolons, with the same `countries()`
  function as the script.
- Coverage among the first 80 candidates: 69 have a DOI; 53 are open access and have
  an `oa_url`. Four lack a source (W2522579885, W2268386085, W4404415724,
  W7169003368) and 29 lack countries.
- Within the quotas (the first candidates of each period), open access reaches 0 of 6
  in 2009-2015, 7 of 10 in 2016-2020, 3 of 5 in 2021-2023 and 17 of 19 in 2024-2026.

## Differences from the procedure described in the script

1. The download was repeated instead of reusing the morning's (see above). The totals
   and the affiliation table match exactly.
2. For the sampling step, a `sample_coded.csv` reduced to the `openalex_id` column,
   with the same 110 identifiers, was passed, because it is the only column that
   function reads. The result is the same.
3. The added columns were obtained with separate code, outside the script.
4. The eligible universe was not changed.

## Composition of the candidates

- Language (OpenAlex metadata): 75 in English, 3 in Portuguese, 2 in Spanish.
- Type: 72 articles, 6 chapters, 2 books.
- Years: 2012 to 2026; 38 of the 80 are from 2024-2026.
- Warning for screening: several candidates looked like economic or econometric
  studies that rule E1 did not flag because their title contains a political term
  (for example, W7211904473, with "Geopolitical" in the title). E1 had to be applied
  by reading, as in the article.

## Extension of 2009-2015 (November 24, 2026)

Reason: the 12 candidates of 2009-2015 ran out with 5 works included, and the
period's quota is 6.

**Change in the script.** The sampling function accepts an optional parameter,
`--candidates-per-period PERIOD=N`, which can be repeated. The eligible universe, the
seed and the shuffle do not change. Each period's pool is sorted by identifier and
shuffled in full with `random.Random(20261124).shuffle`, in the order of `PERIODS`.
The parameter only decides how many candidates are taken from that shuffled list, so
the state of the generator when moving from one period to the next does not depend on
it.

**Prior check on synthetic data.** The previous and the new version of the script,
without the parameter, produce identical files. With the parameter, every row of the
previous version is kept with the same period, order and identifier.

**Download.** Repeated on November 24, 2026 at 14:09 UTC (11:09 in Mendoza), with the
same query and pagination. Result: 3,526 records, 26 without the acronym in the
title, 42 duplicates and 3,458 cleaned works. Eligible universe: 2,387. Quotas: 0, 6,
10, 5 and 19. Everything matches the previous run.

**Equivalent command.**

```
python scripts/robustness_affiliation.py sample --snapshot data/raw/openalex_2026-11-24.jsonl \
    --coded-sample data/sample/sample_coded.csv --n 40 --seed 20261124 \
    --candidates-per-period 2009-2015=24
```

**Check on the real data.**

- Orders 1 to 12 of 2009-2015 match exactly, in order, the first candidate file
  (W2522579885 ... W2510018941).
- The candidates of the other periods also match one by one, with period, order and
  identifier (SHA-256 of the list: f8165e6f374e91fb..., identical in both runs).
- The new candidates of 2009-2015 are, in order, from 13 to 24: W161415973,
  W3139918650, W4396604311, W2239587352, W1594797468, W1510095805, W4414118842,
  W2484862985, W2006583115, W1548040046, W2179090676 and W2100931411.

**Works already coded under another identifier.** W4239526852 and W4401062493 do not
appear among candidates 1 to 24 of 2009-2015.

**Composition of the extension.**

- All 12 have a DOI. Orders 14, 16, 19, 21, 22, 23 and 24 are open access.
- Language: 9 in English and 3 in Portuguese.
- Type: 8 articles, 3 chapters and 1 book.

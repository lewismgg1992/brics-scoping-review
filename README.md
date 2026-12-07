# How BRICS Has Been Studied (2006-2026): Approaches, Methodologies, Conceptualizations and Gaps

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24955904.svg)](https://doi.org/10.5281/zenodo.24955904)

Data and code for a scoping review of the academic literature on BRICS indexed in
[OpenAlex](https://openalex.org). The review describes a universe of 2,880 works
(query of October 7, 2026), codes a stratified sample of 110 works verified against
the full text, and analyzes the vocabulary of 2,005 abstracts to see how the
literature names BRICS. The revised version (second round of review) adds the coding
of definitions and institutional mechanisms in the 71 works that treat BRICS as a
collective actor, a random sample of 40 works coded with the same rules to check
the results obtained from the most cited works, and the share of works with
Latin American authors by period (query of November 24, 2026).

> **Status.** The article has been accepted for publication in the *Revista Andina de
> Estudios Políticos*. Each release of this repository is archived in Zenodo. The DOI
> https://doi.org/10.5281/zenodo.24955904 cites all versions and always resolves to
> the latest one; version 1.0.0 is https://doi.org/10.5281/zenodo.24955905.

## Contents

| Path | What it holds |
| --- | --- |
| `data/sample/sample_coded.csv` | The 110 coded works: approach, theme, conceptualization of BRICS (with the textual term), methodology, OpenAlex ID |
| `data/sample/definitions_mechanisms.csv` | Definitions and institutional mechanisms in the 71 works that treat BRICS as a collective actor, with supporting passages (codebook, section 6) |
| `data/random_sample/random_sample_coded.csv` | The 92 candidates of the random draw, in the order fixed by the seed, with screening and coding of the 40 included works (codebook, section 7) |
| `data/snapshot_2026-11-24/affiliation_by_period.csv` | Works with at least one author with a Latin American affiliation, by period and language, on the November 2026 download |
| `docs/round4/` | Protocol of the robustness check and notes on how the random sample was drawn |
| `data/sample/excluded.csv` | The 31 candidates excluded during screening, with the reason |
| `data/sample/corpus_BRICS_OpenAlex_verificado.xlsx` | The author's working spreadsheet (in Spanish), with the coding verified against the full texts on which the article's sample results are based; the CSV files above are exported from it |
| `data/snapshot_2026-10-07/` | Aggregate figures of the universe and of the vocabulary analysis as reported in the article |
| `codebook/codebook.md` | Categories and rules used to code the sample |
| `scripts/` | The pipeline, from the OpenAlex query to every table in the article |
| `outputs/` | Tables produced by the scripts |
| `VALIDATION.md` | A re-run of the full pipeline on a later snapshot, compared with the article |

## Reproducing the review

The scripts use only the Python standard library (Python 3.8 or later).

```bash
python scripts/01_fetch_openalex.py      # query OpenAlex, save data/raw/openalex_<date>.jsonl
python scripts/02_build_universe.py      # cleaning and E1 flag -> data/universe.csv
python scripts/03_describe_universe.py   # Table 1 and bibliometric description
python scripts/04_vocabulary.py          # Table A4 and statistical tests
python scripts/05_sample.py              # rebuilds the sample selection and checks it
python scripts/06_sample_tables.py       # Tables 2a, 2b, 2c, 3a, 3b, 4a and 4b
python scripts/07_random_sample_comparison.py  # Tables 1b, 4e and A6
```

The affiliation analysis and the random draw use `scripts/robustness_affiliation.py`:

```bash
python scripts/robustness_affiliation.py fetch                       # November download
python scripts/robustness_affiliation.py affiliation --snapshot data/raw/openalex_2026-11-24.jsonl
python scripts/robustness_affiliation.py sample --snapshot data/raw/openalex_2026-11-24.jsonl \
    --coded-sample data/sample/sample_coded.csv --n 40 --seed 20261124 \
    --candidates-per-period 2009-2015=24
```

`06_sample_tables.py` and `07_random_sample_comparison.py` work from the coded files
alone and reproduce the article's tables exactly. Tables by period follow the
revised article: they show the 90 works of the period strata and the 20 works of the
language strata in a separate column. Steps 1 to 5 query OpenAlex, which is updated
continuously, so a new run yields figures close to, but not identical with, those of
October 7, 2026. `VALIDATION.md` reports such a run.

The raw snapshot (`data/raw/`) is not versioned because it contains abstracts, which
belong to their publishers. Any user can rebuild it with step 1.

## Method in brief

- **Search.** OpenAlex, works with BRICS in the title and at least one
  political-institutional term in the title or abstract, in English, Spanish or
  Portuguese, 2001-2026, in the social sciences, economics or business
  (`scripts/common.py`, `OPENALEX_FILTER`).
- **Cleaning.** Records without the acronym in the title and duplicate titles are
  removed. A keyword rule flags works that use the BRICS countries only as a
  statistical sample (criterion E1).
- **Sample.** The most cited works of each period (10 from 2006-2008, 20 from each
  of 2009-2015, 2016-2020, 2021-2023 and 2024-2026) plus the 10 most cited in
  Portuguese and in Spanish, after screening.
- **Coding.** Four dimensions; approach categories defined ex ante with room for
  new ones, themes and methodologies coded inductively, conceptualization recorded
  from the author's explicit term. All codes were verified against the full text.
  In the 71 works that treat BRICS as a collective actor, three further variables
  record whether the work defines BRICS, whether it defines the concept it applies,
  and whether it attributes effects to deliberative spaces, the information system
  or incentives, distinguishing analyzed from asserted effects.
- **Random sample.** 40 works drawn from the 2,387 eligible works of the November
  2026 download (with abstract, not flagged by E1, outside the 110), with quotas
  proportional to each period and a fixed seed. Proportions are compared with the
  90 works of the period strata, reweighted by period, with Wilson intervals and
  Fisher's exact test. All ten indicators meet the reading rule set in advance.
- **Affiliation.** Share of works with at least one author affiliated in Latin
  America, Brazil included, among works with country data, regardless of language.
- **Vocabulary.** Terms counted only when an abstract attributes them to BRICS by
  predication, apposition or use as a modifier.

## Licenses

- Code (`scripts/`): MIT, see `LICENSE`.
- Coding, codebook and derived tables (`data/sample/`, `data/snapshot_*`,
  `codebook/`, `outputs/`): CC BY 4.0, see `LICENSE-DATA.md`.
- Bibliographic metadata come from OpenAlex and are released by OpenAlex under CC0.

## Citation

Guerrero, M. G. (2026). *How BRICS Has Been Studied (2006-2026): Approaches,
Methodologies, Conceptualizations and Gaps. Data and code* [Data set].
Zenodo. https://doi.org/10.5281/zenodo.24955904

See also `CITATION.cff`. Please also cite OpenAlex:
Priem, J., Piwowar, H., & Orr, R. (2022). OpenAlex: A fully-open index of scholarly
works, authors, venues, institutions, and concepts. arXiv:2205.01833.

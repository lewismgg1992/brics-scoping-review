# How BRICS Has Been Studied (2006-2026): Approaches, Methodologies, Conceptualizations and Gaps

Data and code for a scoping review of the academic literature on BRICS indexed in
[OpenAlex](https://openalex.org). The review describes a universe of 2,880 works
(query of October 7, 2026), codes a stratified sample of 110 works verified against
the full text, and analyzes the vocabulary of 2,005 abstracts to see how the
literature names BRICS.

> **Status.** The article is under review. This repository stays private until
> publication; the citation below will then be completed with the DOI.

## Contents

| Path | What it holds |
| --- | --- |
| `data/sample/sample_coded.csv` | The 110 coded works: approach, theme, conceptualization of BRICS (with the textual term), methodology, OpenAlex ID |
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
python scripts/06_sample_tables.py       # Tables 2a, 2b, 3, 4a and 4b
```

`06_sample_tables.py` works from the coded sample alone and reproduces the
article's tables exactly. Steps 1 to 5 query OpenAlex, which is updated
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
- **Coding.** Five dimensions; approach categories defined ex ante with room for
  new ones, themes and methodologies coded inductively, conceptualization recorded
  from the author's explicit term. All codes were verified against the full text.
- **Vocabulary.** Terms counted only when an abstract attributes them to BRICS by
  predication, apposition or use as a modifier.

## Licenses

- Code (`scripts/`): MIT, see `LICENSE`.
- Coding, codebook and derived tables (`data/sample/`, `data/snapshot_*`,
  `codebook/`, `outputs/`): CC BY 4.0, see `LICENSE-DATA.md`.
- Bibliographic metadata come from OpenAlex and are released by OpenAlex under CC0.

## Citation

See `CITATION.cff`. Please also cite OpenAlex:
Priem, J., Piwowar, H., & Orr, R. (2022). OpenAlex: A fully-open index of scholarly
works, authors, venues, institutions, and concepts. arXiv:2205.01833.

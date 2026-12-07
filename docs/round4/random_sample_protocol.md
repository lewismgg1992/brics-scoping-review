# Protocol of the robustness check with a random sample (second round of review)

Version 5, November 24, 2026, with additions of November 25, 2026. Decisions taken by
the author: no independent double coding; a variable on institutional mechanisms is
added; the reading rule for E1 is confirmed (section 5.1); each work records whether
it defines BRICS and, where relevant, how it defines the concept it applies to it
(section 5.2). Changes in version 5: the mechanism criterion was specified and the
`mechanism_scope` column added (section 5.2); I4 excludes hijacked journals (section
5.1); labels aligned with `data/sample/sample_coded.csv`.

This document was written in Spanish during the review and translated for the
repository. Column names and values follow the English version of the files
(`data/random_sample/random_sample_coded.csv` and
`data/sample/definitions_mechanisms.csv`).

## 1. Purpose

The external reviewer asked whether the features of the most cited works also appear
among less cited works. The comparison covers three results:

- the predominance of the agenda-focused approach;
- the share of works without an explicit methodological procedure;
- the scarce conceptualization of BRICS as an institution.

To this end, 40 works from a random sample of the eligible universe are screened and
coded with the same categories and rules as the article's 110 works. They are then
compared with the 90 works of the period strata.

Materials (final location in the repository):

- `data/random_sample/random_sample_coded.csv`: the 92 candidates in the order fixed
  by the draw (80 from the first draw and 12 from the 2009-2015 extension), with
  provisional screening by title and abstract, screening confirmed against the full
  text, coding, mechanisms and definitions.
- `docs/round4/sampling_notes.md`: how the sample was drawn.
- `scripts/robustness_affiliation.py`: the draw; `scripts/07_random_sample_comparison.py`:
  the comparison.
- The codebook (`codebook/codebook.md`), summarized in section 5.

## 2. Roles

- **Author.** Obtains the full texts, in the fixed order, and passes them to Claude
  in batches. Reviews every code, decides the cases flagged as doubtful and closes the
  dataset before the comparison.
- **Claude.** Screens and codes each text according to this protocol. Records the
  passage supporting each decision. Flags doubts without resolving them on its own.
  Runs the comparison once the author has closed the dataset.

In the article, the author coded the 110 works. Here the first coding is done by
another coder, so a difference between the samples could be due to the coder rather
than to the literature. To reduce that risk, the author reviews every code against
the text, as with the 110 works, and each decision is supported by a recorded
passage. There is no independent double coding, and the article says so when it
reports the exercise.

## 3. Work order and replacements

1. Work proceeds by period and, within each period, in the order of the `order`
   column.
2. Candidates are taken in order until the period's quota is filled: 6 in 2009-2015,
   10 in 2016-2020, 5 in 2021-2023 and 19 in 2024-2026.
3. A candidate excluded at screening or without an accessible full text (E6) is
   replaced by the next one in the same period. A replacement is never chosen by hand
   and no candidate is skipped for convenience.
4. If a period runs out of candidates, the list is extended with
   `--candidates-per-period PERIOD=N`. The random order is fixed by seed 20261124, so
   earlier candidates do not change. This was used on November 24, 2026 for 2009-2015
   (orders 13 to 24).
5. If a candidate turns out to be a work already coded under another identifier, it
   is excluded as a duplicate and replaced. This happens, for example, with
   W4239526852 and W4401062493, which are OpenAlex merges of two works in the sample.
   A chapter of a book already in the coded sample is also treated as a duplicate
   (case 2009-2015 no. 3, a chapter of the book by Carnoy et al., 2013).

## 4. Obtaining and delivering the texts

- **Sources, in order of preference:** `oa_url`, the DOI, institutional access, the
  publisher's or author's repository and, as a last resort, a direct request to the
  author of the work. The `notes_es` column records where the text came from.
- **Deadline for E6.** If the full text cannot be obtained after 3 days of searching,
  the candidate is excluded under E6 and replaced. Because of the journal's deadline,
  the author may apply E6 earlier; this is recorded in `notes_es`.
- **Language of the copy.** If only a translated copy of a work published in an
  admitted language can be obtained, E6 is recorded rather than I3 (case 2009-2015
  no. 15).
- **File name:** `<period>_<order>_<openalex_id>.pdf`; for example,
  `2009-2015_01_W2522579885.pdf`.
- **Delivery:** batches of up to 10 files, each with a message giving the period and
  order numbers. For each batch Claude returns the updated CSV and a list of doubts.

## 5. Screening and coding

### 5.1 Screening

Screening is applied first to the title and abstract, as in the article, and
confirmed against the full text. The provisional result goes in
`screening_title_abstract`; the final one in `screening_result`, with the value
`included` or `excluded` (the comparison counts only the `included` works in that
column). If `excluded`, the criterion code goes in `exclusion_criterion`.

Inclusion criteria (all four must be met):

- **I1.** The work studies BRICS as a group: its origin, functioning, agendas,
  institutions, relations with third parties or definition.
- **I2.** Published between 2001 and 2026.
- **I3.** Written in English, Spanish or Portuguese. Judged by the language of the
  full text, not by that of the abstract or by the OpenAlex metadata.
- **I4.** Article, book, chapter or review. Judged by the document, not by the type
  assigned by OpenAlex (case 2009-2015 no. 2: an Oxfam India discussion paper typed as
  an article). An article published in a hijacked journal, that is, under an ISSN that
  belongs to a journal in another field, is also excluded (case 2024-2026 no. 18,
  published under the ISSN of the film journal *Cineforum*; author's decision of
  November 24, 2026). The author reviewed each of the article's 110 works
  individually, so the rule does not introduce a difference of criterion between the
  two samples.

Exclusion criteria:

- **E1.** Uses the BRICS countries only as a statistical sample. Applied by reading
  even when the automatic rule has not flagged the work, as in the article. Example:
  W7211904473, which estimates the ecological footprint of ten countries and has
  "Geopolitical" in its title.
  **Reading rule (confirmed by the author on November 24, 2026).** Works that
  estimate or test relationships using the BRICS countries as a sample (econometrics,
  surveys with hypotheses, comparative indices) or that use the acronym only to
  delimit markets are excluded under E1. Descriptive comparisons among the member
  countries are included even when they do not analyze the group; they are coded as
  `set_of_countries` or `acronym`. The rule follows the article's practice, in which
  34 of the 110 works treat BRICS as a set of countries and 5 as an economic
  category. The article states it when describing the exercise.
- **E2.** A press release, an opinion column or a blog post.
- **E3.** A report by a bank, a central bank or a consultancy.
- **E4.** Studies a single member country without referring to the group, or refers
  to BRICS only as context (case 2024-2026 no. 20, centered on the Shanghai
  Cooperation Organisation).
- **E5.** A conference abstract, a book review or an editorial.
- **E6.** The full text could not be accessed (see section 4).

Two cases have their own rule. If the acronym designates something else, the work is
excluded under I1. If it duplicates a work already coded, it is recorded as
`duplicate` in `exclusion_criterion`.

### 5.2 Coding of the included works

The codebook's categories are used with the same values, so that the comparison is
direct. The labels in the working file are aligned with the exact values of
`sample_coded.csv`, and every update of the CSV checks this.

| Column | Values | Rule |
|---|---|---|
| `approach` | `economic`, `diplomatic`, `agenda`, `theoretical` | One main approach, defined by the work's main question. |
| `theme_area` | the ten areas of the codebook | One area per work. |
| `theme_open_code_es` | short text in Spanish | The subject on which the work asks its question. |
| `methodology_group` | the nine categories of the codebook | What the work does is coded, not what it declares. `qualitative_no_explicit_procedure` when it does not state how it selected or treated its sources. |
| `conceptualization` | the nine categories of the codebook | Only from an explicit term or characterization. If the work uses several, the one it uses to define the group is coded. |
| `conceptualization_term` | short literal quotation and page | The passage supporting the conceptualization. |
| `coded_from` | `full_text` | In this sample everything is coded from the full text. |
| `notes_es` | text | Source of the text, doubts and justification of borderline cases. |

Claude adds columns at the end of the CSV: `doubt`, with value `yes` or `no`, and
`doubtful_dimension`, which names the dimension or criterion in question; cases with
`doubt = yes` are decided by the author. It also adds the mechanism and definition
columns described below.

**Mechanisms.** The `mechanisms` column, with value `yes` or `no`, records whether the
work links features of BRICS with cooperation among its members, even if it does not
call BRICS an institution. The categories are the three institutional elements
defined in section 5.2 of the article: deliberative spaces, the information system
and the incentive system.

*Criterion (specified by the author on November 24, 2026, from the Zotova case,
2021-2023 no. 2).* `yes` is coded when the work attributes an identifiable effect to
a deliberative space, an information flow or an incentive or rule of BRICS. The
effect may concern the coordination of positions, the adjustment of national
policies, the members' permanence in the group or the capacity of its institutions.
It is enough for the attribution to be asserted, whether by the author or taken from
other authors, even if the work does not examine it with evidence. `no` is coded in
three cases:

- the work describes summits, working groups, the New Development Bank or its rules
  without linking them to an effect;
- it proposes a mechanism that does not yet exist;
- it calls BRICS a platform or forum in general terms, without stating what that
  space produces.

*Scope.* Because the criterion admits attributions without examination, the
`mechanism_scope` column records the difference. Its value is `analyzed` when the
work develops how the mechanism operates, with evidence or with an argument of its
own, and `asserted` when the attribution is stated without that development. The
article and the response memo report both figures. The share of `yes` measures how
many works attribute effects to mechanisms; the share of `analyzed` measures how many
study them.

*Intermediate values (added on November 25, 2026, during the review of the 71
collective-actor works among the 110).* Some works fall halfway:

- `mechanisms = partial`, with `mechanism_scope = mentioned`: the work names a
  deliberative space (summits, ministerial meetings, forums) as an instance of
  coordination among the members, but does not develop what it produces or attribute
  an identifiable effect to it. It differs from the third reason for `no` because the
  space is presented as a place of coordination and not as a platform in general
  terms. Reference cases: Gavrilenko and Shenshin (2024), Flemes (2010), Turzi (2011)
  and Silva Parada (2013).
- `defines_brics = yes_stated`: the work states or delimits what BRICS is, or takes
  a definition from another author, without developing it. Reference cases: Stein
  (2008), Gavrilenko and Shenshin (2024) and Turzi (2011). Negative delimitation is
  coded `yes`, as agreed by the author in the Panova (2021) case.

*Computation rule.* In the main proportions, `partial` counts as `no` and
`yes_stated` counts as `yes`, because the work does state a definition. Both values
are also reported separately, and the same rule applies to the random sample and to
the 110 works so that the comparison is symmetric.

When the value is `yes`, `mechanism_type` records which of the three elements is
involved (`deliberative_spaces`, `information` or `incentives`, separated by
semicolons if there are several), and `mechanism_passage_es` a short quotation with
its page. This answers the reviewer's first comment, because it measures the
mechanisms rather than the label. From November 25, 2026 the variable is also coded in
the 71 works among the 110 that treat BRICS as a collective actor
(`data/sample/definitions_mechanisms.csv`), with the author's case-by-case review, so
that it can be compared.

**Definitions (added on November 24, 2026 at the author's request).** These
distinguish between naming BRICS with a label and defining it. Four columns:

- `defines_brics` (`yes`/`no`): `yes` when the work states what BRICS is with
  features that delimit the category (for example, "an informal institution without a
  secretariat whose members coordinate through annual summits"). This includes
  negative delimitation, when the work states what BRICS is not and by which features
  (no founding treaty, secretariat or legal personality). A label alone ("the BRICS
  grouping", "a club") or a list of the members is coded `no`.
- `definition_text_es`: the definition, with a short quotation and page. If `no`, the
  labels used by the work are recorded and, where present, characterizations taken
  from others (interviewees, official declarations), noting that they are not the
  author's.
- `defines_concept` (`yes`/`no`): whether the work explains what it means by the
  category it applies to BRICS (institution, club, coalition, forum, organization,
  regime, etc.), either with its own definition or citing an author.
- `concept_definition_es`: that definition, with a short quotation, page and the
  author it relies on (for example, North 1990 or Keohane 1989), or "own".

The four columns were also coded in the 71 collective-actor works among the 110, with
the same values, and can be compared. They show whether the literature that calls
BRICS an institution, a club or a group grounds that label or only states it.

## 6. Quality control

1. **By batch.** Claude reports how many candidates were included, how many were
   excluded and under which criterion, and which remained doubtful.
2. **Author's review.** The author reviews every code. Each correction is recorded
   in `notes_es`, so that corrections can be counted as with the 110 works (79
   confirmed and 31 corrected).
3. **Closing the dataset.** The comparison with the most cited works is not examined
   until the 40 works have been coded and reviewed.

## 7. Analysis plan set in advance

The comparison is with the 90 works of the period strata, without the language
strata:

- **Approach:** share of `agenda`, overall and by period.
- **Methodology:** share of `qualitative_no_explicit_procedure`, overall and by
  period.
- **Conceptualization:** share of `institution` among the works that treat BRICS as a
  collective actor, and share of `group`.
- **Institutional mechanisms:** share of `mechanisms = yes` and, within it, of
  `mechanism_scope = analyzed`, among the works that treat BRICS as a collective
  actor, compared with the 71 of the 110 (see 5.2), and the distribution of
  `mechanism_type`.
- **Definitions:** share of works with `defines_brics = yes` and, among them, with
  `defines_concept = yes`, among the collective-actor works, compared with the 71 of
  the 110, and by conceptualization category.

The random sample weighs 2024-2026 more heavily than the 90 most cited works, which
have 20 works per period. Each comparable proportion is therefore reported in two
ways:

- within each period, only descriptively, because the groups are small;
- overall, with the 90 most cited works reweighted by the weight of each period in
  the eligible universe.

For each proportion the 95% Wilson interval and Fisher's exact test are reported.
With 40 works, the test detects only large differences. The text says so and does
not present a non-significant result as proof of equality.

**Reading rule, set before seeing the data.** The article's result is considered
consistent with the random sample if the reweighted proportion of the most cited
works falls within the Wilson interval of the random sample. If it falls outside,
the article limits that claim to the most cited works and reports the difference as
a result.

## 8. How it enters the article

- **Sections 3.1 and 3.3:** a paragraph describes the exercise, including the
  reading rule for E1. It is presented as a check on the conclusions about approaches
  and methodologies and does not replace the main sample.
- **Section 4.2:** one or two sentences with the result, and a table in the appendix.
- **Response memo:** the answer to the second comment reports the exercise and its
  result; the answer to the first comment can use the mechanisms, with their scope,
  and the definitions.
- **Repository:** the coded random sample and the comparison are added.

## 9. Schedule (journal deadline: around December 4, 2026)

| Date | Task |
|---|---|
| Nov 24 | Screening and coding of the four periods: 40 works coded. Doubts resolved by the author the same day; dataset ready for final review. |
| Nov 25-30 | Author's review and closing of the dataset. |
| Dec 1-2 | Comparison, appendix table and drafting in the article and the memo. |

Had the schedule not been met, the alternative already foreseen by the reviewer was
to limit the claims to the most cited works.

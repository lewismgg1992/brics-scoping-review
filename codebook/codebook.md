# Codebook

Each work in the sample was coded on four dimensions (sections 1 to 4), with its
bibliographic data recorded separately (section 5). The coding unit is the complete
work. Each of the 110 works was reviewed individually: in 84 cases the abstract was
sufficient for an initial coding of the four dimensions (`precoded_from = abstract`),
and in the remaining 26 the full text had to be read (`precoded_from = full_text`). All
codes were then verified against the full text: 79 codes were confirmed and 31
corrected. The columns named below are those of `data/sample/sample_coded.csv`.
Section 6 describes the variables on definitions and institutional mechanisms added
in the second round of review, and section 7 the coding of the random sample.

## 1. Approach (`approach`)

The first three categories come from a previous classification of the literature.
The protocol allowed a new category when five or more works did not fit; 16 works
formed the fourth one. Each work has one main approach.

| Code | Definition |
| --- | --- |
| `economic` | Studies the performance, markets, trade or investment of the BRICS countries, compared with one another or with other economies |
| `diplomatic` | Studies the foreign policy of a member or of a third party toward BRICS, or reconstructs interactions among the members |
| `agenda` | Studies BRICS cooperation in a thematic area (finance, health, climate, education, global governance, among others) or its sectoral institutions |
| `theoretical` | Its main question is what BRICS is or what role it plays in the international order, answered from an explicit theoretical framework |

## 2. Conceptualization of BRICS (`conceptualization`, `conceptualization_term`)

Coded only from explicit terms or characterizations; `conceptualization_term`
records the supporting wording. When a work used several terms, the one the author
uses to define BRICS was coded, not one used in passing.

| Code | Coded when the work… | Examples of terms |
| --- | --- | --- |
| `acronym` | presents it as a label for a group of markets or economies | "the BRIC economies", "emerging markets" |
| `set_of_countries` | names it by its members, without attributing unity of action to it | "BRICS countries", "BRICS nations", "países BRICS" |
| `group` | attributes unity of action to it, without rules of its own | "grouping", "coalition", "alliance", "bloc", "association" |
| `club` | defines it by exclusive membership and mutual recognition among its members | "club", "exclusive and informal club" |
| `forum` | defines it as a space for dialogue | "forum", "Foro BRICS" |
| `mechanism` | defines it as a cooperation or governance mechanism | "cooperation mechanism", "global governance mechanism" |
| `organization` | defines it as an international organization | "the BRICS organization" |
| `institution` | defines it as an institution, or explicitly characterizes it by its institutional features | "informal institution", "institutional dynamics" |
| `several` | combines two or more categories without choosing one | "economic club and new international organization" |

`acronym` and `set_of_countries` treat BRICS as a set of countries; the other seven
treat it as a collective actor.

## 3. Theme (`theme_open_code_es`, `theme_area`)

Each work received an open code (kept in Spanish, as assigned), later grouped into
ten areas:

| `theme_area` | Area |
| --- | --- |
| `global_governance_order` | Global governance and the international order |
| `foreign_policy` | Foreign policy of members and third parties |
| `finance_ndb` | Finance and the New Development Bank |
| `trade_economy` | Trade, investment and economic performance |
| `education_science_technology` | Education, science and technology |
| `enlargement` | Enlargement |
| `health` | Health |
| `climate_energy_resources` | Climate, energy and resources |
| `development_south_south` | Development and South-South cooperation |
| `digital_data` | Digital issues and data |

## 4. Methodology (`methodology_open_code_es`, `methodology_group`)

What the work does was coded, not what it declares. Open codes were grouped into:

| `methodology_group` | Description |
| --- | --- |
| `qualitative_no_explicit_procedure` | Qualitative or analytical-descriptive, without stating how sources were selected or treated |
| `quantitative_descriptive_data` | Quantitative or descriptive analysis of data, including indices and bibliometrics |
| `comparative` | Comparison of countries, cases or indicators |
| `case_study` | One or more case studies |
| `document_analysis` | Analysis of documents, such as summit declarations or commitments |
| `essay` | Essay, critical essay or editorial |
| `theoretical_conceptual` | Theoretical or conceptual argument |
| `historical_descriptive` | Historical reconstruction |
| `other` | Systematic literature review; scenario exercise |

## 5. Bibliographic data

Year, language, type of publication, source and country of the first author's
institution were taken from OpenAlex metadata. `cited_by_count` is the OpenAlex
count on October 7, 2026, used to rank candidates. `stratum` is the stratum through
which the work entered the sample (`lang_pt` and `lang_es` are the language strata).

## 6. Definitions and institutional mechanisms (`data/sample/definitions_mechanisms.csv`)

Recorded for the 71 works that treat BRICS as a collective actor (every
conceptualization except `acronym` and `set_of_countries`), to distinguish between
naming the group and explaining its cooperation. Each code is supported by a passage
and its page. Columns ending in `_es` hold the coder's free-text notes and glosses in
Spanish, as `theme_open_code_es` and `methodology_open_code_es` do in
`sample_coded.csv`; quotations in them are in the language of the coded work.

| Column | Values | Rule |
| --- | --- | --- |
| `defines_brics` | `yes`, `yes_stated`, `no` | `yes` when the work states what BRICS is with features that delimit the category, including negative delimitation (no founding treaty, secretariat or legal personality). `yes_stated` when a definition is stated or cited but not developed; it counts as `yes`. A label alone or a list of members is `no`. |
| `definition_text_es` | text | The definition, with page, or the labels the work uses. |
| `defines_concept` | `yes`, `no` | Whether the work explains the category it applies to BRICS (institution, club, coalition, forum, organization, regime), with its own definition or citing an author. |
| `concept_definition_es` | text | That definition, with page and the author it relies on. |
| `mechanisms` | `yes`, `partial`, `no` | `yes` when the work attributes an identifiable effect to a deliberative space, an information flow or an incentive or rule of BRICS. The effect may concern the coordination of positions, the adjustment of national policies, the members' permanence in the group or the capacity of its organizations. An asserted attribution is enough. `partial` when a deliberative space is named as an instance of coordination without attributing an effect to it; it counts as `no`. `no` when the work describes summits or rules without linking them to an effect, proposes a mechanism that does not exist or calls BRICS a platform in general terms. |
| `mechanism_type` | `deliberative_spaces`, `information`, `incentives` | The institutional element(s) involved, separated by semicolons. |
| `mechanism_scope` | `analyzed`, `asserted`, `mentioned` | `analyzed` when the work develops how the mechanism operates, with evidence or its own argument; `asserted` when it only states the effect; `mentioned` for `partial`. |
| `mechanism_passage_es` | text | Supporting passage with page. |
| `doubt`, `doubtful_dimension`, `notes_es` | text | Doubtful cases and the author's decisions on them. |

Precedents applied: a rule of a BRICS institution that affects its capacity counts
as an incentive (`yes`); values held in common by the members, as opposed to rules,
do not count; a work that attributes explanatory value to the institution as a
concept counts as `yes`.

## 7. Random sample (`data/random_sample/random_sample_coded.csv`)

The 92 candidates of the random draw (seed 20261124), in the order fixed by the
draw (`period`, `order`), with screening and coding.

| Column | Values | Rule |
| --- | --- | --- |
| `status` | `coded`, `excluded`, `excluded_title_abstract`, `reserve_not_reached` | `coded`: included and coded within the period quota; `excluded`: excluded after screening; `excluded_title_abstract`: excluded on title and abstract before the quota was filled; `reserve_not_reached`: listed but not reviewed because the quota was filled earlier. |
| `screening_title_abstract`, `criterion_title_abstract` | `included`, `excluded`; criterion code | Provisional screening on title and abstract. |
| `screening_result`, `exclusion_criterion` | `included`, `excluded`; `I1`-`I4`, `E1`-`E6`, `duplicate` | Screening confirmed against the full text. Criteria as in the article; see `docs/round4/random_sample_protocol.md`, section 5.1. |
| `screening_note_es` | text | Note on the screening decision. |
| `approach`, `theme_area`, `theme_open_code_es`, `methodology_group`, `conceptualization`, `conceptualization_term` | as in sections 1 to 4 | Coded from the full text (`coded_from = full_text`). |
| Mechanism and definition columns | as in section 6 | Same rules and values. |
| `doi`, `source`, `oa_is_oa`, `oa_url`, `author_countries` | from OpenAlex | Added by a query by identifier on November 24, 2026. |

The protocol and the sampling notes are in `docs/round4/`. Abstracts are not
included, as in the rest of the repository.

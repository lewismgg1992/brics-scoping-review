# Codebook

Each work in the sample was coded on five dimensions. The coding unit is the
complete work. Codes were first assigned from the abstract (101 works) or the title
(9 works) and then verified against the full text: 79 codes were confirmed and 31
corrected. The columns named below are those of `data/sample/sample_coded.csv`.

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

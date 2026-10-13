"""Shared configuration and helpers for the BRICS scoping review pipeline.

Everything the article reports about the search, the cleaning rules, the
statistical-sample flag (criterion E1) and the vocabulary analysis is defined
here, so that a change to a rule is made in one place.

Only the Python standard library is used.
"""

import csv
import json
import math
import os
import re
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
RAW = os.path.join(DATA, "raw")
OUT = os.path.join(ROOT, "outputs")

# ---------------------------------------------------------------------------
# Search (Appendix A.1)
# ---------------------------------------------------------------------------

POLITICAL_INSTITUTIONAL_TERMS = [
    "cooperation", "cooperación", "cooperação",
    "institution", "institutional", "institución", "instituição",
    "summit", "cumbre", "cúpula",
    '"global governance"', "gobernanza", "governança",
    "forum", "foro", "club", "grouping",
    '"foreign policy"', '"política exterior"', '"política externa"',
    '"New Development Bank"',
    "multilateralism", "multilateralismo",
    "expansion", "membership",
]

OPENALEX_FILTER = ",".join([
    "title.search:BRICS",
    "publication_year:2001-2026",
    "language:en|es|pt",
    "type:article|book-chapter|book|review",
    # OpenAlex fields: 33 Social Sciences, 20 Economics/Econometrics/Finance,
    # 14 Business, Management and Accounting
    "primary_topic.field.id:33|20|14",
    "title_and_abstract.search:" + " OR ".join(POLITICAL_INSTITUTIONAL_TERMS),
])

OPENALEX_SELECT = ",".join([
    "id", "display_name", "publication_year", "language", "type",
    "cited_by_count", "primary_topic", "authorships", "abstract_inverted_index",
])

# ---------------------------------------------------------------------------
# Periods (section 3 and Appendix A.3)
# ---------------------------------------------------------------------------

PERIODS = [
    (2001, 2005, "2001-2005"),
    (2006, 2008, "2006-2008"),
    (2009, 2015, "2009-2015"),
    (2016, 2020, "2016-2020"),
    (2021, 2023, "2021-2023"),
    (2024, 2026, "2024-2026"),
]
PERIOD_LABELS = [p[2] for p in PERIODS if p[2] != "2001-2005"]


def period_of(year):
    for lo, hi, label in PERIODS:
        if lo <= int(year) <= hi:
            return label
    return None


# ---------------------------------------------------------------------------
# Cleaning (Appendix A.2)
# ---------------------------------------------------------------------------

ACRONYM_IN_TITLE = re.compile(r"\bBRICS?\b", re.IGNORECASE)


def normalize_title(title):
    t = unicodedata.normalize("NFKD", title or "")
    t = "".join(c for c in t if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9]+", "", t)


# ---------------------------------------------------------------------------
# Criterion E1: works that use the BRICS countries only as a statistical
# sample (Appendix A.2). A work is flagged when its title or abstract
# contains an econometric term and its title contains no political term.
# The rule cannot see works without an abstract, so the count is a minimum.
# ---------------------------------------------------------------------------

ECONOMETRIC_TERMS = [
    r"panel", r"ardl", r"cointegrat\w*", r"gmm", r"nexus", r"emissions?", r"co2",
    r"carbon", r"ecological footprint", r"granger", r"var model",
    r"vector autoregressi\w*", r"quantile", r"regression", r"econometric\w*",
    r"stock markets?", r"volatility", r"spillovers?", r"garch",
    r"environmental kuznets", r"ekc", r"pollution",
    r"environmental (?:quality|degradation)", r"financial development",
    r"non-?linear", r"load capacity factor",
]
# "institution" is deliberately absent: "institutional quality" is a common
# regressor in econometric studies of the BRICS countries.
POLITICAL_TITLE_TERMS = [
    r"cooperation", r"cooperación", r"cooperação", r"summit", r"cumbre",
    r"cúpula", r"foreign policy", r"política exterior", r"política externa",
    r"global governance", r"gobernanza", r"governança", r"club", r"bloc",
    r"bloque", r"bloco", r"forum", r"foro", r"grouping",
    r"new development bank", r"multilateral\w*", r"geopolitic\w*",
    r"enlargement", r"expansion", r"membership", r"diplomac\w*",
]
_ECON_RE = re.compile(r"\b(" + "|".join(ECONOMETRIC_TERMS) + r")\b", re.IGNORECASE)
_POL_RE = re.compile(r"\b(" + "|".join(POLITICAL_TITLE_TERMS) + r")\b", re.IGNORECASE)


def is_statistical_sample(title, abstract):
    text = (title or "") + " " + (abstract or "")
    return bool(_ECON_RE.search(text)) and not _POL_RE.search(title or "")


# ---------------------------------------------------------------------------
# Vocabulary analysis (Appendix A.5)
# A term is counted only when the text attributes it to BRICS through
#   predication:  "BRICS is a ...", "BRICS as a ...", "el BRICS es ...",
#                 "o BRICS é ...", with up to three words before the term;
#   apposition:   "... such as the BRICS", "... known as BRICS",
#                 "... como el BRICS";
#   modifier:     "the BRICS grouping", "the BRICS forum".
# ---------------------------------------------------------------------------

VOCABULARY = {
    "group_or_grouping": r"group(?:ing)?s?|grupos?|agrupamientos?|agrupamentos?|agrupaci[oó]n",
    "partnership": r"partnerships?|associations?|asociaci[oó]n|associa[cç][aã]o|parcer[ií]a",
    "bloc": r"blocs?|bloques?|blocos?",
    "coalition_or_alliance": r"coalitions?|alliances?|coalici[oó]n|alianzas?|coaliz[aã]o|alian[cç]as?",
    "platform": r"platforms?|plataformas?",
    "organization": r"organi[sz]ations?|organizaci[oó]n|organiza[cç][aã]o",
    "forum": r"forums?|fora|foros?|f[oó]rum",
    "mechanism": r"mechanisms?|mecanismos?",
    "club": r"clubs?|clubes?",
    "institution": r"institutions?|instituci[oó]n|institui[cç][aã]o",
}
COUNTRY_SET = (r"BRICS?\s+(?:countries|nations|economies|states|member\s+(?:countries|states)|members)"
               r"|pa[ií]ses\s+(?:del\s+|dos\s+|do\s+)?BRICS?"
               r"|economías\s+(?:del\s+)?BRICS?|economias\s+(?:do\s+|dos\s+)?BRICS?")

_W = r"[\w'’\-]+"
_UP_TO_3 = r"(?:" + _W + r"\s+){0,3}"
_BRICS = r"(?:the\s+|el\s+|o\s+|los\s+|os\s+)?BRICS"


def _patterns(term):
    t = r"(?:" + term + r")\b"
    predication = (
        _BRICS + r"\s*(?:\([^)]*\)\s*)?,?\s*"
        r"(?:is|as|was|has\s+become|became|remains|es|como|é|foi|se\s+ha\s+convertido\s+en|se\s+tornou)\s+"
        + _UP_TO_3 + t
    )
    apposition = t + r"\s*,?\s*(?:" + _UP_TO_3 + r")?(?:such\s+as|known\s+as|called|like|como)\s+" + _BRICS + r"\b"
    # Modifier only in the singular: "the BRICS forum" characterizes the group,
    # while "BRICS institutions" usually refers to bodies the group created.
    modifier = r"\bBRICS\s+(?:\+\s*|plus\s+)?(?:" + term + r")(?<![sS])\b"
    return [re.compile(p, re.IGNORECASE) for p in (predication, apposition, modifier)]


VOCAB_PATTERNS = {k: _patterns(v) for k, v in VOCABULARY.items()}
COUNTRY_SET_RE = re.compile(COUNTRY_SET, re.IGNORECASE)
# A match is discarded when the 25 characters before it contain a negation
# ("... if not BRICS as an institution") or end in "Bank", which signals that
# the subject is the New Development Bank and not the group.
_NEGATION_BEFORE = re.compile(r"\bif\s+not\b|\bnot\s+(?:an?\s+)?$|\bnor\b", re.IGNORECASE)
_BANK_BEFORE = re.compile(r"Bank\s*$|Bank\s+(?:of\s+)?(?:the\s+)?$", re.IGNORECASE)


def characterizing_terms(abstract):
    """Return the set of vocabulary categories attributed to BRICS in a text."""
    text = abstract or ""
    found = set()
    for key, pats in VOCAB_PATTERNS.items():
        for p in pats:
            for m in p.finditer(text):
                before = text[max(0, m.start() - 25):m.start()]
                if _NEGATION_BEFORE.search(before) or _BANK_BEFORE.search(before):
                    continue
                found.add(key)
                break
            if key in found:
                break
    return found


# ---------------------------------------------------------------------------
# Statistics (Appendix A.5): Wilson intervals, Fisher's exact test and the
# chi-square test for a 2x2 table, written out to avoid dependencies.
# ---------------------------------------------------------------------------

def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (centre - half, centre + half)


def fisher_exact(a, b, c, d):
    """Two-sided Fisher exact test for [[a, b], [c, d]]."""
    r1, r2, c1, n = a + b, c + d, a + c, a + b + c + d

    def prob(x):
        return math.comb(r1, x) * math.comb(r2, c1 - x) / math.comb(n, c1)

    p_obs = prob(a)
    lo, hi = max(0, c1 - r2), min(r1, c1)
    return min(1.0, sum(prob(x) for x in range(lo, hi + 1) if prob(x) <= p_obs * (1 + 1e-7)))


def chi_square_2x2(a, b, c, d):
    """Pearson chi-square with Yates continuity correction; returns (chi2, p)."""
    n = a + b + c + d
    den = (a + b) * (c + d) * (a + c) * (b + d)
    if den == 0:
        return float("nan"), float("nan")
    chi2 = n * max(0.0, abs(a * d - b * c) - n / 2) ** 2 / den
    return chi2, math.erfc(math.sqrt(chi2 / 2))


# ---------------------------------------------------------------------------
# I/O helpers
# ---------------------------------------------------------------------------

def read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def write_jsonl(path, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def read_csv(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path, rows, fieldnames=None):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    rows = list(rows)
    if fieldnames is None:
        fieldnames = list(rows[0].keys()) if rows else []
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def latest_raw():
    files = sorted(f for f in os.listdir(RAW) if f.startswith("openalex_") and f.endswith(".jsonl"))
    if not files:
        raise SystemExit("No raw snapshot found in data/raw/. Run 01_fetch_openalex.py first.")
    return os.path.join(RAW, files[-1])

#!/usr/bin/env python3
"""
Revisión de alcance sobre el BRICS (RAEP, manuscrito 314), ronda 4.

Dos tareas pedidas por el revisor externo:

  A. Afiliación por período (pedido 3): proporción de trabajos del universo con
     al menos un autor afiliado a una institución latinoamericana, por período y
     con independencia del idioma de publicación.
  B. Ejercicio de robustez (pedido 2): muestra aleatoria de trabajos elegibles
     del universo, fuera de los 110 ya codificados, para codificarla con las
     mismas categorías y compararla con los trabajos más citados.

El script solo usa la biblioteca estándar de Python (3.8 o posterior) y repite
la consulta y la depuración del artículo (sección 3.1 y anexo A.1).

------------------------------------------------------------------------------
CÓMO USARLO
------------------------------------------------------------------------------
Paso 1. Descargar el universo una sola vez y guardarlo:

    python robustez_afiliacion.py descargar

    Guarda data/raw/openalex_<fecha>.jsonl. Necesita acceso a api.openalex.org.
    El contenedor de Claude no lo tiene: correr este paso en tu computadora o
    pedirle a Claude que lo haga desde Chrome. Con --hasta 2026-10-07 (valor
    por defecto) se descartan los trabajos publicados después de la consulta
    del artículo. Igual pueden entrar registros indexados después de esa
    fecha, así que el total no va a coincidir exactamente con los 2.880 del
    artículo. Informar la diferencia. En la descarga del 24/11/2026 la misma
    consulta devolvió 3.526 registros y 3.458 trabajos depurados (26 sin la
    sigla en el título y 42 duplicados): OpenAlex amplió su índice después de
    octubre, sobre todo en 2024-2026 (1.649 trabajos frente a 1.134).

    Alternativa sin Python local (la usada el 24/11/2026): desde una pestaña de
    Chrome abierta en api.openalex.org, descargar las páginas con fetch() en
    JavaScript, cargar Pyodide (cdn.jsdelivr.net/pyodide) y ejecutar este
    mismo archivo sobre el JSONL escrito en el sistema de archivos de Pyodide.

Paso 2. Afiliación por período (tarea A):

    python robustez_afiliacion.py afiliacion --snapshot data/raw/openalex_<fecha>.jsonl

    Escribe salidas/afiliacion_por_periodo.csv. Para cada período informa:
    - trabajos del universo depurado;
    - trabajos con al menos un país de afiliación (y el % sin dato);
    - trabajos con al menos un autor latinoamericano, con y sin Brasil, como %
      del total y como % de los trabajos con dato de país;
    - los mismos conteos excluyendo los trabajos marcados por la regla E1;
    - el cruce entre afiliación latinoamericana e idioma (en / es / pt).

Paso 3. Muestra aleatoria (tarea B):

    python robustez_afiliacion.py muestra --snapshot data/raw/openalex_<fecha>.jsonl \
        --muestra-codificada data/sample/sample_coded.csv --n 30 --semilla 20261124

    Escribe salidas/muestra_aleatoria.csv con una lista ordenada de candidatos,
    el doble de la cuota (n), estratificada por período en proporción al
    universo elegible. Columnas vacías para cribar (I1, E2-E6) y codificar
    (enfoque, tema, metodología, conceptualización y término textual).

    Regla de uso: codificar en el orden de la columna "orden", dentro de cada
    período. Si un candidato no cumple los criterios de cribado, anotar el
    motivo y pasar al siguiente del mismo período, hasta completar la cuota
    del período ("cuota_periodo"). Así se reproduce el procedimiento del
    artículo: los reemplazos siguen un orden fijado de antemano, que nadie
    elige a mano.

    Si se agotan los candidatos de un período, se piden más con
    --candidatos-por-periodo PERIODO=N (repetible). Los primeros 2 x cuota no
    cambian: el orden de cada período depende solo del universo elegible y de
    la semilla. Usado el 24/11/2026 con 2009-2015=24 (ver
    muestra_aleatoria_n40_notas.md).

Paso 4. Comparación:

    python robustez_afiliacion.py comparar --aleatoria salidas/muestra_aleatoria_codificada.csv \
        --muestra-codificada data/sample/sample_coded.csv

    Compara la distribución de enfoques y metodologías (y de
    conceptualización, si se codificó) entre la muestra aleatoria y los 90
    trabajos de los estratos por período. Informa proporciones, intervalos de
    Wilson y la prueba exacta de Fisher para las categorías principales
    (agendas; sin procedimiento explícito).

    Ojo con la composición: la muestra aleatoria se reparte en proporción al
    universo (con mucho peso de 2024-2026), mientras que los más citados
    tienen 20 trabajos por período. Comparar también dentro de cada período
    cuando el tamaño lo permita, o reponderar los más citados por el peso de
    cada período en el universo.

Definiciones:
- Universo elegible para la muestra aleatoria: universo depurado, con resumen,
  sin marca E1 y fuera de los 110 trabajos ya codificados. Los criterios de
  cribado se aplican por lectura del título y el resumen, igual que en el
  artículo.
- América Latina: los 19 países de AMERICA_LATINA, que incluyen a Brasil. Los
  resultados se informan con y sin Brasil.
- Período: 2006-2008, 2009-2015, 2016-2020, 2021-2023 y 2024-2026.
- País: se toma de authorships[].countries y de
  authorships[].institutions[].country_code. "Con dato de país" significa que
  al menos un autor tiene país. La falta de datos no es pareja entre
  períodos (48 % en 2009-2015 y 28 % en 2024-2026 el 24/11/2026), así que las
  proporciones comparables son las calculadas sobre los trabajos con dato.

Resultado de la tarea A (24/11/2026): salidas/afiliacion_por_periodo_2026-11-24.csv.
"""

import argparse
import csv
import datetime
import json
import math
import os
import random
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request

# ---------------------------------------------------------------------------
# Consulta del artículo (anexo A.1): idéntica a scripts/common.py del repositorio
# ---------------------------------------------------------------------------
TERMS = [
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


def openalex_filter(hasta):
    parts = [
        "title.search:BRICS",
        "publication_year:2001-2026",
        "language:en|es|pt",
        "type:article|book-chapter|book|review",
        "primary_topic.field.id:33|20|14",
        "title_and_abstract.search:" + " OR ".join(TERMS),
    ]
    if hasta:
        parts.append("to_publication_date:" + hasta)
    return ",".join(parts)


SELECT = ("id,display_name,publication_year,language,type,cited_by_count,"
          "authorships,abstract_inverted_index")

PERIODS = [(2006, 2008, "2006-2008"), (2009, 2015, "2009-2015"), (2016, 2020, "2016-2020"),
           (2021, 2023, "2021-2023"), (2024, 2026, "2024-2026")]

AMERICA_LATINA = {"AR", "BO", "BR", "CL", "CO", "CR", "CU", "DO", "EC", "SV",
                  "GT", "HN", "MX", "NI", "PA", "PY", "PE", "UY", "VE"}

ACRONYM_IN_TITLE = re.compile(r"\bBRICS?\b", re.IGNORECASE)

ECONOMETRIC = [r"panel", r"ardl", r"cointegrat\w*", r"gmm", r"nexus", r"emissions?", r"co2",
               r"carbon", r"ecological footprint", r"granger", r"var model",
               r"vector autoregressi\w*", r"quantile", r"regression", r"econometric\w*",
               r"stock markets?", r"volatility", r"spillovers?", r"garch",
               r"environmental kuznets", r"ekc", r"pollution",
               r"environmental (?:quality|degradation)", r"financial development",
               r"non-?linear", r"load capacity factor"]
POLITICAL = [r"cooperation", r"cooperación", r"cooperação", r"summit", r"cumbre",
             r"cúpula", r"foreign policy", r"política exterior", r"política externa",
             r"global governance", r"gobernanza", r"governança", r"club", r"bloc",
             r"bloque", r"bloco", r"forum", r"foro", r"grouping",
             r"new development bank", r"multilateral\w*", r"geopolitic\w*",
             r"enlargement", r"expansion", r"membership", r"diplomac\w*"]
ECON_RE = re.compile(r"\b(" + "|".join(ECONOMETRIC) + r")\b", re.IGNORECASE)
POL_RE = re.compile(r"\b(" + "|".join(POLITICAL) + r")\b", re.IGNORECASE)


def period_of(year):
    for lo, hi, label in PERIODS:
        if lo <= int(year) <= hi:
            return label
    return None


def normalize_title(t):
    t = unicodedata.normalize("NFKD", t or "")
    t = "".join(c for c in t if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9]+", "", t)


def abstract_text(inv):
    if not inv:
        return ""
    pos = {}
    for word, idx in inv.items():
        for i in idx:
            pos[i] = word
    return " ".join(pos[i] for i in sorted(pos))


def is_e1(title, abstract):
    return bool(ECON_RE.search((title or "") + " " + (abstract or ""))) and not POL_RE.search(title or "")


def countries(work):
    cc = set()
    for a in work.get("authorships") or []:
        for c in a.get("countries") or []:
            cc.add(c.upper())
        for inst in a.get("institutions") or []:
            if inst.get("country_code"):
                cc.add(inst["country_code"].upper())
    return cc


def first_author_countries(work):
    au = work.get("authorships") or []
    if not au:
        return set()
    a = au[0]
    cc = {c.upper() for c in a.get("countries") or []}
    cc |= {i["country_code"].upper() for i in a.get("institutions") or [] if i.get("country_code")}
    return cc


# ---------------------------------------------------------------------------
# Paso 1: descarga
# ---------------------------------------------------------------------------
def descargar(hasta, mailto, api_key, out_dir):
    """Descarga por páginas numeradas (page=1, 2, ...).

    Al 24/11/2026, OpenAlex exige una clave gratuita para paginar con
    cursor; con page= no hace falta clave hasta 10.000 resultados, y este
    universo tiene unos 3.500. Se ordena por año y se descartan los
    identificadores repetidos entre páginas.
    """
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, f"openalex_{datetime.date.today().isoformat()}.jsonl")
    page, n, total, seen = 1, 0, None, set()
    with open(out, "w", encoding="utf-8") as f:
        while True:
            q = {"filter": openalex_filter(hasta), "select": SELECT, "per-page": "200",
                 "page": str(page), "sort": "publication_year:asc"}
            if mailto:
                q["mailto"] = mailto
            if api_key:
                q["api_key"] = api_key
            url = "https://api.openalex.org/works?" + urllib.parse.urlencode(q)
            with urllib.request.urlopen(url, timeout=60) as r:
                data = json.load(r)
            total = data["meta"]["count"]
            for w in data["results"]:
                if w["id"] in seen:
                    continue
                seen.add(w["id"])
                f.write(json.dumps(w, ensure_ascii=False) + "\n")
                n += 1
            if not data["results"] or n >= total:
                break
            page += 1
            time.sleep(0.2)
    print(f"{n} registros guardados en {out} (OpenAlex informa {total})")
    return out


# ---------------------------------------------------------------------------
# Depuración (sección 3.1, paso 2)
# ---------------------------------------------------------------------------
def universo(snapshot):
    raw = [json.loads(l) for l in open(snapshot, encoding="utf-8") if l.strip()]
    con_sigla = [w for w in raw if ACRONYM_IN_TITLE.search(w.get("display_name") or "")]
    by_title = {}
    for w in con_sigla:
        k = normalize_title(w.get("display_name"))
        if k not in by_title or (w.get("cited_by_count") or 0) > (by_title[k].get("cited_by_count") or 0):
            by_title[k] = w
    rows = []
    for w in by_title.values():
        per = period_of(w["publication_year"])
        if not per:
            continue
        ab = abstract_text(w.get("abstract_inverted_index"))
        rows.append({
            "id": w["id"].rsplit("/", 1)[-1], "title": w.get("display_name") or "",
            "year": w["publication_year"], "period": per, "language": w.get("language"),
            "type": w.get("type"), "cited_by_count": w.get("cited_by_count") or 0,
            "abstract": ab, "e1": is_e1(w.get("display_name"), ab),
            "countries": countries(w), "first_author_countries": first_author_countries(w),
        })
    print(f"Registros: {len(raw)}; sin la sigla en el título: {len(raw) - len(con_sigla)}; "
          f"duplicados: {len(con_sigla) - len(by_title)}; universo: {len(rows)}")
    return rows


# ---------------------------------------------------------------------------
# Paso 2: afiliación por período
# ---------------------------------------------------------------------------
def pct(k, n):
    return f"{100 * k / n:.1f}" if n else ""


def afiliacion(rows, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    out = []
    for subset_name, subset in (("universo", rows), ("universo_sin_E1", [r for r in rows if not r["e1"]])):
        for _, _, per in PERIODS + [(0, 0, "Total")]:
            rs = subset if per == "Total" else [r for r in subset if r["period"] == per]
            n = len(rs)
            dato = [r for r in rs if r["countries"]]
            la = [r for r in rs if r["countries"] & AMERICA_LATINA]
            la_sin_br = [r for r in rs if r["countries"] & (AMERICA_LATINA - {"BR"})]
            br = [r for r in rs if "BR" in r["countries"]]
            fa_la = [r for r in rs if r["first_author_countries"] & AMERICA_LATINA]
            es_pt = [r for r in rs if r["language"] in ("es", "pt")]
            la_en = [r for r in la if r["language"] == "en"]
            la_espt = [r for r in la if r["language"] in ("es", "pt")]
            espt_no_la = [r for r in es_pt if r["countries"] and not (r["countries"] & AMERICA_LATINA)]
            out.append({
                "conjunto": subset_name, "periodo": per, "trabajos": n,
                "con_dato_pais": len(dato), "pct_sin_dato": pct(n - len(dato), n),
                "al_menos_un_autor_AL": len(la), "pct_AL_total": pct(len(la), n),
                "pct_AL_con_dato": pct(len(la), len(dato)),
                "AL_sin_Brasil": len(la_sin_br), "pct_AL_sin_BR_con_dato": pct(len(la_sin_br), len(dato)),
                "Brasil": len(br), "primer_autor_AL": len(fa_la),
                "en_es_o_pt": len(es_pt), "pct_es_pt": pct(len(es_pt), n),
                "AL_publicados_en_ingles": len(la_en), "AL_publicados_en_es_pt": len(la_espt),
                "es_pt_sin_autor_AL_con_dato": len(espt_no_la),
            })
    path = os.path.join(out_dir, "afiliacion_por_periodo.csv")
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    for r in out:
        print(r)
    print("Escrito:", path)


# ---------------------------------------------------------------------------
# Paso 3: muestra aleatoria estratificada
# ---------------------------------------------------------------------------
CODING_COLS = ["cribado_resultado", "criterio_exclusion", "enfoque", "tema_area", "tema_codigo_abierto",
               "metodologia", "conceptualizacion", "termino_textual", "codificado_desde", "observaciones"]


def parse_candidatos(specs):
    """Convierte ["2009-2015=24", ...] en {"2009-2015": 24}."""
    out = {}
    validos = {p for _, _, p in PERIODS}
    for spec in specs or []:
        per, _, num = spec.partition("=")
        if per not in validos or not num.isdigit():
            raise SystemExit(f"--candidatos-por-periodo inválido: {spec!r} (formato PERIODO=N, p. ej. 2009-2015=24)")
        out[per] = int(num)
    return out


def muestra(rows, coded_csv, n, seed, out_dir, candidatos_por_periodo=None):
    """Muestra aleatoria estratificada por período.

    candidatos_por_periodo: {período: cantidad} para pedir, en esos períodos,
    otra cantidad de candidatos en lugar de 2 x cuota. No cambia el universo
    elegible, la semilla ni la mezcla: shuffle se aplica a todo el pool de cada
    período, en el orden de PERIODS, y el número de candidatos solo decide
    cuántos se toman de esa lista ya mezclada. Los primeros 2 x cuota son
    siempre los mismos.
    """
    candidatos_por_periodo = candidatos_por_periodo or {}
    ya = set()
    if coded_csv and os.path.exists(coded_csv):
        ya = {r["openalex_id"] for r in csv.DictReader(open(coded_csv, encoding="utf-8"))}
    elig = [r for r in rows if r["abstract"] and not r["e1"] and r["id"] not in ya]
    print(f"Universo elegible: {len(elig)} (con resumen, sin E1, fuera de los {len(ya)} codificados)")
    rng = random.Random(seed)
    tot = len(elig)
    # Cuotas proporcionales al universo elegible (método del mayor resto)
    sizes = {p: sum(1 for r in elig if r["period"] == p) for _, _, p in PERIODS}
    raw_q = {p: n * s / tot for p, s in sizes.items()}
    quota = {p: int(q) for p, q in raw_q.items()}
    for p in sorted(raw_q, key=lambda p: raw_q[p] - quota[p], reverse=True)[: n - sum(quota.values())]:
        quota[p] += 1
    out = []
    for _, _, p in PERIODS:
        pool = sorted((r for r in elig if r["period"] == p), key=lambda r: r["id"])
        rng.shuffle(pool)
        k_max = candidatos_por_periodo.get(p, 2 * quota[p])
        for k, r in enumerate(pool[:k_max], 1):
            out.append({"periodo": p, "cuota_periodo": quota[p], "orden": k, "openalex_id": r["id"],
                        "anio": r["year"], "idioma": r["language"], "tipo": r["type"],
                        "citas": r["cited_by_count"], "titulo": r["title"], "resumen": r["abstract"],
                        **{c: "" for c in CODING_COLS}})
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "muestra_aleatoria.csv")
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print("Cuotas por período:", quota)
    extra = {p: k for p, k in candidatos_por_periodo.items()}
    detalle = "el doble de la cuota" + (f", salvo {extra}" if extra else "")
    print(f"Candidatos: {len(out)} ({detalle}). Semilla: {seed}. Escrito: {path}")


# ---------------------------------------------------------------------------
# Paso 4: comparación
# ---------------------------------------------------------------------------
def wilson(k, n, z=1.959963984540054):
    if not n:
        return (float("nan"), float("nan"))
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return c - h, c + h


def fisher(a, b, c, d):
    r1, r2, c1, n = a + b, c + d, a + c, a + b + c + d
    prob = lambda x: math.comb(r1, x) * math.comb(r2, c1 - x) / math.comb(n, c1)
    p0 = prob(a)
    return min(1.0, sum(prob(x) for x in range(max(0, c1 - r2), min(r1, c1) + 1) if prob(x) <= p0 * (1 + 1e-7)))


def comparar(aleatoria_csv, coded_csv):
    al = [r for r in csv.DictReader(open(aleatoria_csv, encoding="utf-8")) if r["cribado_resultado"] == "incluido"]
    mc = [r for r in csv.DictReader(open(coded_csv, encoding="utf-8")) if r["stratum"] in {p for _, _, p in PERIODS}]
    pares = [("enfoque", "approach", "agenda"),
             ("metodologia", "methodology_group", "qualitative_no_explicit_procedure"),
             ("conceptualizacion", "conceptualization", "institution")]
    print(f"Muestra aleatoria incluida: {len(al)}; más citados (estratos por período): {len(mc)}")
    for col_a, col_m, foco in pares:
        if not any(r[col_a] for r in al):
            continue
        print(f"\n{col_a}")
        cats = sorted({r[col_a] for r in al} | {r[col_m] for r in mc})
        for c in cats:
            ka = sum(r[col_a] == c for r in al)
            km = sum(r[col_m] == c for r in mc)
            print(f"  {c:40s} aleatoria {ka:3d} ({pct(ka, len(al))}%)   más citados {km:3d} ({pct(km, len(mc))}%)")
        ka = sum(r[col_a] == foco for r in al)
        km = sum(r[col_m] == foco for r in mc)
        lo, hi = wilson(ka, len(al))
        print(f"  {foco}: aleatoria {pct(ka, len(al))}% (IC 95 % {100*lo:.1f}-{100*hi:.1f}), "
              f"más citados {pct(km, len(mc))}%; Fisher p = {fisher(ka, len(al)-ka, km, len(mc)-km):.3f}")


# ---------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("descargar")
    d.add_argument("--hasta", default="2026-10-07", help="fecha máxima de publicación (vacío = sin límite)")
    d.add_argument("--mailto", default="", help="correo para el 'polite pool' de OpenAlex (opcional)")
    d.add_argument("--api-key", default="", help="clave gratuita de OpenAlex (opcional)")
    d.add_argument("--out", default="data/raw")
    a = sub.add_parser("afiliacion")
    a.add_argument("--snapshot", required=True)
    a.add_argument("--out", default="salidas")
    m = sub.add_parser("muestra")
    m.add_argument("--snapshot", required=True)
    m.add_argument("--muestra-codificada", default="data/sample/sample_coded.csv")
    m.add_argument("--n", type=int, default=30)
    m.add_argument("--semilla", type=int, default=20261124)
    m.add_argument("--out", default="salidas")
    m.add_argument("--candidatos-por-periodo", action="append", default=[], metavar="PERIODO=N",
                   help="candidatos a listar en un período en lugar de 2 x cuota; repetible, "
                        "p. ej. --candidatos-por-periodo 2009-2015=24")
    c = sub.add_parser("comparar")
    c.add_argument("--aleatoria", required=True)
    c.add_argument("--muestra-codificada", default="data/sample/sample_coded.csv")
    args = ap.parse_args()
    if args.cmd == "descargar":
        descargar(args.hasta or None, args.mailto, args.api_key, args.out)
    elif args.cmd == "afiliacion":
        afiliacion(universo(args.snapshot), args.out)
    elif args.cmd == "muestra":
        muestra(universo(args.snapshot), args.muestra_codificada, args.n, args.semilla, args.out,
                parse_candidatos(args.candidatos_por_periodo))
    else:
        comparar(args.aleatoria, args.muestra_codificada)


if __name__ == "__main__":
    sys.exit(main())

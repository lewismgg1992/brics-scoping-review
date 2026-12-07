> **Nota sobre los archivos.** Este registro se escribió durante el trabajo, con los nombres de los archivos de trabajo. En el repositorio, `muestra_aleatoria_n40_2026-11-24.csv` y su extensión (`muestra_aleatoria_n40_extension_2009-2015.csv`) quedan reunidos, con el cribado y la codificación, en `data/random_sample/random_sample_coded.csv` (92 candidatos, sin la columna de resúmenes). Los hashes SHA-256 citados abajo corresponden a los archivos de candidatos originales, antes del cribado. `robustez_afiliacion.py` está en `scripts/` y `afiliacion_por_periodo_2026-11-24.csv` en `data/snapshot_2026-11-24/affiliation_by_period.csv`.

# Muestra aleatoria n = 40 para el ejercicio de robustez (ronda 4, pedido 2)

Archivo: `muestra_aleatoria_n40_2026-11-24.csv` (UTF-8, 80 filas más el encabezado; SHA-256 d58e060d dfbe6ea5 861b6a9e 3b4b7ad9 ac84ddfa ebe87397 f352eda6 61679034). Las columnas de cribado y codificación están vacías.

## Descarga y universo

- La descarga de la mañana del 24/11/2026, con la que se calculó la afiliación por período, no se conservó: estaba en la memoria de una pestaña de Chrome que se cerró. Se repitió la misma consulta el 24/11/2026 a las 12:38 UTC (09:38 en Mendoza), con to_publication_date:2026-10-07 y la misma paginación por número de página.
- Resultado idéntico al de la mañana: 3.526 registros, 26 sin la sigla en el título, 42 duplicados y 3.458 trabajos depurados. El subcomando `afiliacion` sobre la nueva descarga reprodujo, fila por fila, `afiliacion_por_periodo_2026-11-24.csv`. Los dos análisis parten del mismo universo.
- Universo por período: 14 (2006-2008), 483 (2009-2015), 782 (2016-2020), 530 (2021-2023) y 1.649 (2024-2026). Tienen resumen 2.960 trabajos; la regla E1 marca 530.

## Universo elegible

Con resumen, sin marca E1 y fuera de los 110 codificados: 2.387 trabajos.

| Período | Elegibles | Cuota | Candidatos |
|---|---|---|---|
| 2006-2008 | 3 | 0 | 0 |
| 2009-2015 | 364 | 6 | 12 |
| 2016-2020 | 584 | 10 | 20 |
| 2021-2023 | 327 | 5 | 10 |
| 2024-2026 | 1.109 | 19 | 38 |
| Total | 2.387 | 40 | 80 |

Las cuotas son proporcionales al universo elegible (método del mayor resto, como define el script). 2006-2008 recibe cuota 0 porque sus 3 trabajos elegibles equivalen a 0,05 de la cuota.

## Los 110 trabajos codificados

- El script encontró 104 de los 110 en el universo y los excluyó. Ninguno de los 104 tiene marca E1; 10 no tienen resumen.
- Seis identificadores no aparecen en la descarga del 24/11/2026:
  - W99317892. OpenAlex lo redirige ahora a W4239526852 ("University Expansion in a Changing Global Economy: Triumph of the BRICs?"), que sí está en el universo con ese otro identificador.
  - W4402939462. OpenAlex lo redirige ahora a W4401062493 ("Enhancing BRICS Scientific and Educational Potential as a Prerequisite for Knowledge-Based Development and Digital Leadership"), que sí está en el universo con ese otro identificador.
  - W2037893864 ("The BRICS Fallacy"), W2110104098, W2950387673 y W4391723418. Existen en OpenAlex, pero la consulta ya no los devuelve: OpenAlex cambió su clasificación o sus metadatos desde octubre. Dos de ellos (W2110104098 y W2950387673) tienen hoy como campo principal Medicina (27), que el filtro de la consulta excluye.
- Como el script excluye por identificador, W4239526852 y W4401062493 quedaron dentro del universo elegible aunque son trabajos ya codificados. Ninguno de los dos está entre los 80 candidatos. Si en algún momento hicieran falta más candidatos que estos 80, habría que tratarlos como ya codificados.
- Ningún título de los 80 candidatos coincide con el de un trabajo codificado.

## Comando y semilla

Semilla: 20261124. Comando equivalente:

```
python scripts/robustez_afiliacion.py muestra --snapshot data/raw/openalex_2026-11-24.jsonl \
    --muestra-codificada data/sample/sample_coded.csv --n 40 --semilla 20261124
```

Se ejecutó en Chrome, con Pyodide 0.26.4 en una pestaña de api.openalex.org: la descarga se escribió como JSONL en el sistema de archivos de Pyodide y se llamó a `R.universo('snap.jsonl')` y luego a `R.muestra(U, 'data/sample/sample_coded.csv', 40, 20261124, 'salidas')`. El script es la versión de `robustez_afiliacion.py`, sin cambios.

## Columnas agregadas

`doi`, `fuente`, `oa_is_oa`, `oa_url` y `paises_autores` se obtuvieron el mismo día con una consulta a OpenAlex por identificador (filter=openalex:..., select=id,doi,primary_location,open_access,authorships). Las cinco columnas van al final, después de las del script, y no cambian el orden de las filas ni las cuotas.

- `fuente`: primary_location.source.display_name, con host_organization_name (editorial) entre paréntesis cuando no forma parte del nombre.
- `paises_autores`: códigos ISO separados por punto y coma, con la misma función `countries()` del script.
- Cobertura: 69 de 80 tienen DOI; 53 son de acceso abierto y tienen oa_url. A 4 les falta la fuente (W2522579885, W2268386085, W4404415724, W7169003368) y a 29 los países.
- Dentro de las cuotas (los primeros candidatos de cada período), el acceso abierto llega a 0 de 6 en 2009-2015, 7 de 10 en 2016-2020, 3 de 5 en 2021-2023 y 17 de 19 en 2024-2026.

## Diferencias con el procedimiento descrito en el script

1. La descarga se repitió en lugar de reutilizar la de la mañana (ver arriba). Los totales y la tabla de afiliación coinciden exactamente.
2. Para el subcomando `muestra` se pasó un `sample_coded.csv` reducido a la columna `openalex_id` con los mismos 110 identificadores, porque es la única columna que lee esa función. El resultado es el mismo.
3. Las columnas del apartado anterior se agregaron con código aparte, fuera del script.
4. El universo elegible no se cambió.

## Composición de los candidatos

- Idioma: 75 en inglés, 3 en portugués, 2 en español.
- Tipo: 72 artículos, 6 capítulos, 2 libros.
- Años: 2012 a 2026; 38 de los 80 son de 2024-2026.
- Advertencia para el cribado: varios candidatos parecen estudios económicos o econométricos que la regla E1 no detectó porque su título tiene un término político (por ejemplo, W7211904473, con "Geopolitical" en el título). Corresponde aplicar E1 por lectura, como en el artículo.

## Extensión de 2009-2015 (24/11/2026)

Motivo: se agotaron los 12 candidatos de 2009-2015 con 5 trabajos incluidos, y la cuota del período es 6.

**Cambio en el script.** `muestra()` admite ahora el parámetro opcional `--candidatos-por-periodo PERIODO=N`, que se puede repetir. No cambian el universo elegible, la semilla ni la mezcla. El pool de cada período se ordena por identificador y se mezcla entero con `random.Random(20261124).shuffle`, en el orden de PERIODS. El parámetro solo decide cuántos candidatos se toman de esa lista ya mezclada, así que el estado del generador al pasar de un período al siguiente no depende de él.

**Verificación previa con datos sintéticos.** La versión anterior y la nueva del script, sin el parámetro, producen archivos idénticos. Con el parámetro, todas las filas de la versión anterior se conservan con el mismo período, orden e identificador.

**Descarga.** Se repitió el 24/11/2026 a las 14:09 UTC (11:09 en Mendoza), con la misma consulta y paginación. Resultado: 3.526 registros, 26 sin la sigla en el título, 42 duplicados y 3.458 trabajos depurados. Universo elegible: 2.387. Cuotas: 0, 6, 10, 5 y 19. Todo coincide con la corrida anterior.

**Comando equivalente.**

```
python scripts/robustez_afiliacion.py muestra --snapshot data/raw/openalex_2026-11-24.jsonl \
    --muestra-codificada data/sample/sample_coded.csv --n 40 --semilla 20261124 \
    --candidatos-por-periodo 2009-2015=24
```

**Verificación sobre los datos reales.**

- Los órdenes 1 a 12 de 2009-2015 coinciden exactamente, en orden, con `muestra_aleatoria_n40_2026-11-24.csv` (W2522579885 … W2510018941).
- Los candidatos de los demás períodos también coinciden, uno por uno, con período, orden e identificador (hash SHA-256 de la lista: f8165e6f374e91fb…, igual en ambas corridas).
- Los candidatos nuevos de 2009-2015 son, en orden, del 13 al 24: W161415973, W3139918650, W4396604311, W2239587352, W1594797468, W1510095805, W4414118842, W2484862985, W2006583115, W1548040046, W2179090676 y W2100931411.

**Trabajos ya codificados con otro identificador.** W4239526852 y W4401062493 no aparecen entre los candidatos 1 a 24 de 2009-2015, así que no hizo falta anotarlos.

**Archivo.** `muestra_aleatoria_n40_extension_2009-2015.csv`: 12 filas, los órdenes 13 a 24 (SHA-256: 3b24ac3f 81613ffe 14255e81 b16138b4 bab1e4a4 a6fd1c1c d4a64e8e c47ab871).

**Versión del script.** `robustez_afiliacion.py`, SHA-256 5abd665f…; la anterior era dc3b5b0a….

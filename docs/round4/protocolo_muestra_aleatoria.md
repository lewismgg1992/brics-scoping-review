# Protocolo del ejercicio de robustez con muestra aleatoria (ronda 4, pedido 2)

Versión 5, 24/11/2026. Decisiones del autor: no se hace doble codificación; se suma la variable de mecanismos institucionales; regla de lectura de E1 confirmada (sección 5.1); se registra si cada trabajo define al BRICS y, cuando corresponde, cómo define el concepto que le aplica (sección 5.2). Cambios de la versión 5: criterio de mecanismos precisado y columna `mecanismo_alcance` (sección 5.2); I4 excluye revistas secuestradas (sección 5.1); etiquetas alineadas con `sample_coded.csv`.

## 1. Objetivo

El revisor externo pidió comprobar si los rasgos de los trabajos más citados también aparecen en trabajos menos citados. La comparación se hace en tres resultados:

- el predominio del enfoque de agendas;
- la proporción de trabajos sin procedimiento metodológico explícito;
- la escasa conceptualización del BRICS como institución.

Para eso se criban y codifican 40 trabajos de una muestra aleatoria del universo elegible, con las mismas categorías y reglas que los 110 del artículo. Después se comparan con los 90 trabajos de los estratos por período.

Materiales:

- `claude/muestra_aleatoria_n40_2026-11-24.csv`: 80 candidatos ordenados, el doble de la cuota.
- `claude/muestra_aleatoria_n40_extension_2009-2015.csv`: candidatos 13 a 24 de 2009-2015.
- `claude/muestra_aleatoria_n40_cribado_tr.csv`: los 92 candidatos con el cribado provisional por título y resumen.
- `claude/muestra_aleatoria_n40_codificacion.csv`: archivo de trabajo. Parte del anterior y suma el cribado con texto completo, la codificación, los mecanismos y las definiciones.
- `claude/muestra_aleatoria_n40_notas.md`: cómo se obtuvo la muestra.
- `claude/robustez_afiliacion.py`: subcomando `comparar`.
- El libro de códigos del repositorio (`codebook/codebook.md`), resumido en la sección 5.

## 2. Roles

- **Autor.** Consigue los textos completos, en el orden fijado, y los pasa a Claude por tandas. Revisa todos los códigos, decide los marcados como dudosos y cierra la base antes de la comparación.
- **Claude.** Criba y codifica cada texto según este protocolo. Registra el pasaje que respalda cada decisión. Señala las dudas sin resolverlas por su cuenta. Corre la comparación cuando el autor cierra la base.

En el artículo, el autor codificó los 110 trabajos. Aquí la primera codificación la hace otro codificador, así que una diferencia entre las muestras podría deberse al codificador y no a la literatura. Para reducir ese riesgo, el autor revisa todos los códigos contra el texto, como hizo con los 110, y cada decisión queda respaldada por un pasaje registrado. No se hace doble codificación independiente: el texto del artículo debe decirlo al informar el ejercicio.

## 3. Orden de trabajo y reemplazos

1. Se trabaja por período y, dentro de cada período, en el orden de la columna `orden`.
2. Se toman los candidatos en orden hasta completar la cuota del período: 6 en 2009-2015, 10 en 2016-2020, 5 en 2021-2023 y 19 en 2024-2026.
3. Un candidato excluido en el cribado o sin texto completo accesible (E6) se reemplaza por el siguiente del mismo período. Nunca se elige un reemplazo a mano ni se salta un candidato por conveniencia.
4. Si se agotan los candidatos de un período, se pide a Claude que extienda la lista con `--candidatos-por-periodo PERIODO=N`. El orden aleatorio está fijado por la semilla 20261124, así que los candidatos anteriores no cambian. Se usó el 24/11/2026 para 2009-2015 (órdenes 13 a 24 en `claude/muestra_aleatoria_n40_extension_2009-2015.csv`).
5. Si un candidato resulta ser un trabajo ya codificado con otro identificador, se excluye como duplicado y se reemplaza. Pasa, por ejemplo, con W4239526852 y W4401062493, que son fusiones en OpenAlex de dos trabajos de la muestra. También se trata como duplicado un capítulo de un libro que ya está en la muestra codificada (caso 2009-2015 n.º 3, capítulo del libro de Carnoy et al., 2013).

## 4. Obtención y entrega de los textos

- **Fuentes, por orden de preferencia:** `oa_url`, el DOI, el acceso institucional, el repositorio de la editorial o del autor y, por último, la consulta directa al autor del trabajo. En la columna `observaciones` se registra de dónde salió el texto.
- **Plazo para E6.** Si en 3 días de búsqueda no se consigue el texto completo, el candidato se excluye por E6 y se reemplaza. Por el plazo de la revista, el autor puede aplicar E6 antes; se anota en `observaciones`.
- **Idioma de la copia.** Si solo se consigue una copia traducida de una obra publicada en un idioma admitido, se registra E6 y no I3 (caso 2009-2015 n.º 15).
- **Nombre de archivo:** `<periodo>_<orden>_<openalex_id>.pdf`; por ejemplo, `2009-2015_01_W2522579885.pdf`.
- **Entrega:** tandas de hasta 10 archivos, adjuntados en el chat del proyecto, cada una con un mensaje que indique período y números de orden. Claude devuelve, por tanda, el CSV actualizado y una lista de dudas.

## 5. Cribado y codificación

### 5.1 Cribado

Se aplica primero sobre el título y el resumen, como en el artículo, y se confirma con el texto completo. El resultado provisional va en `cribado_titulo_resumen`; el definitivo, en `cribado_resultado`, con el valor `incluido` o `excluido` (el subcomando `comparar` solo cuenta los `incluido` de esa columna). Si es `excluido`, el código del criterio va en `criterio_exclusion`.

Criterios de inclusión (deben cumplirse los cuatro):

- **I1.** El trabajo estudia al BRICS como grupo: su origen, funcionamiento, agendas, instituciones, relación con terceros o definición.
- **I2.** Publicado entre 2001 y 2026.
- **I3.** Escrito en inglés, español o portugués. Se juzga por el idioma del texto completo, no por el del resumen ni por el metadato de OpenAlex.
- **I4.** Artículo, libro, capítulo o revisión. Se juzga por el documento, no por el tipo que asigna OpenAlex (caso 2009-2015 n.º 2: discussion paper de Oxfam India tipificado como artículo). Se excluye también un artículo publicado en una revista secuestrada, es decir, con un ISSN que pertenece a una revista de otro campo (caso 2024-2026 n.º 18, publicado con el ISSN de la revista de cine *Cineforum*; decisión del autor del 24/11/2026). El autor revisó uno por uno los 110 trabajos del artículo, así que la regla no introduce una diferencia de criterio entre las dos muestras.

Criterios de exclusión:

- **E1.** Usa a los países del BRICS solo como muestra estadística. Se aplica por lectura aunque la regla automática no haya marcado el trabajo, como en el artículo. Ejemplo: W7211904473, que estima la huella ecológica de diez países y tiene "Geopolitical" en el título.
  **Regla de lectura (confirmada por el autor el 24/11/2026).** Se excluyen por E1 los trabajos que estiman o contrastan relaciones con los países del BRICS como muestra (econometría, encuestas con hipótesis, índices comparados) o que usan la sigla solo para delimitar mercados. Se incluyen las comparaciones descriptivas entre los países miembros aunque no analicen al grupo; se codifican como `set_of_countries` o `acronym`. La regla sigue la práctica del artículo, donde 34 de los 110 trabajos tratan al BRICS como conjunto de países y 5 como categoría económica. El texto del artículo debe enunciarla al describir el ejercicio.
- **E2.** Es una nota de prensa, una columna de opinión o una entrada de blog.
- **E3.** Es un informe de un banco, un banco central o una consultora.
- **E4.** Estudia un solo país miembro sin referirse al grupo, o se refiere al BRICS solo como contexto (caso 2024-2026 n.º 20, centrado en la Organización de Cooperación de Shanghái).
- **E5.** Es un resumen de congreso, una reseña o un editorial.
- **E6.** No se pudo acceder al texto completo (ver sección 4).

Dos casos tienen regla propia. Si la sigla designa otra cosa, el trabajo se excluye por I1. Si es un duplicado de un trabajo ya codificado, va como `duplicado` en `criterio_exclusion`.

### 5.2 Codificación de los incluidos

Se usan las mismas categorías del libro de códigos, con sus mismos valores, para que la comparación sea directa. Las etiquetas del archivo de trabajo ya están alineadas con los valores exactos de `sample_coded.csv`, y cada actualización del CSV lo verifica.

| Columna | Valores | Regla |
|---|---|---|
| `enfoque` | `economic`, `diplomatic`, `agenda`, `theoretical` | Un enfoque principal, definido por la pregunta principal del trabajo. |
| `tema_area` | las diez áreas del libro de códigos | Un área por trabajo. |
| `tema_codigo_abierto` | texto breve en español | El asunto sobre el que el trabajo formula su pregunta. |
| `metodologia` | las nueve categorías del libro de códigos | Se codifica lo que el trabajo hace, no lo que declara. `qualitative_no_explicit_procedure` cuando no indica cómo seleccionó ni cómo trató sus fuentes. |
| `conceptualizacion` | las nueve categorías del libro de códigos | Solo a partir de un término o una caracterización explícita. Si el trabajo usa varios, se codifica el que emplea para definir al grupo. |
| `termino_textual` | cita literal breve y página | El pasaje que respalda la conceptualización. |
| `codificado_desde` | `texto completo` | En esta muestra todo se codifica desde el texto completo. |
| `observaciones` | texto | Fuente del texto, dudas y justificación de los casos límite. |

Claude agrega columnas al final del CSV: `duda`, con valor `sí` o `no`, y `dimension_dudosa`, que indica la dimensión o el criterio en discusión; los casos con `duda = sí` los decide el autor. También agrega las columnas de mecanismos y de definiciones que se describen a continuación.

**Mecanismos.** La columna `pregunta_por_mecanismos`, con valor `sí` o `no`, registra si el trabajo vincula rasgos del BRICS con la cooperación entre sus miembros, aunque no lo llame institución. Las categorías son los tres elementos institucionales definidos en la sección 5.2 del artículo (Author, 2022): espacios de deliberación, sistema de información y sistema de incentivos.

*Criterio (precisado por el autor el 24/11/2026, a partir del caso Zotova, 2021-2023 n.º 2).* Se codifica `sí` cuando el trabajo atribuye un efecto identificable a un espacio de deliberación, un flujo de información o un incentivo o regla del BRICS. El efecto puede ser sobre la coordinación de posiciones, el ajuste de políticas nacionales, la permanencia de los miembros en el grupo o la capacidad de sus instituciones. Basta con que la atribución esté afirmada, sea propia o tomada de otros autores, aunque el trabajo no la examine con evidencia. Se codifica `no` en tres casos:

- el trabajo describe cumbres, grupos de trabajo, el Nuevo Banco de Desarrollo o sus reglas sin vincularlos con un efecto;
- propone un mecanismo que todavía no existe;
- califica al BRICS de plataforma o foro en términos generales, sin indicar qué produce ese espacio.

*Alcance.* Como el criterio admite atribuciones sin examen, la columna `mecanismo_alcance` registra la diferencia. Su valor es `analizado` cuando el trabajo desarrolla cómo opera el mecanismo, con evidencia o con un argumento propio. Es `afirmado` cuando la atribución se enuncia sin ese desarrollo. El texto del artículo y el memo deben informar las dos cifras. La proporción de `sí` mide cuántos trabajos atribuyen efectos a los mecanismos; la de `analizado` mide cuántos los estudian.

*Valores intermedios (agregados el 25/11/2026, durante la revisión de los 71 trabajos de actor colectivo de los 110).* Algunos trabajos quedan a mitad de camino:

- `pregunta_por_mecanismos = parcial`, con `mecanismo_alcance = mencionado`: el trabajo nombra un espacio de deliberación (cumbres, reuniones ministeriales, foros) como instancia de coordinación entre los miembros, pero no desarrolla qué produce ni le atribuye un efecto identificable. Se distingue de la tercera causa de `no` porque el espacio se presenta como lugar de coordinación y no como plataforma en términos generales. Casos de referencia: Gavrilenko y Shenshin (2024), Flemes (2010), Turzi (2011) y Silva Parada (2013).
- `definicion_explicita = sí (enunciativa)`: el trabajo enuncia o delimita qué es el BRICS, o toma una definición de otro autor, sin desarrollarla. Casos de referencia: Stein (2008), Gavrilenko y Shenshin (2024) y Turzi (2011). La delimitación negativa se codifica `sí`, como acordó el autor en el caso Panova (2021).

*Regla de cómputo.* En las proporciones principales, `parcial` cuenta como `no` y `sí (enunciativa)` cuenta como `sí`, porque el trabajo efectivamente enuncia una definición. Ambos valores se informan además por separado, y la misma regla se aplica a la muestra aleatoria y a los 110 para que la comparación sea simétrica.

Cuando el valor es `sí`, se agrega en `mecanismo_tipo` cuál de los tres elementos interviene (`espacios`, `informacion` o `incentivos`, separados por punto y coma si son varios) y en `mecanismo_pasaje` una cita breve con su página. Sirve para la respuesta al pedido 1, porque mide los mecanismos y no la etiqueta. Desde el 25/11/2026 la variable está codificada también en los 71 trabajos de los 110 que tratan al BRICS como actor colectivo (`muestra110_definiciones_mecanismos.csv`), con revisión del autor caso por caso, de modo que puede compararse.

**Definiciones (agregado el 24/11/2026 a pedido del autor).** Distinguen entre nombrar al BRICS con una etiqueta y definirlo. Cuatro columnas:

- `definicion_explicita` (`sí`/`no`): `sí` cuando el trabajo enuncia qué es el BRICS con rasgos que delimitan la categoría (por ejemplo, "an informal institution without a secretariat whose members coordinate through annual summits"). Incluye la delimitación negativa, cuando el trabajo dice qué no es el BRICS y por qué rasgos (sin tratado constitutivo, secretaría ni personalidad jurídica). Una etiqueta sola ("the BRICS grouping", "a club") o una enumeración de los miembros se codifica `no`.
- `definicion_textual`: la definición, con cita breve y página. Si es `no`, se anotan las etiquetas que usa el trabajo y, si las hay, caracterizaciones tomadas de otros (entrevistados, declaraciones oficiales), indicando que no son del autor.
- `define_el_concepto` (`sí`/`no`): si el trabajo explica qué entiende por la categoría que aplica al BRICS (institución, club, coalición, foro, organización, régimen, etc.), sea con una definición propia o citando a un autor.
- `definicion_del_concepto`: esa definición, con cita breve, página y el autor en que se apoya (por ejemplo, North 1990 o Keohane 1989), o "propia".

Las cuatro columnas se codificaron también en los 71 trabajos de actor colectivo de los 110, con los mismos valores, y pueden compararse. Sirven para la respuesta al pedido 1, porque permiten mostrar si la literatura que llama institución, club o grupo al BRICS fundamenta esa etiqueta o solo la enuncia.

## 6. Control de calidad

1. **Por tanda.** Claude informa cuántos candidatos se incluyeron, cuántos se excluyeron y por qué criterio, y cuáles quedaron con duda.
2. **Revisión del autor.** El autor revisa todos los códigos. Cada corrección se anota en `observaciones` con el prefijo "corregido:", para poder contar las correcciones como se hizo con los 110 (79 confirmados y 31 corregidos).
3. **Cierre de la base.** No se mira la comparación con los más citados hasta que los 40 trabajos estén codificados y revisados.

## 7. Plan de análisis fijado de antemano

Se compara con los 90 trabajos de los estratos por período, sin los estratos por idioma:

- **Enfoque:** proporción de `agenda` en el total y por período.
- **Metodología:** proporción de `qualitative_no_explicit_procedure` en el total y por período.
- **Conceptualización:** proporción de `institution` entre los trabajos que tratan al BRICS como actor colectivo, y proporción de `group`.
- **Mecanismos institucionales:** proporción de `pregunta_por_mecanismos = sí` y, dentro de ella, de `mecanismo_alcance = analizado`, entre los trabajos que tratan al BRICS como actor colectivo, comparada con los 71 de los 110 (ver 5.2), y distribución de `mecanismo_tipo`.
- **Definiciones:** proporción de trabajos con `definicion_explicita = sí` y, entre ellos, con `define_el_concepto = sí`, entre los trabajos de actor colectivo, comparada con los 71 de los 110, y por categoría de conceptualización.

La muestra aleatoria pesa más en 2024-2026 que los 90 más citados, que tienen 20 trabajos por período. Por eso cada proporción comparable se informa de dos maneras:

- dentro de cada período, solo de forma descriptiva, porque los grupos son pequeños;
- en el total, con los 90 más citados reponderados según el peso de cada período en el universo elegible.

Para cada proporción se informa el intervalo de Wilson al 95 % y la prueba exacta de Fisher. Con 40 trabajos, la prueba solo detecta diferencias grandes. El texto lo dirá así y no presentará un resultado no significativo como prueba de igualdad.

**Regla de lectura, fijada antes de ver los datos.** El resultado del artículo se considera consistente con la muestra aleatoria si la proporción reponderada de los más citados cae dentro del intervalo de Wilson de la muestra aleatoria. Si cae fuera, el artículo limita esa afirmación a los trabajos más citados y la diferencia se informa como resultado.

## 8. Cómo entra en el artículo

- **3.1 y 3.3:** un párrafo describe el ejercicio, incluida la regla de lectura de E1. Se presenta como un control de las conclusiones sobre enfoques y metodologías y no reemplaza a la muestra principal.
- **4.2:** una o dos oraciones con el resultado y una tabla en el anexo.
- **Memo:** la respuesta al pedido 2 informa el ejercicio y su resultado; la respuesta al pedido 1 puede usar los mecanismos, con su alcance, y las definiciones.
- **Repositorio:** se suben la muestra aleatoria codificada y la comparación.

## 9. Calendario (plazo de la revista: alrededor del 4/12/2026)

| Fecha | Tarea |
|---|---|
| 24/11 | Cribado y codificación de los cuatro períodos: 40 trabajos codificados. Dudas resueltas por el autor el mismo día; base lista para su revisión final. |
| 25-30/11 | Revisión del autor y cierre de la base. |
| 1-2/12 | Comparación, tabla del anexo y redacción en el artículo y el memo. |

Si el calendario no alcanza, la alternativa ya prevista por el revisor es condicionar las afirmaciones a los trabajos más citados. En ese caso, el memo puede informar el ejercicio como en curso.

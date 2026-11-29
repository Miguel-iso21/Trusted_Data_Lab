# Relatoría E3 · Observatorio veterinario de Colima

Equipo: José Miguel Castellanos (Data Engineer) · Leonardo Rodríguez García (Data Statistician)  
Periodo: 24 al 28 de noviembre de 2026

---

## 1. Qué nos propusimos

- Aplicar en producción la combinación ganadora del experimento factorial E2 (**Parquet + validación vectorizada**) sobre todo el pipeline (`pipeline/limpieza.py` y `pipeline/oro.py`), midiendo cuantitativamente la mejora antes vs. después en tiempo de ejecución, memoria RAM, tamaño en disco y reducción de errores de esquema.
- Publicar el dataset curado de la Capa Oro en un paquete autocontenido bajo licencia abierta **CC BY 4.0** (`data/publicacion/`) acompañado de su ficha técnica estandarizada (*Datasheet for Datasets*) en `docs/E3/datasheet.md`.

---

## 2. Qué hicimos

Trabajamos ambos integrantes en pareja; cada bloque coincide con nuestros registros individuales de tiempo (`calidad/tiempo-*.csv`):

| Fecha | Qué | Quién | Horas |
|---|---|---|---|
| 26-nov 18:00–20:00 | Experimento factorial E2 por ruta de ingeniería y corrección de fórmula `statsmodels`/Breusch-Pagan | Ambos, en pareja | 2.00 |
| 27-nov 09:00–11:00 | Integración real de la API de DENUE con `DENUE_TOKEN` (638 establecimientos) y corrección de SCIAN `812990` | Ambos, en pareja | 2.00 |
| 28-nov 20:00–21:30 | Optimización del pipeline: escritura/lectura Parquet Snappy en Plata y Oro, y vectorización de `validar_denue()` | Ambos, en pareja | 1.50 |
| 28-nov 21:30–22:30 | Benchmark reproducible Antes vs. Después (`laboratorio/optimizacion.py`) midiendo tiempo, RAM (`tracemalloc`), disco y errores de esquema | Ambos, en pareja | 1.00 |
| 28-nov 22:30–23:15 | Publicación de dataset curado (`pipeline/publicar.py`), licencia CC BY 4.0, `docs/E3/datasheet.md`, ficha E3 y esta relatoría | Ambos, en pareja | 0.75 |
| | **Total de la etapa E3 (26 al 28 de noviembre)** | | **7.25 h por persona** |

---

## 3. Qué decidimos y por qué

1. **Vectorizar `validar_denue()` y migrar Capa Plata/Oro a Parquet conservando respaldo CSV.**  
   *Decisión:* Reemplazamos el ciclo `iterrows()` de `validar_denue()` por máscaras booleanas vectorizadas de pandas y configuramos `pipeline/oro.py` para leer prioritariamente `.parquet` (Snappy), manteniendo la exportación `.csv` para compatibilidad con lectores simples.  
   *Alternativa descartada:* Eliminar por completo los archivos `.csv`. Se descartó porque pruebas existentes, scripts auxiliares y usuarios no técnicos esperan poder abrir CSVs directamente en Excel o pandas sin PyArrow.

2. **Publicar un paquete específico en `data/publicacion/` con licencia CC BY 4.0.**  
   *Decisión:* Creamos `pipeline/publicar.py` para consolidar en `data/publicacion/` las series mensuales unificadas (INEGI BISE + Banxico FIX), el directorio DENUE curado (CSV, Parquet, GeoJSON), el resumen municipal, el diccionario y el archivo `LICENSE`.  
   *Alternativa descartada:* Dejar que terceros descarguen archivos sueltos de `data/oro/`. Se descartó porque un tercero necesita un punto de entrada único, con las dos series temporales ya unidas por mes y la licencia explícita en la misma carpeta.

---

## 4. Qué salió mal y cómo lo corregimos

- **Incompatibilidad inicial en pruebas por dependencias faltantes en el entorno local:** Al correr `pytest` al inicio de E3, `tests/test_experimento.py` falló en colección porque `statsmodels` y `pandera` no estaban instalados en el Python local. *Corrección:* Se instalaron `pandera` y `statsmodels` mediante wheels precompilados y se verificó la ejecución completa de toda la suite.
- **Referencia desactualizada de SCIAN en documentación ética:** Al auditar los archivos antes de publicar el datasheet, detectamos que [`docs/etica-datos.md`](etica-datos.md) aún citaba el código `812110` (salones de belleza para personas) en lugar de `812990` (filtrado por nombre) corregido el 27 de noviembre. *Corrección:* Se actualizó la tabla en `docs/etica-datos.md` para mantener consistencia total con `extractores/denue.py` y `docs/E3/datasheet.md`.
- *(Nota sobre defectos de E2 tardío registrados el 26-nov en `calidad/defectos-jose-miguel-castellanos.csv`: defectos #3 `statsmodels/patsy` con factor `C` y #4 Levene degenerado con 2 réplicas, ambos resueltos en `laboratorio/experimento.py`.)*

---

## 5. Qué aprendimos

### Ingeniería de Datos
Comprobamos en producción que eliminar `iterrows()` y pasar de CSV a Parquet no solo acelera el procesamiento (**−86.4 % en tiempo** en escala real y **−96.3 %** a escala 20×), sino que **elimina errores silenciosos de esquema**. Al releer Capa Plata desde CSV sin especificar `dtype`, pandas convertía códigos como `codigo_actividad` o `id_denue` a enteros, rompiendo comparaciones contra cadenas; con Parquet, los tipos viajan incrustados en el archivo y el error de esquema cae a cero, además de reducir el pico de memoria RAM en **76.9 %** y el espacio en disco en **85.1 %**.

### Análisis Estadístico
Aprendimos cómo el diseño experimental previo (E2) guía decisiones reales de ingeniería en E3: sin haber demostrado primero con un ANOVA y una corrida de confirmación que **Parquet + Pandera** superaba significativamente a CSV sin sacrificar clasificación, la optimización habría sido una suposición. Ahora el cambio está respaldado tanto por inferencia estadística previa como por un benchmark reproducible sobre los datos completos del observatorio.

### Calidad en los Sistemas de Información
Aprendimos que publicar un dataset útil para terceros exige mucho más que subir un CSV: requiere una ficha técnica estandarizada (*Datasheet for Datasets*) que advierta honestamente qué **no** debe hacerse con los datos (por ejemplo, no inferir economía informal a partir del DENUE ni usar el índice nacional como cifra estatal exacta), además de una licencia abierta explícita (`CC BY 4.0`) y pruebas automatizadas que verifiquen cada artefacto publicado.

---

## 6. Evidencias

- **Optimización medida:** [`laboratorio/optimizacion.py`](../laboratorio/optimizacion.py), [`comparativa_antes_despues.csv`](../laboratorio/salidas/optimizacion/comparativa_antes_despues.csv), [`resumen_optimizacion.json`](../laboratorio/salidas/optimizacion/resumen_optimizacion.json), [`optimizacion_antes_despues.png`](../laboratorio/salidas/optimizacion/optimizacion_antes_despues.png)
- **Pipeline optimizado:** [`pipeline/limpieza.py`](../pipeline/limpieza.py), [`pipeline/oro.py`](../pipeline/oro.py), [`pipeline/run.py`](../pipeline/run.py)
- **Dataset publicado y ficha técnica:** [`pipeline/publicar.py`](../pipeline/publicar.py), [`data/publicacion/`](../data/publicacion/), [`docs/E3/datasheet.md`](E3/datasheet.md)
- **Pruebas automáticas:** [`tests/test_e3.py`](../tests/test_e3.py)

---

## Uso de IA generativa

Declaramos el uso de asistentes de programación basados en LLM (**Antigravity**) para implementar la vectorización de `validar_denue()`, el script de medición `laboratorio/optimizacion.py`, el empaquetador `pipeline/publicar.py`, las pruebas `tests/test_e3.py` y los borradores de `docs/E3/datasheet.md`, `docs/E3/ENTREGA.md` y esta relatoría. Todas las mediciones provienen de la ejecución real sobre los datos del repositorio y fueron revisadas y validadas por el equipo.

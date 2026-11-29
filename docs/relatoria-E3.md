# Relatoría E3 · Observatorio veterinario de Colima

Equipo: José Miguel Castellanos (Data Engineer) · Leonardo Rodríguez García (Data Statistician)  
Periodo: 24 al 29 de noviembre de 2026

---

## 1. Qué nos propusimos

- **Ingeniería de Datos:** Aplicar en producción la combinación ganadora del experimento E2 (**Parquet Snappy + validación vectorizada**), medir la mejora cuantitativa antes vs. después y publicar el dataset curado bajo licencia **CC BY 4.0** con su ficha técnica (*Datasheet for Datasets*).
- **Análisis Estadístico:** Construir la matriz multivariada por AGEB urbana ($\ge 5$ variables), verificar normalidad multivariada (Mardia + Q-Q Mahalanobis), reducir dimensiones con **PCA**, contrastar las tres zonas urbanas con **MANOVA** y publicar el mapa de perfiles en el tablero.
- **Calidad en SI:** Cerrar todos los hallazgos críticos de auditoría, autoevaluar nuestro proceso frente a **MoProSoft y CMMI**, elaborar la **retrospectiva PSP (E0–E3)**, redactar el ensayo de **DataOps/Observabilidad** y solicitar el **Sello TDL** con métricas reales.

---

## 2. Qué hicimos

Trabajamos ambos integrantes en pareja; cada bloque coincide con nuestros registros individuales de tiempo (`calidad/tiempo-*.csv`):

| Fecha | Qué | Quién | Horas |
|---|---|---|---|
| 26-nov 18:00–20:00 | Experimento factorial E2 por ruta de ingeniería y corrección de fórmula `statsmodels`/Breusch-Pagan | Ambos, en pareja | 2.00 |
| 27-nov 09:00–11:00 | Integración real de la API de DENUE con `DENUE_TOKEN` (638 establecimientos) y corrección de SCIAN `812990` | Ambos, en pareja | 2.00 |
| 28-nov 20:00–21:30 | Optimización del pipeline: escritura/lectura Parquet Snappy en Plata y Oro, y vectorización de `validar_denue()` | Ambos, en pareja | 1.50 |
| 28-nov 21:30–22:30 | Benchmark reproducible Antes vs. Después (`laboratorio/optimizacion.py`) midiendo tiempo, RAM, disco y errores de esquema | Ambos, en pareja | 1.00 |
| 28-nov 22:30–23:15 | Publicación de dataset curado (`pipeline/publicar.py`), licencia CC BY 4.0, `docs/E3/datasheet.md`, ficha E3 y relatoría inicial | Ambos, en pareja | 0.75 |
| 29-nov 00:00–01:15 | Análisis multivariado (`laboratorio/multivariado.py`: Mardia, Mahalanobis, PCA, MANOVA + permutación) y pestaña **Mapa PCA** en `tablero/app.py` | Ambos, en pareja | 1.25 |
| 29-nov 01:15–02:30 | Cierre de auditoría, autoevaluación MoProSoft/CMMI, retrospectiva PSP, ensayo DataOps/Observabilidad, solicitud Sello TDL y actualización de `ENTREGA.md` | Ambos, en pareja | 1.25 |
| | **Total de la etapa E3 (26 al 29 de noviembre)** | | **9.75 h por persona** |

---

## 3. Qué decidimos y por qué

1. **Vectorizar `validar_denue()` y migrar Capa Plata/Oro a Parquet conservando respaldo CSV.**  
   *Decisión:* Reemplazamos el ciclo `iterrows()` por máscaras vectorizadas de pandas y configuramos `pipeline/oro.py` para leer prioritariamente `.parquet` (Snappy), conservando `.csv` para compatibilidad.  
   *Alternativa descartada:* Eliminar los `.csv` por completo, lo que dificultaría la inspección directa en Excel por usuarios no técnicos.

2. **Construir las 6 variables multivariadas directamente sobre los 240 AGEBs urbanos reales del DENUE (Capa Oro) y respaldar el MANOVA con permutaciones.**  
   *Decisión:* En lugar de mezclar fuentes externas incompletas, calculamos 6 variables continuas e independientes por AGEB (veterinarias, tiendas, `% micro`, tamaño promedio de personal, distancia Haversine a la veterinaria más cercana y antigüedad media) y, al rechazar Mardia normalidad multivariada (Puerta 3), priorizamos la **Traza de Pillai** respaldada por **500 permutaciones** ($p_{\text{perm}} = 0.002$).  
   *Alternativa descartada:* Usar solo el resumen municipal de 10 filas (insuficiente poder estadístico para MANOVA de 3 grupos y 6 variables) o ignorar la violación de normalidad.

3. **Publicar un paquete autocontenido en `data/publicacion/` con licencia CC BY 4.0.**  
   *Decisión:* Creamos `pipeline/publicar.py` para ofrecer un punto de entrada único con series mensuales ya integradas, directorio DENUE curado, diccionario y `LICENSE`.

---

## 4. Qué salió mal y cómo lo corregimos

- **Defecto #5 (`datos`, 29-nov, 10 min, `calidad/defectos-jose-miguel-castellanos.csv`):** En la primera corrida de `laboratorio/multivariado.py`, `total_pet_shops` filtraba el código `465312` en lugar de `categoria_servicio`, produciendo varianza 0 y haciendo fallar `np.linalg.eigh()`. *Corrección:* Se filtró sobre la categoría normalizada de Capa Oro (`Pet Shop`, `Clínica Veterinaria`, `Estética`) y se agregó prueba unitaria en `tests/test_e3.py`.
- **Incompatibilidad de `ruff` y prueba lenta en CI (28-nov):** Al revisar los archivos nuevos contra `pyproject.toml`, detectamos líneas > 110 caracteres en `laboratorio/optimizacion.py` y un import sin usar en `tests/test_e3.py`. *Corrección:* Se limpió el formato y se parametrizó `medir_optimizacion()` para ejecutar rápido en `pytest` sin sobrescribir salidas.
- **Referencia desactualizada de SCIAN en `docs/etica-datos.md` (28-nov):** Aún mencionaba `812110` en lugar de `812990`. *Corrección:* Se actualizó la tabla ética para mantener consistencia total con el extractor y el datasheet.
- *(Defectos #3 y #4 del 26-nov en `calidad/defectos-jose-miguel-castellanos.csv` correspondieron al experimento E2 tardío: colisión del factor `C` en `patsy` y Levene degenerado con 2 réplicas, ambos resueltos en `laboratorio/experimento.py`.)*

---

## 5. Qué aprendimos

### Ingeniería de Datos
Comprobamos en producción que eliminar `iterrows()` y pasar de CSV a Parquet no solo acelera el pipeline (**−86.4 %** en carga real y **−96.3 %** a escala 20×), sino que **elimina errores silenciosos de esquema** (de 2 a 0 al releer Capa Plata) y reduce el pico de RAM en **76.9 %** y el espacio en disco en **85.1 %**.

### Análisis Estadístico
El análisis multivariado reveló un hallazgo invisible al analizar variables por separado: las 3 zonas urbanas de Colima tienen perfiles significativamente distintos (**MANOVA Pillai = 0.222, $p < 0.0001$; permutación $p = 0.002$**). En particular, **Valle Tecomán–Armería** concentra más tiendas de mascotas antiguas por AGEB (2.18), pero está **4.4× más lejos** de la clínica veterinaria más cercana (2.76 km vs. 0.63 km en Colima–Villa de Álvarez). También comprobamos el valor práctico de la Puerta 3: detectar la falta de normalidad con Mardia nos llevó a confirmar el resultado de forma no paramétrica.

### Calidad en los Sistemas de Información
La retrospectiva PSP y la autoevaluación frente a **MoProSoft y CMMI** mostraron con datos propios dónde está nuestra mayor oportunidad de mejora: aunque logramos **100.0 % de disponibilidad** en 14.9 días, **99.41 % de completitud en Capa Oro** y **0 hallazgos críticos abiertos**, dedicamos solo 4.9 % del tiempo a revisión previa a pruebas (*Review Yield* de 16.7 %), dependiendo demasiado de las pruebas automáticas para atrapar errores.

---

## 6. Evidencias

- **Ingeniería de Datos:** [`pipeline/limpieza.py`](../pipeline/limpieza.py), [`pipeline/oro.py`](../pipeline/oro.py), [`pipeline/publicar.py`](../pipeline/publicar.py), [`laboratorio/optimizacion.py`](../laboratorio/optimizacion.py), [`data/publicacion/`](../data/publicacion/), [`docs/E3/datasheet.md`](E3/datasheet.md)
- **Análisis Estadístico:** [`laboratorio/multivariado.py`](../laboratorio/multivariado.py), [`laboratorio/salidas/multivariado/`](../laboratorio/salidas/multivariado/), [`docs/E3/multivariado-E3.md`](E3/multivariado-E3.md), [`tablero/app.py`](../tablero/app.py)
- **Calidad en SI:** [`docs/E3/cierre-auditoria.md`](E3/cierre-auditoria.md), [`docs/E3/modelos-proceso.md`](E3/modelos-proceso.md), [`docs/E3/retrospectiva-psp.md`](E3/retrospectiva-psp.md), [`docs/E3/tendencias-calidad.md`](E3/tendencias-calidad.md), [`docs/E3/sello-tdl.md`](E3/sello-tdl.md), [`calidad/fiabilidad.csv`](../calidad/fiabilidad.csv)
- **Pruebas automáticas:** [`tests/test_e3.py`](../tests/test_e3.py)

---

## Uso de IA generativa

Declaramos el uso de asistentes de programación basados en LLM (**Antigravity**) para apoyar la implementación de `laboratorio/optimizacion.py`, `pipeline/publicar.py`, `laboratorio/multivariado.py`, la pestaña PCA en `tablero/app.py`, `tests/test_e3.py` y los borradores documentales de `docs/E3/`. Todas las métricas, pruebas estadísticas y tablas provienen de la ejecución real y reproducible sobre los datos del repositorio y fueron revisadas y validadas por el equipo.

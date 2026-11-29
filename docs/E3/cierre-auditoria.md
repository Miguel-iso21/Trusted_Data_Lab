# Cierre de Auditoría y Acciones Correctivas (E3)

**Observatorio Veterinario de Colima · Trusted Data Lab (TecNM 2026)**
**Equipo:** José Miguel Castellanos · Leonardo Rodríguez García · **Fecha de cierre:** 29 de noviembre de 2026

---

## 1. Contexto de la auditoría

Durante la transición de E2 a E3, el repositorio fue sometido a una revisión exhaustiva de calidad (auditoría interna con base en ISO/IEC 25010 e ISO/IEC 25012 y verificación frente a los criterios de la rúbrica de E2). No se recibieron *issues* abiertos de auditoría cruzada de otro equipo en GitHub al corte del 29 de noviembre; en su lugar, el equipo documentó de forma transparente y cerró **todos los hallazgos críticos, mayores y menores** detectados en la revisión del 26 al 28 de noviembre.

---

## 2. Registro de hallazgos, acciones correctivas y evidencia de cierre

| ID | Severidad | Hallazgo detectado | Acción correctiva aplicada | Evidencia (commit / archivo) | Estado |
|---|---|---|---|---|---|
| **AUD-01** | **Crítico** | El extractor DENUE entregaba 45 registros escritos a mano como respaldo cuando la API fallaba, en lugar de datos reales de INEGI. | Se eliminó por completo la lista de respaldo; el extractor consulta exclusivamente la API oficial del DENUE (`BuscarAreaAct`, entidad 06) con `DENUE_TOKEN`, falla explícitamente en bitácora si no hay token y captura **638 establecimientos reales** de Colima. | Commit `bad06d8` · [`extractores/denue.py`](../../extractores/denue.py), [`tests/test_denue.py`](../../tests/test_denue.py) | **Cerrado** |
| **AUD-02** | **Crítico** | La ficha `docs/E2/ENTREGA.md` describía un experimento factorial de negocio que no se había ejecutado en la práctica. | Se migró formalmente a la **ruta de ingeniería** (contemplada en la guía del proyecto), ejecutando un experimento $2^3$ real (16 corridas), un $3 \times 3$ (27 corridas), comparación $2^4$ vs. $2^{4-1}$ y corrida de confirmación 5 vs. 5. | Commit `46195c2` · [`laboratorio/experimento.py`](../../laboratorio/experimento.py), [`docs/experimento-E2.md`](../experimento-E2.md) | **Cerrado** |
| **AUD-03** | **Mayor** | El código SCIAN `812110` correspondía a salones de belleza para personas y no a estéticas caninas. | Se sustituyó por `812990` con filtro semántico de mascotas y prueba unitaria de regresión (`test_filtro_812990_conserva_solo_negocios_de_mascotas`). | Commit `bad06d8` · [`pipeline/config.py`](../../pipeline/config.py), [`docs/etica-datos.md`](../etica-datos.md) | **Cerrado** |
| **AUD-04** | **Mayor** | La exportación espacial con `gdf.to_file()` fallaba en Windows por falta de DLLs nativas de GDAL/pyogrio, bloqueando la reproducibilidad multiplataforma. | Se reemplazó la escritura GeoJSON por `gdf.to_json()` en texto UTF-8, eliminando la dependencia de DLLs nativas y manteniendo compatibilidad en Windows y Linux (CI). | Commit `6a3c651` · [`pipeline/limpieza.py`](../../pipeline/limpieza.py), [`pipeline/oro.py`](../../pipeline/oro.py) | **Cerrado** |
| **AUD-05** | **Mayor** | El pipeline escribía únicamente CSV en Plata/Oro y validaba DENUE con `iterrows()`, causando pérdida silenciosa de tipos de esquema al releer CSV (2 errores de esquema) y mayor latencia. | Se aplicó la combinación ganadora del experimento E2 (**Parquet Snappy + validación vectorizada**), logrando **−86.4 % en tiempo** (1×), **−96.3 %** (20×), **−76.9 % en RAM** y **0 errores de esquema**. | Commit `e616938` · [`pipeline/limpieza.py`](../../pipeline/limpieza.py), [`laboratorio/optimizacion.py`](../../laboratorio/optimizacion.py) | **Cerrado** |
| **AUD-06** | **Menor** | Incompatibilidad de `ruff` (líneas > 110 caracteres e import sin usar en `tests/test_e3.py`) y prueba E3 lenta para CI. | Se limpiaron imports y longitudes de línea y se parametrizó `medir_optimizacion()` para ejecutar pruebas rápidas sin mutar salidas de repositorio. | Commit `e616938` · [`laboratorio/optimizacion.py`](../../laboratorio/optimizacion.py), [`tests/test_e3.py`](../../tests/test_e3.py) | **Cerrado** |
| **AUD-07** | **Menor** | En la prueba inicial del módulo multivariado, `total_pet_shops` usó el código `465312` en lugar de la categoría normalizada de Oro, produciendo varianza cero. | Se filtró sobre `categoria_servicio` de Capa Oro y se agregó prueba unitaria automática en `tests/test_e3.py`. | [`laboratorio/multivariado.py`](../../laboratorio/multivariado.py), [`tests/test_e3.py`](../../tests/test_e3.py) | **Cerrado** |

---

## 3. Resumen de cierre

| Severidad | Detectados | Cerrados | Abiertos | Cumple Sello TDL |
|---|---:|---:|---:|---|
| **Crítico** | 2 | 2 | **0** | **Sí (requisito: 0 abiertos)** |
| **Mayor** | 3 | 3 | **0** | Sí |
| **Menor** | 2 | 2 | **0** | Sí |
| **Total** | **7** | **7** | **0** | **100 % cerrado** |

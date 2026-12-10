# Cierre de Auditoría y Acciones Correctivas (E3)

**Observatorio Veterinario de Colima · Trusted Data Lab (TecNM 2026)**
**Equipo:** José Miguel Castellanos · Leonardo Rodríguez García · **Fecha de cierre:** 29 de noviembre de 2026

---

## 1. Contexto de la auditoría

El repositorio recibió el **[Reporte de Auditoría Técnica Cruzada (estado `e1`)](reporte-auditoria-cruzada.pdf)** elaborado por **Emilio Ayala y Karol Gabriel Morán Aréchiga** el 29 de noviembre de 2026 (0 hallazgos críticos, 8 mayores y 6 menores), complementado con la revisión interna de E2–E3. Todas las observaciones técnicas de ambos frentes se atendieron con evidencia verificable. Asimismo, el reporte de la auditoría cruzada que nuestro equipo realizó al observatorio par (`TDL-MANZADOCKER`) se encuentra archivado en **[`auditoria-realizada-manzadocker.pdf`](auditoria-realizada-manzadocker.pdf)**.

---

## 2. Cierre de hallazgos de la auditoría cruzada (H1–H14)

| ID | Severidad | Hallazgo reportado | Acción correctiva aplicada | Evidencia verificable | Estado |
|---|---|---|---|---|---|
| **H1** | Mayor | Bitácora de `e1` cubría solo 57 min (< 7 días requeridos). | Seguimiento continuo a 17.18 días (Banxico/INEGI) y 7.43 días (DENUE) comparado contra OC-1 ($\ge 95\%$). | [`docs/fiabilidad-E1.md`](../fiabilidad-E1.md) §2.1, [`calidad/fiabilidad.csv`](../../calidad/fiabilidad.csv) | **Cerrado** |
| **H2** | Mayor | `captura.yml` no regeneraba `fiabilidad.csv` ni `pronostico.csv`. | Se agregaron `python -m pipeline.fiabilidad` y `python -m laboratorio.pronostico` a `captura.yml` y se guardan sus salidas en cada ejecución. | [`.github/workflows/captura.yml`](../../.github/workflows/captura.yml) | **Cerrado** |
| **H3** | Mayor | Sin evidencia de PR/revisión independiente ni protección de rama `main`. | Leonardo Rodríguez ya registra commits en `main`; el proceso queda en [`modelos-proceso.md`](modelos-proceso.md). **Pendiente administrativo en GitHub:** activar *Branch Protection* en `Settings → Branches`. | [`docs/E3/modelos-proceso.md`](modelos-proceso.md), historial Git | **En proceso (config. GitHub)** |
| **H4** | Mayor | Cobertura no incluía `laboratorio/`, ni pruebas para `run.py` y `pronostico.py`. | Se incluyó `"laboratorio"` en `pyproject.toml`, se extrajo `ejecutar_pipeline()` en `run.py` y se crearon pruebas de umbral > 5 % y `pronostico.main()`. | [`pyproject.toml`](../../pyproject.toml), [`pipeline/run.py`](../../pipeline/run.py), [`tests/test_pronostico.py`](../../tests/test_pronostico.py), [`tests/test_pipeline.py`](../../tests/test_pipeline.py) | **Cerrado** |
| **H5** | Mayor | Faltaban `LICENSE` en la raíz y `docs/etica-datos.md`. | Se creó `LICENSE` (MIT para código, aclarando CC BY 4.0 para datos) y `docs/etica-datos.md`. | [`LICENSE`](../../LICENSE), [`docs/etica-datos.md`](../etica-datos.md) | **Cerrado** |
| **H6** | Mayor | `README.md` decía `Tablero público: _pendiente_`. | Se publicó el tablero y se actualizó la URL pública y los comandos E2–E3 en `README.md`. *Actualización del 9-dic: la URL anterior (`tdl-observatorio-colima`) seguía pidiendo iniciar sesión; el tablero se volvió a publicar como app pública en https://observatorio-vet-colima.streamlit.app y se verificó sin sesión.* | [`README.md`](../../README.md) | **Cerrado** |
| **H7** | Mayor | Faltaba el diagnóstico escrito MCAR/MAR/MNAR de faltantes. | Se redactó el diagnóstico formal por fuente y se enlazó en `docs/E1/ENTREGA.md`. | [`docs/faltantes-mcar-mar-mnar.md`](../faltantes-mcar-mar-mnar.md), [`docs/E1/ENTREGA.md`](../E1/ENTREGA.md) | **Cerrado** |
| **H8** | Mayor | Tablero afirmaba «Con 95 % de confianza…» sin matizar la falla de Ljung-Box en la misma frase. | El mensaje principal del tablero ahora indica explícitamente «intervalo nominal de 95 % (orientativo, ya que los residuos aún muestran patrón en Ljung-Box)». | [`tablero/app.py`](../../tablero/app.py) | **Cerrado** |
| **H9** | Menor | Linaje Oro → Bronce sin manifiesto criptográfico SHA-256. | Se creó `pipeline/manifiesto.py` (genera `data/oro/manifiesto_linaje.json`) y prueba automática de integridad. | [`pipeline/manifiesto.py`](../../pipeline/manifiesto.py), [`tests/test_linaje.py`](../../tests/test_linaje.py) | **Cerrado** |
| **H10** | Menor | `ExtractorEtico.get` no reintentaba `ConnectionError`/`Timeout` y dormía tras el último intento. | Se agregaron `except (requests.ConnectionError, requests.Timeout)`, `if i < intentos - 1:` y dos pruebas unitarias. | [`extractores/base.py`](../../extractores/base.py), [`tests/test_extractores.py`](../../tests/test_extractores.py) | **Cerrado** |
| **H11** | Menor | `dickey_fuller(y)` usaba toda la serie antes de separar `train`/`test`. | Se separó `train`/`test` antes de calcular `d` en `laboratorio/pronostico.py` y se regeneraron las salidas. | [`laboratorio/pronostico.py`](../../laboratorio/pronostico.py) | **Cerrado** |
| **H12** | Menor | RF-04 y RF-06 en `docs/requerimientos.md` citaban pruebas inexistentes. | Se implementaron `test_rf04_metadatos_bronce_no_nulos` y `test_rf06_deduplicacion_conserva_captura_mas_reciente` y se actualizaron los rastreos. | [`docs/requerimientos.md`](../requerimientos.md), [`tests/test_extractores.py`](../../tests/test_extractores.py), [`tests/test_pipeline.py`](../../tests/test_pipeline.py) | **Cerrado** |
| **H13** | Menor | Defecto #1 marcaba 10 min vs. 7 min en el registro de tiempo. | Se concilió `minutos_correccion = 7` en `defectos-jose-miguel-castellanos.csv` y `retrospectiva-psp.md` (total 57 min). | [`calidad/defectos-jose-miguel-castellanos.csv`](../../calidad/defectos-jose-miguel-castellanos.csv), [`retrospectiva-psp.md`](retrospectiva-psp.md) | **Cerrado** |
| **H14** | Menor | `registrar_bitacora` duplicada, `CONTACTO` de relleno y GitHub Actions sin SHA. | Se centralizó `registrar_bitacora` en `extractores/base.py`, se actualizó `CONTACTO`, `captura.yml` exige `TDL_CONTACTO` y las acciones en `ci.yml`/`captura.yml` quedaron fijadas por SHA de commit. | [`extractores/base.py`](../../extractores/base.py), [`.github/workflows/ci.yml`](../../.github/workflows/ci.yml), [`.github/workflows/captura.yml`](../../.github/workflows/captura.yml) | **Cerrado** |

---

## 3. Registro de hallazgos internos previos (E2–E3)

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

## 4. Resumen consolidado de cierre

| Origen | Críticos | Mayores | Menores | Cerrados | En proceso (config. GitHub) |
|---|---:|---:|---:|---:|---:|
| Auditoría cruzada (`H1–H14`) | 0 | 8 | 6 | 13 | 1 (`H3`: activar Branch Protection) |
| Auditoría interna (`AUD-01..07`) | 2 | 3 | 2 | 7 | 0 |
| **Total** | **2** | **11** | **8** | **20** | **1 (0 críticos abiertos)** |

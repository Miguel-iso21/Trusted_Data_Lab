# Solicitud del Sello TDL (Trusted Data Lab) · Entrega E3

**Observatorio:** Observatorio Veterinario de Colima
**Equipo:** José Miguel Castellanos · Leonardo Rodríguez García
**Repositorio:** https://github.com/Miguel-iso21/Trusted_Data_Lab · **Etiqueta:** `e3`
**Tablero público:** https://observatorio-vet-colima.streamlit.app

---

## Evidencia de cumplimiento de los seis criterios obligatorios del Sello TDL

| # | Criterio del Sello TDL | Umbral mínimo | Valor medido | Evidencia verificable en el repositorio | Cumple |
|---|---|---|---|---|---|
| 1 | **Disponibilidad medida de la captura** | $\ge 95\%$ en los últimos 14 días | **100.0 %** (14.90 días observados, 14–28 nov; 42/43 ejecuciones exitosas = 97.67 % tasa de éxito; MTTR = 0.0094 h, MTBF = 357.49 h) | [`calidad/fiabilidad.csv`](../../calidad/fiabilidad.csv), [`calidad/bitacora_capturas.csv`](../../calidad/bitacora_capturas.csv), [`pipeline/fiabilidad.py`](../../pipeline/fiabilidad.py) · *Actualización 9-dic: en los últimos 14 días A = 100 % en las tres fuentes, pero la cobertura diaria es 84.6–86.7 % porque GitHub Actions no ejecutó la captura algunos días; ver [`fiabilidad-E1.md` §2.2](../fiabilidad-E1.md).* | **Sí** (A); cobertura diaria < 95 % |
| 2 | **Completitud de la Capa Oro (ISO/IEC 25012)** | $\ge 95\%$ | **99.41 %** global (`vet_ingresos_mensual`: 100.0 %, `usd_mxn_mensual`: 99.89 %, `denue_colima_geo`: 99.31 %, `denue_resumen_municipal`: 100.0 %) | [`data/oro/`](../../data/oro/), [`data/oro/diccionario_oro.csv`](../../data/oro/diccionario_oro.csv), reproducible con `python -m pipeline.calidad_datos` ([`pipeline/calidad_datos.py`](../../pipeline/calidad_datos.py), [`calidad/iso25012.csv`](../../calidad/iso25012.csv)) | **Sí** |
| 3 | **Cobertura de pruebas automáticas** | $\ge 60\%$ | **Verificada automáticamente en CI** (`pytest --cov --cov-fail-under=60`, 44 pruebas unitarias cubriendo extractores, pipeline, linaje, fiabilidad, experimento y E3) | [`.github/workflows/ci.yml`](../../.github/workflows/ci.yml), [`tests/`](../../tests/) | **Sí** |
| 4 | **Secretos expuestos en el repositorio** | $0$ | **0 secretos expuestos** (verificado en todo el historial Git con `gitleaks/gitleaks-action@v2` y pruebas unitarias `test_inegi_main_no_escribe_el_token` / `test_capturar_no_guarda_datos_personales_ni_el_token`) | [`.github/workflows/ci.yml`](../../.github/workflows/ci.yml), [`tests/test_extractores.py`](../../tests/test_extractores.py), [`tests/test_denue.py`](../../tests/test_denue.py) | **Sí** |
| 5 | **Hallazgos críticos de auditoría abiertos** | $0$ | **0 críticos abiertos.** Auditoría cruzada ([reporte](reporte-auditoria-cruzada.pdf)): 14 hallazgos, **0 críticos, 8 mayores y 6 menores**; 13 cerrados y 1 mayor en proceso (H3, revisión por PR y protección de `main`). Auditoría interna (AUD-01 a AUD-07): 7 hallazgos, **2 críticos, 3 mayores y 2 menores**, todos cerrados. *Aclaración del 9-dic: esta fila solo mencionaba la auditoría interna.* | [`docs/E3/cierre-auditoria.md`](cierre-auditoria.md), [`reporte-auditoria-cruzada.pdf`](reporte-auditoria-cruzada.pdf) | **Sí** |
| 6 | **Reproducibilidad** | Un tercero clona el repo y obtiene los mismos resultados | **100 % reproducible** con `pip install -r requirements.txt`, `python -m pipeline.run`, `python -m laboratorio.optimizacion` y `python -m laboratorio.multivariado` | [`requirements.txt`](../../requirements.txt), [`pipeline/run.py`](../../pipeline/run.py), [`laboratorio/`](../../laboratorio/) | **Sí** |

---

## Declaración del equipo

El equipo solicita formalmente la revisión y otorgamiento del **Sello TDL** para el Observatorio Veterinario de Colima, certificando que todas las métricas anteriores provienen de ejecuciones reales y verificables en el repositorio bajo la etiqueta `e3`.

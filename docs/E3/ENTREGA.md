# Entrega E3 · Observatorio veterinario de Colima

Equipo: José Miguel Castellanos · Leonardo Rodríguez García · Etiqueta: `e3` · Tablero: _https://observatorio-vet-colima.streamlit.app_

## Resumen en tres líneas

Aplicamos al pipeline real la combinación ganadora del experimento E2 (**Parquet Snappy + validación vectorizada**), logrando **−86.4 % en tiempo** (y **−96.3 %** a escala 20×), **−76.9 % en RAM** y **0 errores de esquema**, y publicamos el dataset curado en [`data/publicacion/`](../../data/publicacion/) bajo licencia **CC BY 4.0** con su [`datasheet.md`](datasheet.md).
Ejecutamos el análisis multivariado sobre **240 AGEBs urbanas** (6 variables del DENUE, prueba de Mardia + Q-Q Mahalanobis, PCA con 3 componentes que explican **71.4 %** de la varianza y MANOVA con Wilks = 0.783, Pillai = 0.222, $p < 0.0001$, confirmado por permutación $p = 0.002$), publicando el mapa interactivo en [`tablero/app.py`](../../tablero/app.py).
Cerramos el ciclo de calidad con **0 hallazgos críticos abiertos**, autoevaluación frente a **MoProSoft y CMMI**, retrospectiva **PSP (E0–E3)**, ensayo de **DataOps y Observabilidad** y solicitud formal del **Sello TDL** (100.0 % disponibilidad en 14.9 días y 99.41 % completitud en Capa Oro).

---

## Ingeniería de Datos

| Criterio de la rúbrica | Evidencia (enlace) | Nota del equipo |
|---|---|---|
| Optimización medida (50) | [`pipeline/limpieza.py`](../../pipeline/limpieza.py), [`pipeline/oro.py`](../../pipeline/oro.py), [`laboratorio/optimizacion.py`](../../laboratorio/optimizacion.py), [`comparativa_antes_despues.csv`](../../laboratorio/salidas/optimizacion/comparativa_antes_despues.csv), [`optimizacion_antes_despues.png`](../../laboratorio/salidas/optimizacion/optimizacion_antes_despues.png) | **Antes (CSV + `iterrows`) vs. Después (Parquet Snappy + Pandera/máscaras vectorizadas):** en escala real (2,375 registros) el tiempo bajó de **0.8288 s a 0.1131 s (−86.4 %)**, el pico de RAM (`tracemalloc`) de **1.379 MB a 0.319 MB (−76.9 %)**, el almacenamiento en Plata de **570.07 KB a 84.71 KB (−85.1 %)** y los errores silenciosos de pérdida de tipo al releer Plata bajaron de **2 a 0**. A escala 20× (47,500 registros): **−96.3 % en tiempo** (11.37 s → 0.43 s) y **−98.3 % en disco**. |
| Dataset publicado (40) | [`data/publicacion/`](../../data/publicacion/), [`pipeline/publicar.py`](../../pipeline/publicar.py), [`docs/E3/datasheet.md`](datasheet.md), [`LICENSE`](../../data/publicacion/LICENSE) | Paquete curado en CSV, Parquet y GeoJSON (225 meses de series integradas + 638 establecimientos georreferenciados) con licencia abierta **CC BY 4.0**, diccionario de datos y ficha técnica *Datasheet for Datasets* completa (motivación, composición, recolección, preprocesamiento, casos de uso recomendados/no recomendados y mantenimiento). |

---

## Análisis Estadístico

| Criterio de la rúbrica | Evidencia (enlace) | Nota del equipo |
|---|---|---|
| Matriz y normalidad multivariada (15) | [`laboratorio/multivariado.py`](../../laboratorio/multivariado.py), [`matriz_ageb_urbana.csv`](../../laboratorio/salidas/multivariado/matriz_ageb_urbana.csv), [`matriz_covarianzas.csv`](../../laboratorio/salidas/multivariado/matriz_covarianzas.csv), [`matriz_correlaciones.csv`](../../laboratorio/salidas/multivariado/matriz_correlaciones.csv), [`qq_mahalanobis.png`](../../laboratorio/salidas/multivariado/qq_mahalanobis.png) | Matriz de **6 variables numéricas** en **240 AGEBs urbanas** de Colima. Prueba de Mardia ($b_{1,6} = 61.66$, $p < 0.0001$; $b_{2,6} = 101.47$, $Z = 42.59$, $p < 0.0001$) y Q-Q de Mahalanobis rechazan normalidad multivariada; se activa **Puerta 3** (Traza de Pillai + respaldo no paramétrico por permutación). |
| Componentes principales (35) | [`pca_varianza.csv`](../../laboratorio/salidas/multivariado/pca_varianza.csv), [`pca_cargas.csv`](../../laboratorio/salidas/multivariado/pca_cargas.csv), [`pca_sedimentacion.png`](../../laboratorio/salidas/multivariado/pca_sedimentacion.png), [`pca_biplot.png`](../../laboratorio/salidas/multivariado/pca_biplot.png), [`multivariado-E3.md`](multivariado-E3.md) | PCA estandarizado (Z-score): **PC1 (31.17 %, *Escala y profesionalización*)**, **PC2 (20.83 %, *Madurez y densidad de tiendas*)** y **PC3 (19.39 %, *Cobertura clínica veterinaria*)** suman **71.40 %** de la varianza total (todos con $\lambda > 1$). |
| MANOVA (25) | [`manova_resultados.csv`](../../laboratorio/salidas/multivariado/manova_resultados.csv), [`anovas_univariados.csv`](../../laboratorio/salidas/multivariado/anovas_univariados.csv), [`multivariado-E3.md`](multivariado-E3.md) | Contraste de las 3 zonas urbanas de E0: **Lambda de Wilks = 0.7828** ($F = 5.04$, $p = 6.6 \times 10^{-8}$) y **Traza de Pillai = 0.2221** ($F = 4.85$, $p = 1.5 \times 10^{-7}$), confirmados por **500 permutaciones** ($p_{\text{perm}} = 0.002$). Incluye explicación de por qué MANOVA no equivale a 6 ANOVAs separados (inflación de $\alpha_{\text{fam}} = 26.5\%$ y estructura de covarianzas). |
| Mapa en el tablero (15) | [`tablero/app.py`](../../tablero/app.py), [`pca_agebs.csv`](../../laboratorio/salidas/multivariado/pca_agebs.csv) | Sección **"¿Cómo es la zona donde está tu clínica?"** dentro de la pestaña **Tu competencia en Colima**: dispersión interactiva PC1 vs. PC2 de las 240 AGEBs por zona urbana, tabla de cargas, resultados del MANOVA e interpretación para una clínica pequeña calculada de los datos de cada zona (por ejemplo, en Valle Tecomán–Armería la clínica más cercana está a 2.75 km en promedio, contra 0.63 km en Colima–Villa de Álvarez). *Actualización del 9-dic: el mapa se movió de la pestaña "¿Dónde conviene crecer?" a esta sección, con los mismos datos, porque una veterinaria pequeña no busca abrir sucursal.* |

---

## Calidad en los Sistemas de Información

| Criterio de la rúbrica | Evidencia (enlace) | Nota del equipo |
|---|---|---|
| Cierre de auditoría (30) | [`docs/E3/cierre-auditoria.md`](cierre-auditoria.md) | Respuesta, con acción correctiva y evidencia, a los **14 hallazgos** del [reporte de auditoría cruzada](reporte-auditoria-cruzada.pdf) (**0 críticos, 8 mayores, 6 menores**; 13 cerrados y 1 mayor en proceso: H3, revisión por PR y protección de `main`) y a los **7 de la auditoría interna** (AUD-01 a AUD-07: 2 críticos, 3 mayores, 2 menores; todos cerrados). **0 críticos abiertos.** *Aclaración del 9-dic: esta fila solo mencionaba la auditoría interna.* |
| Modelos de proceso (25) | [`docs/E3/modelos-proceso.md`](modelos-proceso.md) | Autoevaluación honesta frente a **MoProSoft** (Nivel 2 en Operación APE/DMS, Nivel 1 en Gerencia) y **CMMI-DEV** (Nivel 2 en REQM, PP/PMC, CM, PPQA, VER/VAL) con brechas concretas y tabla comparativa de ISO 9001, MoProSoft, SPICE (ISO 33000), CMMI y PSP/TSP. |
| Retrospectiva PSP (25) | [`docs/E3/retrospectiva-psp.md`](retrospectiva-psp.md), [`calidad/`](../../calidad/) | Análisis E0–E3 con los registros individuales de ambos integrantes: **30.75 h/integrante** (61.5 h equipo), desviación de estimación mejorada de +37.5 % (E2) a +8.3 % (E3), 6 defectos (0.20 defectos/h), *Review Yield* de 16.7 % y 83.3 % atrapados en pruebas/CI. |
| Tendencias (10) | [`docs/E3/tendencias-calidad.md`](tendencias-calidad.md) | Ensayo de una página sobre **DataOps y Observabilidad de Datos** (los 5 pilares aplicados al observatorio) y gobernanza de IA bajo **ISO/IEC 42001**. |
| Solicitud Sello TDL | [`docs/E3/sello-tdl.md`](sello-tdl.md), [`calidad/fiabilidad.csv`](../../calidad/fiabilidad.csv) | Evidencia de los 6 umbrales: **100.0 % disponibilidad** (14.9 días), **99.41 % completitud Oro**, cobertura $\ge 60\%$ en CI, **0 secretos** (`gitleaks`), **0 críticos abiertos** y reproducibilidad total. |

---

## Relatoría de etapa

[`docs/relatoria-E3.md`](../relatoria-E3.md)

---

## Issues de la entrega anterior

No se recibieron issues abiertos en GitHub de la entrega E2. Se atendieron y cerraron los 7 hallazgos de auditoría interna documentados en [`docs/E3/cierre-auditoria.md`](cierre-auditoria.md) (incluyendo captura real DENUE con `DENUE_TOKEN`, experimento E2 en ruta de ingeniería y optimización Parquet/vectorizada).

# Entrega E3 · Observatorio veterinario de Colima

Equipo: José Miguel Castellanos · Leonardo Rodríguez García · Etiqueta: `e3` · Tablero: _https://tdl-observatorio-colima.streamlit.app_

## Resumen en tres líneas

Aplicamos al pipeline real la combinación ganadora del experimento E2 (**Parquet Snappy + validación vectorizada**), logrando una reducción medida del **86.4 %** en tiempo de ejecución en carga real (y **96.3 %** a escala 20×), **76.9 %** menos pico de RAM y **0 errores** de inferencia de esquema al releer Capa Plata.
Publicamos el dataset curado del observatorio en [`data/publicacion/`](../../data/publicacion/) (225 meses de series integradas y 638 establecimientos georreferenciados en Colima) bajo licencia abierta **CC BY 4.0**.
Documentamos la ficha técnica estandarizada en [`docs/E3/datasheet.md`](datasheet.md) con motivación, composición, recolección, preprocesamiento y usos recomendados y no recomendados.

---

## Ingeniería de Datos

| Criterio de la rúbrica | Evidencia (enlace) | Nota del equipo |
|---|---|---|
| Optimización medida (50) | [`pipeline/limpieza.py`](../../pipeline/limpieza.py), [`pipeline/oro.py`](../../pipeline/oro.py), [`laboratorio/optimizacion.py`](../../laboratorio/optimizacion.py), [`comparativa_antes_despues.csv`](../../laboratorio/salidas/optimizacion/comparativa_antes_despues.csv), [`optimizacion_antes_despues.png`](../../laboratorio/salidas/optimizacion/optimizacion_antes_despues.png) | **Antes (CSV + `iterrows`) vs. Después (Parquet Snappy + Pandera/máscaras vectorizadas):** en escala real (2,375 registros) el tiempo bajó de **0.8288 s a 0.1131 s (−86.4 %)**, el pico de RAM (`tracemalloc`) de **1.379 MB a 0.319 MB (−76.9 %)**, el almacenamiento en Plata de **570.07 KB a 84.71 KB (−85.1 %)** y los errores silenciosos de pérdida de tipo al releer Plata bajaron de **2 a 0**. A escala 20× (47,500 registros): **−96.3 % en tiempo** (11.37 s $\rightarrow$ 0.43 s) y **−98.3 % en disco**. |
| Dataset publicado (40) | [`data/publicacion/`](../../data/publicacion/), [`pipeline/publicar.py`](../../pipeline/publicar.py), [`docs/E3/datasheet.md`](datasheet.md), [`LICENSE`](../../data/publicacion/LICENSE) | Paquete curado en CSV, Parquet y GeoJSON con licencia abierta **CC BY 4.0**, diccionario de datos y ficha técnica *Datasheet for Datasets* completa (motivación, composición, recolección, preprocesamiento, casos de uso recomendados/no recomendados y mantenimiento). |

---

## Análisis Estadístico

> Nota: Los análisis multivariados de E3 se encuentran pendientes de integración en `laboratorio/` y `tablero/`.

| Criterio de la rúbrica | Evidencia (enlace) | Nota del equipo |
|---|---|---|
| Matriz y normalidad multivariada (15) | **Pendiente** | Pendiente integrar matriz de $\ge 5$ variables por unidad territorial y pruebas de Mardia / Henze-Zirkler + Q-Q Mahalanobis. |
| Componentes principales (35) | **Pendiente** | Pendiente estandarización, gráfica de sedimentación, varianza explicada y biplot interpretado. |
| MANOVA (25) | **Pendiente** | Pendiente comparación multivariada de las 3 zonas urbanas (Wilks y Pillai). |
| Mapa en el tablero (15) | **Pendiente** | Pendiente publicación de los dos primeros componentes principales en `tablero/app.py`. |

---

## Calidad en los Sistemas de Información

> Nota: Los entregables documentales de Calidad para E3 y cierre del Sello TDL se encuentran pendientes de completar.

| Criterio de la rúbrica | Evidencia (enlace) | Nota del equipo |
|---|---|---|
| Cierre de auditoría (30) | **Pendiente** | Pendiente recepción y cierre formal de hallazgos de la auditoría cruzada. |
| Modelos de proceso (25) | **Pendiente** | Pendiente autoevaluación frente a MoProSoft y CMMI con tabla comparativa. |
| Retrospectiva PSP (25) | **Pendiente** | Registros de tiempo y defectos actualizados hasta E3 en [`calidad/`](../../calidad/); pendiente el análisis de tendencias E0–E3. |
| Tendencias (10) | **Pendiente** | Pendiente ensayo de una página sobre tendencia aplicada al observatorio. |

---

## Relatoría de etapa

[`docs/relatoria-E3.md`](../relatoria-E3.md)

---

## Issues de la entrega anterior

No se recibieron issues en GitHub de la entrega E2. Se atendieron las observaciones internas del 26 y 27 de noviembre sobre el experimento en ruta de ingeniería y la captura real del DENUE con `DENUE_TOKEN`.

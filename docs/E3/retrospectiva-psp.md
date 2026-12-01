# Retrospectiva PSP · Evolución E0 a E3

**Observatorio Veterinario de Colima · Trusted Data Lab (TecNM 2026)**
**Fuentes primarias:** [`calidad/tiempo-jose-miguel-castellanos.csv`](../../calidad/tiempo-jose-miguel-castellanos.csv), [`calidad/tiempo-leonardo-rodriguez-garcia.csv`](../../calidad/tiempo-leonardo-rodriguez-garcia.csv), [`calidad/defectos-jose-miguel-castellanos.csv`](../../calidad/defectos-jose-miguel-castellanos.csv), [`calidad/defectos-leonardo-rodriguez-garcia.csv`](../../calidad/defectos-leonardo-rodriguez-garcia.csv)

---

## 1. Esfuerzo real por etapa y exactitud de estimaciones

Todo el desarrollo técnico se realizó en programación en pareja (*pair programming*), registrando el tiempo individual de cada integrante desde el arranque (12 de noviembre) hasta el cierre de E3 (29 de noviembre).

| Etapa | Periodo | Horas estimadas / integrante | Horas reales / integrante | Desviación (%) | Horas totales equipo |
|---|---|---:|---:|---:|---:|
| **E0–E1** (Arranque, pipeline, pronóstico, SQA) | 12–13 nov | 8.00 h | 7.25 h | −9.4 % | 14.50 h |
| **E2** (DENUE, ética, linaje, tablero) | 17–23 nov | 10.00 h | 13.75 h | +37.5 % | 27.50 h |
| **E3** (Experimento tardío, DENUE real, optimización, PCA/MANOVA, Calidad) | 26–29 nov | 9.00 h | 9.75 h | +8.3 % | 19.50 h |
| **Total acumulado (E0–E3)** | **12–29 nov** | **27.00 h** | **30.75 h** | **+13.9 %** | **61.50 h** |

**Evolución de la exactitud de estimación:**
En E2 subestimamos el esfuerzo en **+37.5 %** debido al problema de dependencias nativas de GDAL/pyogrio en Windows y al tiempo de diseño de la capa geoespacial. Para E3, ya con el historial de E0–E2, la desviación se redujo a **+8.3 %**, mostrando una mejora clara en calibración de esfuerzo.

### Distribución de tiempo por fase (E0–E3, por integrante)

| Fase PSP | Horas / integrante | % del esfuerzo | Observación |
|---|---:|---:|---|
| Código | 16.40 h | 53.3 % | Extractores, pipeline medallion, optimización, laboratorio y tablero |
| Planeación | 5.50 h | 17.9 % | Selección de fuentes, diseño experimental y multivariado |
| Documentación | 4.10 h | 13.3 % | Plan SQA, ética, linaje, datasheet, modelos de proceso y relatorías |
| Pruebas | 2.87 h | 9.3 % | 43+ pruebas automáticas, diagnóstico CI y benchmark E3 |
| Revisión | 1.50 h | 4.9 % | Panel de medio término y revisión de calidad entre pares |
| Configuración | 0.38 h | 1.2 % | GitHub Actions, secrets y publicación |
| **Total** | **30.75 h** | **100.0 %** | — |

---

## 2. Análisis de defectos (inyectados, eliminados y rendimiento de revisiones)

En el periodo E0–E3 se registraron **6 defectos formales** en los archivos individuales de `calidad/defectos-*.csv`, con un costo total conciliado de **57 minutos** de corrección (promedio: **9.5 min/defecto**, tras ajustar el defecto #1 de 10 a 7 min para cuadrar con el bloque `18:45–18:52` de `tiempo-jose-miguel-castellanos.csv`).

| Fase | Defectos inyectados | Defectos eliminados | Minutos de corrección |
|---|---:|---:|---:|
| Diseño | 2 (33.3 %) | 0 (0.0 %) | 17 min |
| Código | 3 (50.0 %) | 0 (0.0 %) | 30 min |
| Revisión | 0 (0.0 %) | 1 (16.7 %) | 10 min |
| Pruebas | 1 (16.7 %) | 5 (83.3 %) | 47 min |
| **Total** | **6** | **6** | **57 min** |

### Clasificación por tipo PSP

| Tipo PSP | Conteo | Ejemplos concretos del proyecto |
|---|---:|---|
| `datos` | 2 | Coordenadas fuera de Colima en prueba DENUE; filtro SCIAN `465312` vs. `categoria_servicio` en `multivariado.py` |
| `entorno` | 1 | `pytest` en CI sin `pythonpath = ["."]` en `pyproject.toml` |
| `interfaz` | 1 | `gdf.to_file()` fallando en Windows por DLLs de GDAL |
| `asignacion` | 1 | Colisión del factor `C` con `C()` en fórmulas de `statsmodels`/`patsy` |
| `funcion` | 1 | Degeneración de prueba de Levene con 2 réplicas por tratamiento |

---

## 3. Métricas de rendimiento PSP y tendencias E0 → E3

- **Densidad de defectos:** $6\text{ defectos} / 30.75\text{ h} = \mathbf{0.20\text{ defectos/hora}}$ (bajo y estable).
- **Rendimiento de revisiones (*Review Yield*):** $1 / 6 = \mathbf{16.7\%}$ de los defectos se eliminaron en revisión antes de pruebas, mientras que **$83.3\%$** fueron atrapados por la suite de pruebas automáticas y CI.
- **Tasa de fuga a producción (tablero público):** **0 defectos** críticos llegaron a usuarios finales tras la entrada en vigor de la Puerta 2 (CI) y la corrección de auditoría del 27 de noviembre.
- **Lección principal de proceso:** Invertir más tiempo en la fase de **revisión previa a pruebas** (actualmente solo 4.9 % del esfuerzo total) elevaría el *Review Yield* por encima del 50 % y evitaría detectar errores de supuestos o de mapeo de códigos hasta la etapa de ejecución de pruebas.

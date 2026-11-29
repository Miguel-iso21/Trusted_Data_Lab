# Ficha Técnica del Dataset (Datasheet for Datasets) · Observatorio Veterinario de Colima

**Versión del dataset:** 1.0 (Entrega E3 · 28 de noviembre de 2026)  
**Autores:** José Miguel Castellanos · Leonardo Rodríguez García (Trusted Data Lab · TecNM)  
**Licencia:** Creative Commons Atribución 4.0 Internacional (**CC BY 4.0**) — [`data/publicacion/LICENSE`](../../data/publicacion/LICENSE)  
**Ubicación del paquete publicado:** [`data/publicacion/`](../../data/publicacion/)

---

## 1. Motivación

- **¿Para qué propósito se creó el dataset?**  
  Proveer a clínicas veterinarias independientes, distribuidoras de insumos pecuarios y colegios médicos veterinarios del Estado de Colima una base de datos abierta, limpia y trazable sobre la evolución mensual de la demanda de servicios veterinarios, el tipo de cambio MXN/USD (que impacta medicamentos, vacunas y alimento importado) y la distribución geográfica formal de la oferta veterinaria en la entidad.
- **¿Quién financió y creó el dataset?**  
  Proyecto integrador académico **Trusted Data Lab** (Tecnológico Nacional de México, 2026), desarrollado sin fines de lucro a partir de fuentes públicas gubernamentales abiertas.

---

## 2. Composición

El paquete publicado en [`data/publicacion/`](../../data/publicacion/) se entrega en formatos interoperables (**CSV**, **Parquet** y **GeoJSON**) junto con su diccionario [`diccionario_datos.csv`](../../data/publicacion/diccionario_datos.csv):

| Archivo publicado | Registros | Grano / Unidad | Contenido principal |
|---|---|---|---|
| `observatorio_vet_series_mensuales.csv` / `.parquet` | **225** filas | 1 mes (2008-01 a 2026-09) | Índice de ingresos veterinarios (SCIAN 541941, base 2018=100), normalizaciones ($z$-score, min-max), terciles (`bajo`/`medio`/`alto`), tipo de cambio FIX promedio/cierre mensual desde 2020 y columnas de linaje. |
| `observatorio_vet_denue_colima.csv` / `.parquet` / `.geojson` | **638** filas | 1 establecimiento económico | Directorio georreferenciado (EPSG:4326) en los 10 municipios de Colima: 122 clínicas veterinarias (`541941`), 492 comercios de mascotas (`461121`), 22 estéticas/hoteles (`812990` filtrado) y 2 veterinarios de ganado (`541942`), con zona funcional y linaje. |
| `observatorio_vet_resumen_municipal.csv` | **10** filas | 1 municipio de Colima | Conteo agregado por categoría, zona funcional y porcentaje de microestablecimientos (0 a 5 empleados). |

- **Valores faltantes:** En `observatorio_vet_series_mensuales`, las columnas del dólar (`usd_media`, `usd_cierre`, etc.) son nulas antes de enero de 2020 porque la serie capturada en Banxico inicia en `2020-01-01`. No existen nulos en las columnas de linaje (`archivo_bronce_origen`, `fecha_ingesta`, `fuente_origen`).
- **Confidencialidad y privacidad (Cero Datos Personales):** En cumplimiento estricto con la **LFPDPPP**, no se incluyen nombres de personas físicas, propietarios, teléfonos particulares, correos electrónicos ni sitios web personales. Los campos de contacto se descartan en la Capa Bronce antes de persistir cualquier archivo.

---

## 3. Proceso de Recolección

Los datos se capturan exclusivamente mediante APIs oficiales y de forma automatizada vía GitHub Actions (`.github/workflows/captura.yml`), pasando por el cliente ético [`extractores/base.py`](../../extractores/base.py):

1. **INEGI BISE (Indicador 716898):** Encuesta Mensual de Servicios (EMS), ingresos totales de servicios veterinarios para mascotas. Captura diaria programada para detectar nuevas publicaciones mensuales.
2. **Banxico SIE (Serie SF43718):** Tipo de cambio FIX diario (días hábiles). Histórico desde 2020 más ventana móvil diaria de los últimos 15 días.
3. **INEGI DENUE (Entidad 06 — Colima):** Método oficial `BuscarAreaAct` para las clases SCIAN monitoreadas.

Todas las peticiones se identifican con `User-Agent: TDL-Observatorio/1.0`, respetan `robots.txt` y mantienen una pausa mínima de **1.5 segundos** entre consultas al mismo dominio.

---

## 4. Preprocesamiento, Limpieza y Linaje

El flujo sigue una arquitectura **Medallion** (`Bronce -> Plata -> Oro -> Publicación`) optimizada en E3 con **Parquet (Snappy)** y validación vectorizada:

1. **Deduplicación y Cuarentena (Bronce $\rightarrow$ Plata):**
   - Si una fecha o establecimiento se captura en múltiples corridas diarias, se conserva la captura más reciente (`capturado_en`).
   - Los registros con fechas inválidas, valores fuera de rango (Banxico $[5, 50]$, INEGI $[10, 500]$) o coordenadas fuera del polígono envolvente de Colima ($\text{lat} \in [18.50, 19.60]$, $\text{lon} \in [-104.80, -103.40]$) **no se borran en silencio**: se envían a `data/cuarentena/` con su `motivo_rechazo`.
   - Los valores atípicos estadísticos se marcan con `atipico_iqr` ($k=1.5$) sin eliminarlos.
2. **Transformación Analítica y Linaje (Plata $\rightarrow$ Oro):**
   - Agregación mensual de Banxico excluyendo el mes en curso incompleto; cálculo de $z$-score, min-max y terciles.
   - Clasificación espacial por zona urbana funcional en Colima y generación de geometrías `EPSG:4326` con GeoPandas.
   - Cada fila en Capa Oro conserva `archivo_bronce_origen`, `fecha_ingesta` (UTC) y `fuente_origen`.

---

## 5. Usos Recomendados y No Recomendados

### Usos recomendados
- **Planeación comercial y logística:** Identificar municipios o zonas urbanas de Colima con menor densidad de clínicas veterinarias o tiendas de mascotas.
- **Análisis macroeconómico sectorial:** Estudiar estacionalidad histórica de ingresos veterinarios en México (2008–2026) y su sensibilidad frente a variaciones del tipo de cambio MXN/USD.
- **Docencia y reproducibilidad:** Reutilizar el esquema de calidad con Pandera, Parquet y trazabilidad Bronce–Oro en proyectos académicos de ciencia de datos.

### Usos NO recomendados
- **No inferir oferta informal:** El DENUE refleja únicamente unidades económicas formales registradas o visibles en barridos censales; no captura veterinarios a domicilio ni comercio informal en redes sociales.
- **No usar el índice nacional como cifra estatal exacta:** El indicador BISE 716898 de INEGI mide los ingresos agregados a nivel nacional (el instituto no publica la serie mensual estatal), por lo que debe interpretarse como referencia de tendencia del sector.
- **No utilizar para prospección directa de personas físicas:** El dataset carece intencionalmente de teléfonos, correos y nombres de propietarios.

---

## 6. Distribución y Mantenimiento

- **Licencia:** Creative Commons Atribución 4.0 Internacional (**CC BY 4.0**). Se permite compartir y adaptar citando a **Trusted Data Lab (TecNM)** y a las fuentes primarias (**INEGI** y **Banco de México**).
- **Mantenimiento:** El repositorio en GitHub (`https://github.com/Miguel-iso21/Trusted_Data_Lab`) ejecuta actualización diaria automatizada de capturas y pruebas de integración continua (`ruff`, `pytest`, `gitleaks`, `pip-audit`) en cada cambio.

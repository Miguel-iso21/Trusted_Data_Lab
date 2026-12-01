# Diagnóstico de Valores Faltantes (MCAR / MAR / MNAR)

**Observatorio Veterinario de Colima · Trusted Data Lab (TecNM 2026)**
Complemento formal de Ingeniería de Datos (criterio de Valores Faltantes en [`docs/E1/ENTREGA.md`](E1/ENTREGA.md)).

---

## 1. Marco de clasificación

- **MCAR (*Missing Completely At Random*):** la ausencia no depende ni de los valores observados ni de los no observados.
- **MAR (*Missing At Random*):** la ausencia depende de otra variable sí observada en el conjunto (por ejemplo, calendario de días hábiles o tipo de vialidad).
- **MNAR (*Missing Not At Random*):** la ausencia depende del propio fenómeno no medido o de una restricción estructural directa del evento.

---

## 2. Diagnóstico por fuente del observatorio

| Fuente | Dónde aparecen faltantes | Mecanismo diagnosticado | Evidencia y justificación | Tratamiento aplicado en `pipeline/` |
|---|---|---|---|---|
| **Banxico SIE (`SF43718`)** | Celdas `"N/E"` en días inhábiles bancarios o festivos oficiales | **MAR / Estructural determinista** (condicionado al calendario hábil observado) | El Banco de México no publica tipo de cambio FIX sábados, domingos ni días festivos mexicanos; la probabilidad de ausencia es 100 % predecible a partir de la columna `fecha` (día de la semana/calendario). | Se convierte `"N/E"` a `NaN` en `extractores/banxico.py`, **se rechaza explícitamente en Capa Plata** enviándolo a `data/cuarentena/banxico_rechazados.csv` con `motivo_rechazo` (sin inventar valores con forward-fill diario), y en Capa Oro se promedia mensualmente reportando el conteo exacto de días hábiles (`n_obs`). |
| **INEGI BISE (`716898`)** | 0 faltantes internos en los 225 meses publicados; rezago de ~2 meses en los meses más recientes | **Estructural por rezago de encuesta (MAR respecto a `fecha`)** | La Encuesta Mensual de Servicios tarda ~60–75 días en publicarse; para la ventana histórica cerrada (`2008-01` a `2026-09`) la completitud es 100.0 %. | Cero imputación sobre valores históricos. El rezago reciente se cubre estadísticamente mediante el pronóstico a 6 meses con intervalo de predicción (`laboratorio/pronostico.py`), nunca rellenando meses oficiales no publicados. |
| **INEGI DENUE (`BuscarAreaAct`)** | Campos descriptivos opcionales en domicilio (`numero_exterior`, `colonia`, `tipo_vialidad`) y posibles registros sin coordenadas válidas | **MAR** en domicilio opcional; **cuarentena** en claves críticas (`latitud`, `longitud`, `id_denue`) | Algunos establecimientos rurales o en vías sin nomenclatura carecen de `numero_exterior` o `colonia` en el padrón oficial, mientras que todos los registros válidos conservan coordenadas geográficas. | Los campos descriptivos opcionales no se imputan ni se descartan registros por ellos (`completitud global Oro = 99.41 %`); cualquier registro sin `id_denue`, `nombre_comercial` o coordenadas válidas dentro de Colima se envía a `data/cuarentena/denue_rechazados.csv`. |

---

## 3. Justificación de no imputar series temporales

Imputar tipo de cambio en fines de semana mediante *forward-fill* o interpolación duplicaría artificialmente observaciones y sesgaría la desviación estándar mensual y la detección de atípicos (`marcar_atipicos_iqr`). Conservar únicamente los días hábiles observados en Capa Plata y contar `n_obs` en Capa Oro preserva la varianza real del mercado cambiario sin introducir sesgo artificial.

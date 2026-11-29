# Tendencias en Calidad de Datos: DataOps y Observabilidad de Datos aplicados al Observatorio Veterinario de Colima

**Observatorio Veterinario de Colima · Trusted Data Lab (TecNM 2026)**
**Equipo:** José Miguel Castellanos · Leonardo Rodríguez García

---

## 1. De la calidad de software tradicional a DataOps y Observabilidad de Datos

Los modelos clásicos de calidad de software (como ISO/IEC 25010 o CMMI) se diseñaron para verificar que el **código** haga lo que promete. Sin embargo, en un observatorio de datos como el nuestro, el sistema puede fallar silenciosamente sin que nadie cambie una sola línea de código: basta con que la API del INEGI cambie un formato de fecha, que Banxico reporte `"N/E"` en días inhábiles o que un archivo CSV pierda el tipo texto de un código SCIAN al releerse.

Frente a ese problema surgieron dos tendencias complementarias que hoy definen la ingeniería moderna de sistemas de información: **DataOps** (aplicar automatización, integración continua y pruebas a todo el ciclo de vida del dato) y la **Observabilidad de Datos** (monitorear de forma continua la frescura, volumen, esquema, distribución y linaje de los datos en producción).

## 2. Cómo aplicamos los cinco pilares de la Observabilidad de Datos en nuestro observatorio

| Pilar de Observabilidad | Riesgo concreto en el sector veterinario de Colima | Control implementado en `Trusted_Data_Lab` |
|---|---|---|
| **1. Frescura (*Freshness*)** | El tablero muestra pronósticos obsoletos si falla la captura diaria de Banxico o INEGI. | Workflow programado diario (`.github/workflows/captura.yml`) + `calidad/bitacora_capturas.csv` + cálculo automático de MTBF, MTTR y disponibilidad (`pipeline/fiabilidad.py`: **100.0 %** en 14.9 días). |
| **2. Volumen (*Volume*)** | La API del DENUE devuelve una respuesta vacía o parcial y desaparecen clínicas del mapa. | Conteo explícito por capa (`filas_bronce`, `filas_plata`, `filas_cuarentena`) y fallo controlado sin datos inventados si `DENUE_TOKEN` o la API fallan (`extractores/denue.py`). |
| **3. Esquema (*Schema*)** | Al releer Capa Plata en CSV, `codigo_actividad` e `id_denue` se convierten silenciosamente a enteros. | Contratos de esquema con **Pandera** + almacenamiento binario **Parquet Snappy** (E3), reduciendo los errores de esquema de **2 a 0** y la latencia en **−86.4 %**. |
| **4. Distribución (*Distribution*)** | Un error de captura introduce coordenadas fuera de Colima o tipos de cambio imposibles. | **Puerta 1** (rangos y caja geográfica de Colima) con envío a `data/cuarentena/` con `motivo_rechazo`, más marcado no destructivo de atípicos (`es_atipico`). |
| **5. Linaje (*Lineage*)** | Un cliente pregunta de qué fecha y archivo oficial salió una cifra del tablero. | Metadatos obligatorios `archivo_bronce_origen`, `fecha_ingesta` (UTC) y `fuente_origen` en el 100 % de las tablas de Capa Oro, verificados por `tests/test_linaje.py`. |

## 3. Gobernanza de IA (ISO/IEC 42001) como extensión natural

Adicionalmente, dado que el proyecto permitió el uso asistido de IA generativa en desarrollo, adoptamos el principio de transparencia y verificación independiente de **ISO/IEC 42001**: toda pieza asistida por IA se declara explícitamente en las relatorías (`docs/relatoria-E*.md`), se somete a pruebas unitarias deterministas (`pytest`), análisis estático (`ruff`), auditoría de seguridad (`gitleaks`, `pip-audit`) y validación contra datos reales de APIs oficiales.

## 4. Conclusión y siguiente paso

Integrar DataOps y Observabilidad de Datos transformó el observatorio de un conjunto de scripts manuales en un producto auditable y replicable. Como evolución natural para un despliegue comercial (E4), el siguiente paso es conectar la bitácora de `captura.yml` a alertas automáticas (correo/webhook) cuando la tasa de rechazo supere el 5 % o cuando pasen más de 48 horas sin ingesta exitosa.

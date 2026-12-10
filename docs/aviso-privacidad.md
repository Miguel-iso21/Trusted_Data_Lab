# AVISO DE PRIVACIDAD INTEGRAL

**Observatorio Veterinario de Colima · Proyecto Integrador *Trusted Data Lab***  
**Conforme a la Ley Federal de Protección de Datos Personales en Posesión de los Particulares (LFPDPPP) y su Reglamento**  
**Última actualización:** 29 de noviembre de 2026

---

## 1. Identidad y domicilio del responsable del tratamiento de los datos

El equipo académico responsable del proyecto integrador **Observatorio Veterinario de Colima (*Trusted Data Lab*)**, integrado por **José Miguel Castellanos** y **Leonardo Rodríguez García**, estudiantes del **Tecnológico Nacional de México, Campus Colima** (en lo sucesivo, **"el Responsable"**), con domicilio para oír y recibir notificaciones en **Avenida Tecnológico No. 1, Colonia Liberación, C.P. 28976, Villa de Álvarez, Colima, México**, es responsable del tratamiento, resguardo y protección de los datos que se recopilan, procesan y publican a través de su repositorio oficial (`https://github.com/Miguel-iso21/Trusted_Data_Lab`) y de su tablero público (`https://observatorio-vet-colima.streamlit.app`), en estricto apego a los principios de licitud, consentimiento, información, calidad, finalidad, lealtad, proporcionalidad y responsabilidad previstos en la **Ley Federal de Protección de Datos Personales en Posesión de los Particulares (LFPDPPP)**.

**Contacto oficial de privacidad:** `23460372@colima.tecnm.mx` y `23460314@colima.tecnm.mx` *(o mediante Issue/contacto en el repositorio oficial del proyecto)*.

---

## 2. Catálogo detallado de los datos personales y sensibles objeto de recopilación

El Observatorio Veterinario de Colima opera bajo una política técnica estricta de **minimización de datos y "Cero Datos Personales"** (Art. 13 LFPDPPP). Para máxima transparencia, se detalla la clasificación exacta de los datos procesados en el pipeline:

### 2.1. Datos de fuentes de acceso público y unidades económicas (no personales)
La información principal del observatorio proviene de APIs públicas oficiales del **INEGI** (BISE y DENUE) y del **Banco de México** (SIE), al amparo del artículo 10, fracción II, de la LFPDPPP (fuentes de acceso público) y la LSNIEG:

| Fuente | Categoría de datos conservados | Campos específicos | Naturaleza jurídica |
|---|---|---|---|
| **INEGI BISE** | Indicadores económicos agregados | `serie`, `fecha`, `valor` (índice mensual de ingresos SCIAN 541941, base 2018=100) | Dato estadístico agregado (sin personas físicas) |
| **Banxico SIE** | Indicadores financieros | `serie`, `fecha`, `valor` (tipo de cambio diario FIX MXN/USD, serie SF43718) | Dato macroeconómico público |
| **INEGI DENUE** | Datos de unidades económicas (establecimientos mercantiles) | `id_denue`, `clee`, `nombre_comercial`, `actividad_scian`, `codigo_actividad`, `estrato_personal`, `tipo_vialidad`, `calle`, `numero_exterior`, `colonia`, `codigo_postal`, `ageb`, `manzana`, `municipio`, `fecha_alta`, `latitud`, `longitud` | Datos de personas morales y establecimientos comerciales públicos |

### 2.2. Datos personales que son descartados automáticamente en tránsito (NO almacenados)
Aunque la API pública del DENUE puede incluir atributos potencialmente vinculables a personas físicas con actividad empresarial, el extractor del observatorio (`extractores/denue.py`) **descarta y nunca almacena** en ninguna capa (Bronce, Plata u Oro) los siguientes campos:
- **Razón social** (`Razon_social`, cuando corresponde al nombre completo de una persona física).
- **Número telefónico** (`Telefono`).
- **Correo electrónico** (`Correo_e`).
- **Sitio web personal o comercial** (`Sitio_internet`).

### 2.3. Datos potencialmente identificables de carácter excepcional
1. **Nombre comercial de establecimientos unipersonales (DENUE):** En un subconjunto reducido de microempresas registradas en el DENUE, el `nombre_comercial` público del negocio puede coincidir parcial o totalmente con el nombre propio de su propietario (p. ej., *"Clínica Veterinaria [Nombre]"*). Dicho dato se conserva exclusivamente tal como figura en el directorio público oficial del INEGI, sujeto al derecho de oposición/cancelación descrito en el apartado 4.
2. **Entrevista exploratoria con actor del sector (Etapa E0):** Se realizó una entrevista cualitativa de validación con un médico veterinario en Colima. **No se recabó ni almacenó** su nombre completo, teléfono, correo electrónico, RFC ni domicilio de su clínica; únicamente se documentaron respuestas técnicas anonimizadas sobre estacionalidad e inventarios.

### 2.4. Declaración expresa sobre Datos Personales Sensibles
En términos del artículo 3, fracción VI, de la LFPDPPP, **el Responsable declara expresamente que NO recaba, procesa ni almacena datos personales sensibles** de ninguna naturaleza (tales como origen racial o étnico, estado de salud presente o futuro, información genética, creencias religiosas, filosóficas o morales, afiliación sindical, opiniones políticas o preferencia sexual).

---

## 3. Finalidades del tratamiento de los datos

Los datos recopilados y procesados en el observatorio se destinan exclusivamente a las siguientes finalidades:

### 3.1. Finalidades primarias (estrictamente necesarias para el servicio y el proyecto)
1. **Integración, limpieza y validación automatizada** de series históricas económicas y del directorio geoespacial del sector veterinario en Colima (arquitectura *medallion*: Bronce → Plata → Oro).
2. **Generación de análisis estadísticos y modelos cuantitativos**, incluyendo pronósticos de demanda (series de tiempo), diseño experimental sobre el pipeline y análisis multivariado territorial por AGEB (PCA y MANOVA).
3. **Visualización pública y consulta informativa** mediante el tablero interactivo del Observatorio Veterinario de Colima para apoyar decisiones de inventario, costos y cobertura clínica en el sector.
4. **Aseguramiento de calidad, trazabilidad y auditoría académica** (linaje Bronce→Oro, métricas de disponibilidad y cumplimiento del Sello TDL) dentro del marco curricular del Tecnológico Nacional de México.

### 3.2. Finalidades secundarias (no estrictamente necesarias)
1. **Publicación del conjunto de datos curado** en formatos abiertos (CSV, Parquet y GeoJSON) bajo licencia **Creative Commons Atribución 4.0 Internacional (CC BY 4.0)** para consulta académica, estadística o de terceros.
2. **Divulgación académica, demostración en Demo Day e integración en portafolio profesional** del equipo responsable.

**Mecanismo para manifestar negativa a finalidades secundarias:** En caso de que algún titular (por ejemplo, propietario de un establecimiento cuyo nombre comercial incluya su nombre propio) no desee que su registro figure en el dataset publicado o en el tablero público, puede manifestar su negativa en cualquier momento siguiendo el procedimiento del apartado 4, sin costo alguno.

---

## 4. Mecanismo y procedimiento para el ejercicio de los derechos ARCO y revocación del consentimiento

Conforme a los artículos 22 al 35 de la LFPDPPP, cualquier titular —o su representante legal debidamente acreditado— tiene derecho a ejercer en todo momento sus derechos **ARCO**:
- **Acceso:** conocer qué datos relacionados con su establecimiento o persona obran en el repositorio y las condiciones de su tratamiento.
- **Rectificación:** solicitar la corrección de información inexacta, incompleta o desactualizada.
- **Cancelación:** solicitar la supresión definitiva de su registro de todas las capas del observatorio (`bronce`, `plata`, `oro` y `publicacion`) y del tablero público.
- **Oposición:** oponerse al tratamiento o exhibición pública de su registro por causa legítima, así como revocar cualquier consentimiento otorgado.

### Procedimiento y plazos legales
1. **Envío de solicitud:** El titular deberá enviar su solicitud al correo electrónico `23460372@colima.tecnm.mx` y `23460314@colima.tecnm.mx` con el asunto **"Ejercicio de Derechos ARCO – Observatorio Veterinario de Colima"**, incluyendo (Art. 29 LFPDPPP):
   - Nombre completo del titular y medio de contacto (correo electrónico) para comunicar la respuesta.
   - Copia digital de identificación oficial vigente (INE o pasaporte) que acredite su identidad o, en su caso, la representación legal.
   - Descripción clara y precisa del registro o dato respecto del cual solicita ejercer alguno de los derechos ARCO (p. ej., `id_denue` o nombre comercial del establecimiento) y el derecho específico a ejercer.
   - En caso de rectificación, la documentación que respalde la modificación solicitada.
2. **Plazo de respuesta (Art. 32 LFPDPPP):** El Responsable comunicará al titular la determinación adoptada en un plazo máximo de **20 días hábiles** contados desde la fecha de recepción de la solicitud.
3. **Ejecución de la medida:** Si la solicitud resulta procedente, se hará efectiva dentro de los **15 días hábiles** siguientes a la fecha en que se comunique la respuesta (ejecutando la eliminación o corrección en el pipeline, regenerando las capas Plata/Oro/Publicación y actualizando el tablero público).
4. **Gratuidad:** El ejercicio de los derechos ARCO es totalmente gratuito.

---

## 5. Medidas de seguridad técnicas, administrativas y físicas implementadas en el pipeline

En cumplimiento del artículo 19 de la LFPDPPP, el Observatorio Veterinario de Colima implementa medidas de seguridad técnicas y de ingeniería de datos verificables para proteger la integridad, confidencialidad y disponibilidad de la información contra accesos no autorizados, fugas, pérdida o alteración:

1. **Sanitización y lista blanca en la ingesta (*Privacy by Design*):**
   - El extractor `extractores/denue.py` aplica una **lista blanca estricta (`CAMPOS`)** antes de escribir en disco, descartando en memoria `Razon_social`, `Telefono`, `Correo_e` y `Sitio_internet`.
   - Como segunda barrera defensiva, `sanitizar_privacidad(df)` elimina explícitamente cualquier columna incluida en `CAMPOS_PERSONALES`.
   - Este control se verifica de forma automatizada en cada cambio mediante la prueba unitaria `test_capturar_no_guarda_datos_personales_ni_el_token` (`tests/test_denue.py`).
2. **Gestión segura de credenciales y prevención de fugas:**
   - Todos los tokens de acceso a APIs oficiales (`BANXICO_TOKEN`, `INEGI_TOKEN`, `DENUE_TOKEN`) se resguardan cifrados en **GitHub Actions Secrets** y nunca se almacenan en el código fuente, en los archivos CSV/Parquet ni en bitácoras.
   - Las URLs de origen guardadas como metadatos de linaje sustituyen automáticamente cualquier credencial por el marcador literal `<TOKEN>`.
   - El flujo de Integración Continua (`.github/workflows/ci.yml`) ejecuta **`gitleaks/gitleaks-action@v2`** sobre todo el historial Git en cada *push* para garantizar **0 secretos expuestos**.
3. **Cifrado en tránsito y consumo ético de APIs:**
   - Todas las comunicaciones con INEGI y Banxico se realizan exclusivamente sobre **HTTPS/TLS** a través de `extractores/base.py`, con identificación honesta (`User-Agent`), respeto a `robots.txt` y control de frecuencia (`rate limiting` $\ge 1.5\text{ s}$ y retroceso exponencial).
4. **Integridad, validación de esquema y prevención de alteraciones:**
   - **Puerta de Calidad (Capa Plata):** validación automática de esquemas, tipos y rangos mediante **Pandera** y máscaras vectorizadas (`pipeline/limpieza.py`); cualquier registro anómalo o alterado se desvía a `data/cuarentena/` con `motivo_rechazo` explícito (sin borrados silenciosos).
   - **Almacenamiento tipado en Parquet Snappy:** preserva de forma estricta el esquema de columnas entre capas, evitando corrupción o pérdida silenciosa de tipos.
   - **Linaje y control de versiones inmutable:** cada registro en Capa Oro incluye `archivo_bronce_origen`, `fecha_ingesta` (UTC) y `fuente_origen`, respaldado por el historial versionado de Git y auditoría automatizada de vulnerabilidades en dependencias mediante **`pip-audit`** en cada ejecución de CI.
5. **Seguridad operativa y principio de mínimo privilegio:**
   - El tablero público (`tablero/app.py`) opera estrictamente en modo **solo lectura** sobre archivos ya curados de Capa Oro y laboratorio; no expone credenciales ni realiza consultas directas a APIs externas.
   - Los flujos de GitHub Actions operan con permisos acotados (`contents: read` en CI y `contents: write` limitado únicamente a la captura programada).

---

## 6. Transferencias de datos y cambios al Aviso de Privacidad

El Responsable no realiza transferencias de datos personales a terceros con fines comerciales. Los conjuntos de datos publicados en `data/publicacion/` bajo licencia **CC BY 4.0** contienen únicamente indicadores estadísticos agregados y datos públicos de unidades económicas previamente disociados y sanitizados.

Cualquier modificación al presente Aviso de Privacidad derivada de actualizaciones legales o cambios técnicos en el observatorio será publicada de forma visible en el archivo `docs/aviso-privacidad.md` del repositorio oficial y enlazada desde el tablero público.

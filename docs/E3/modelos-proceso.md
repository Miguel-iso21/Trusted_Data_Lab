# Modelos de Proceso y Autoevaluación (E3)

**Observatorio Veterinario de Colima · Trusted Data Lab (TecNM 2026)**
**Equipo:** José Miguel Castellanos · Leonardo Rodríguez García

---

## 1. Tabla comparativa de modelos y normas de calidad de procesos

| Modelo / Norma | Origen y ámbito | Enfoque principal | Estructura / Niveles | Aplicación concreta en nuestro observatorio |
|---|---|---|---|---|
| **ISO 9001:2015** | ISO (internacional, multisectorial) | Sistema de gestión de calidad basado en procesos y ciclo PHVA (Planear–Hacer–Verificar–Actuar) | Certificable (cumple / no cumple); no usa niveles de madurez | Trazabilidad de fuentes, control de documentos (`docs/E0..E3`), acciones correctivas documentadas en [`cierre-auditoria.md`](cierre-auditoria.md). |
| **MoProSoft (NMX-I-059-NYCE)** | México (NYCE / SE), diseñado para MiPyMEs y equipos pequeños de software | Procesos de negocio, gestión y operación de software en 3 categorías | 9 procesos en 3 categorías (Alta Dirección, Gerencia, Operación); niveles de capacidad 0 a 5 | Directamente aplicable a un equipo de 2 personas: Administración de Proyectos Específicos (APE) y Desarrollo y Mantenimiento de Software (DMS). |
| **SPICE (ISO/IEC 15504 → ISO/IEC 33000)** | ISO/IEC (internacional) | Marco para evaluar la **capacidad** de procesos de software (base de evaluación de MoProSoft) | Escala de capacidad 0 (Incompleto) a 5 (Innovador) por proceso individual | Sirve como criterio objetivo para calificar la capacidad de nuestros procesos (ejecutado vs. gestionado vs. establecido). |
| **CMMI-DEV (v2.0 / v3.0)** | ISACA / CMMI Institute | Mejora continua de ingeniería y gestión de desarrollo de software a escala organizacional | 5 niveles de madurez (1 Inicial a 5 Optimizado) y áreas de práctica | Aplicamos prácticas de Nivel 2 (Gestionado): REQM, PP, PMC, CM, PPQA, VER y VAL en GitHub + CI. |
| **PSP / TSP** | SEI (Watts Humphrey) | Disciplina **individual** (PSP) y de **equipo autogestionado** (TSP) basada en medición propia | Registro de tiempo, registro de defectos, listas de comprobación y retrospectivas | Implementado desde E0 en `calidad/tiempo-*.csv` y `calidad/defectos-*.csv` para ambos integrantes. |

---

## 2. Autoevaluación frente a MoProSoft (NMX-I-059-NYCE)

Evaluamos los procesos de la categoría de **Operación** y **Gerencia** aplicables a un laboratorio universitario de dos integrantes:

| Proceso MoProSoft | Nivel alcanzado (0–5) | Evidencia real en el repositorio | Brechas concretas para subir al siguiente nivel |
|---|---|---|---|
| **APE · Administración de Proyectos Específicos** | **Nivel 2 (Gestionado)** | Plan por entregas E0–E3, seguimiento de horas en `calidad/tiempo-*.csv`, bitácora de hitos en `docs/relatoria-E*.md`, gestión de riesgos en `docs/plan-sqa.md`. | Estimaciones formales previas de esfuerzo por tarea (plan vs. real) y gestión formal de cambios cuando se migró el experimento de ruta negocio a ruta ingeniería. |
| **DMS · Desarrollo y Mantenimiento de Software** | **Nivel 2 (Gestionado)** | Requerimientos verificables (`docs/requerimientos.md`), arquitectura medallion (`extractores/`, `pipeline/`), pruebas unitarias (43 pruebas), integración continua (`ci.yml`) y control de versiones con tags `e0..e3`. | Formalizar revisión por pares obligatoria mediante *Pull Requests* protegidos en GitHub (en lugar de commits directos a `main`) y pruebas de carga automatizadas en cada release. |
| **GP · Gestión de Proyectos / Calidad (Gerencia)** | **Nivel 1 (Realizado)** | Plan SQA basado en IEEE 730 (`docs/plan-sqa.md`), métricas de fiabilidad (`calidad/fiabilidad.csv`) y cierre de hallazgos (`cierre-auditoria.md`). | Establecer una auditoría externa independiente periódica y métricas históricas multi-proyecto para alcanzar Nivel 3 (Establecido). |

**Nivel global MoProSoft del equipo:** **Nivel 2 (Gestionado)** en Operación (APE y DMS) y **Nivel 1 (Realizado)** en Gerencia.

---

## 3. Autoevaluación frente a CMMI-DEV

| Área de práctica CMMI | Nivel alcanzado | Evidencia en el observatorio | Brecha concreta |
|---|---|---|---|
| **REQM (Gestión de Requerimientos)** | Nivel 2 | [`docs/requerimientos.md`](../requerimientos.md) con criterios verificables y rastreables a pruebas. | Falta matriz bidireccional automatizada entre cada requerimiento y su prueba específica. |
| **PP / PMC (Planeación y Monitoreo)** | Nivel 2 | Cronograma E0–E4, registros de tiempo PSP y relatorías por etapa. | Faltó capturar horas estimadas *antes* de cada sesión para medir desviación exacta por actividad. |
| **CM (Gestión de Configuración)** | Nivel 2 | Git + GitHub, tags inmutables `e0..e3`, `requirements.txt` fijado, `gitleaks` y `pip-audit`. | Proteger la rama `main` con reglas de revisión obligatoria antes de merge. |
| **PPQA (Aseguramiento de Calidad)** | Nivel 2 | [`docs/plan-sqa.md`](../plan-sqa.md), CI en cada push (`ruff`, `pytest --cov`), puerta de calidad Pandera y cierre de auditoría. | Incorporar un revisor externo independiente en cada hito además del rol rotativo de *Quality Lead*. |
| **VER / VAL (Verificación y Validación)** | Nivel 2 | 43 pruebas automáticas, experimento factorial de confirmación (5 vs. 5) y entrevista real con médico veterinario en Colima. | Realizar una segunda sesión de validación en vivo con el veterinario sobre el tablero final (planificada para E4). |

**Nivel de madurez CMMI alcanzado:** **Nivel 2 (Gestionado)** consolidado en las prácticas de ingeniería y configuración, con brechas claras hacia Nivel 3 (Definido) centradas en estandarización de *Pull Requests* y estimaciones formales previas.

# Antecedentes normativos: de ISO/IEC 9126 a SQuaRE, y la ISO 9001

**Observatorio veterinario de Colima · Trusted Data Lab**

## 1. Qué norma mide qué

| Norma | Qué evalúa | Pregunta que responde | Dónde la aplicamos |
|---|---|---|---|
| **ISO/IEC 9126** (1991; partes 1 a 4 entre 2001 y 2004) | Calidad del **producto de software** | ¿El software es bueno? | Antecedente: la sustituyó SQuaRE |
| **ISO/IEC 25010** (2011; revisada en 2023) | Calidad del **producto de software**: modelo sucesor de 9126-1 | ¿El observatorio, como sistema, es bueno? | [`iso25010.md`](iso25010.md) |
| **ISO/IEC 25012** (2008) | Calidad de los **datos** | ¿Los datos que publica son buenos? | [`pipeline/calidad_datos.py`](../../pipeline/calidad_datos.py), [`calidad/iso25012.csv`](../../calidad/iso25012.csv) |
| **ISO 9001** (versión vigente: 2015) | Calidad del **proceso** de la organización | ¿La forma de trabajar produce resultados confiables de manera constante? | Plan SQA, bitácora, registros PSP, auditoría y acciones correctivas |

**La diferencia clave:** 9126 y 25010 miden el **producto**, 25012 mide los **datos** y 9001 mide el
**proceso**. Un observatorio de datos necesita las tres miradas: un buen sistema (25010) puede publicar
datos malos (25012), y ambos pueden salir bien una vez por suerte si no hay un proceso que lo asegure (9001).

## 2. De ISO/IEC 9126 a la familia ISO/IEC 25000 (SQuaRE)

ISO/IEC 9126 tenía cuatro partes: el modelo de calidad (9126-1), las métricas externas (9126-2), las
internas (9126-3) y las de calidad en uso (9126-4). La serie **SQuaRE** (*Systems and software Quality
Requirements and Evaluation*, ISO/IEC 25000) la reemplazó y la reorganizó en divisiones:

| División SQuaRE | Contenido | Antecedente en 9126 |
|---|---|---|
| 2500n · Gestión de la calidad | Guía general y planeación (25000, 25001) | — (nuevo) |
| 2501n · Modelo de calidad | **25010** producto; **25012** datos; 25019 (2023) calidad en uso | 9126-1 (25012 no tenía antecedente) |
| 2502n · Medición | 25022 uso, **25023** producto, **25024** datos | 9126-2, 9126-3 y 9126-4 |
| 2503n · Requisitos de calidad | 25030 | — (nuevo) |
| 2504n · Evaluación | 25040 y siguientes (proceso de evaluación) | ISO/IEC 14598 |

### Cómo cambiaron las características del producto

| ISO/IEC 9126-1 (6 características) | ISO/IEC 25010:2011 (8) | ISO/IEC 25010:2023 | Qué cambió |
|---|---|---|---|
| Funcionalidad | Adecuación funcional | Adecuación funcional | Su subcaracterística *seguridad de acceso* pasó a ser característica propia, e *interoperabilidad* pasó a Compatibilidad |
| — | **Seguridad** | Seguridad | Nueva como característica (confidencialidad, integridad, no repudio, responsabilidad, autenticidad) |
| — | **Compatibilidad** | Compatibilidad | Nueva: junta interoperabilidad (antes en Funcionalidad) y coexistencia (antes en Portabilidad) |
| Fiabilidad | Fiabilidad | Fiabilidad | Agrega *disponibilidad* como subcaracterística |
| Usabilidad | Usabilidad | **Capacidad de interacción** | 2011 agrega accesibilidad y protección contra errores del usuario; 2023 cambia el nombre |
| Eficiencia | **Eficiencia de desempeño** | Eficiencia de desempeño | Agrega *capacidad* (límites máximos) |
| Mantenibilidad | Mantenibilidad | Mantenibilidad | Agrega *modularidad* y *reusabilidad* |
| Portabilidad | Portabilidad | **Flexibilidad** | 2023 cambia el nombre y agrega escalabilidad |
| — | — | **Protección (*safety*)** | Nueva en 2023: que el sistema no ponga en riesgo a personas ni bienes |

**ISO/IEC 25012** es nueva en SQuaRE: 9126 no tenía un modelo de calidad de datos. Define 15
características en tres grupos: **inherentes** (exactitud, completitud, consistencia, credibilidad y
actualidad), **inherentes y dependientes del sistema** (accesibilidad, conformidad, confidencialidad,
eficiencia, precisión, trazabilidad y comprensibilidad) y **dependientes del sistema** (disponibilidad,
portabilidad y recuperabilidad). Medimos 7 de ellas sobre la capa oro.

## 3. ISO 9001:2015 y su enfoque a procesos en nuestro equipo

ISO 9001 no evalúa un software: evalúa el **sistema de gestión de la calidad** de una organización. Su
idea central es el **enfoque a procesos**: entender el trabajo como procesos con entradas, salidas,
controles y responsables, gestionados con el ciclo **Planificar-Hacer-Verificar-Actuar (PHVA)** y con
**pensamiento basado en riesgos**. (Para software existe además la guía ISO/IEC 90003, que explica cómo
aplicar 9001 a proyectos de software.)

| Elemento de ISO 9001 | Cómo se ve en el observatorio | Evidencia |
|---|---|---|
| Enfoque al cliente | Las preguntas salen de la entrevista con un veterinario de Colima | [`docs/E0/propuesta.md`](../E0/propuesta.md) |
| Enfoque a procesos | Proceso de captura con entradas (APIs), salidas (capas plata y oro), controles (puerta de calidad) y registro | `pipeline/`, `calidad/bitacora_capturas.csv` |
| **P**lanificar | Plan SQA con objetivos medibles y riesgos | [`docs/plan-sqa.md`](../plan-sqa.md) |
| **H**acer | Captura diaria automática y pipeline | `.github/workflows/captura.yml` |
| **V**erificar | Integración continua, fiabilidad, ISO 25012 y auditoría cruzada | `ci.yml`, `pipeline/fiabilidad.py`, `pipeline/calidad_datos.py` |
| **A**ctuar | Acciones correctivas de cada hallazgo y defecto | [`docs/E3/cierre-auditoria.md`](../E3/cierre-auditoria.md), `calidad/defectos-*.csv` |
| Pensamiento basado en riesgos | Tabla de riesgos del plan SQA; cuarentena en vez de borrar | `docs/plan-sqa.md` §9 |
| Toma de decisiones basada en evidencia | Modelo elegido por su error en datos no vistos; experimento factorial | `laboratorio/` |
| Mejora continua | Correcciones posteriores documentadas (datos del DENUE, ruta del experimento, fiabilidad) | Relatorías E1 a E3 |
| Información documentada | Todo vive en git: lo que no está en el historial no existe | Repositorio |

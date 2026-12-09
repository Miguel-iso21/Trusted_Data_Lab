# Análisis Multivariado E3 · Perfiles de oferta veterinaria por AGEB urbana en Colima

**Observatorio Veterinario de Colima · Trusted Data Lab (TecNM 2026)**
**Script reproducible:** [`laboratorio/multivariado.py`](../../laboratorio/multivariado.py) · **Salidas:** [`laboratorio/salidas/multivariado/`](../../laboratorio/salidas/multivariado/)

---

## 1. Pregunta analítica (definida en E0)

> **¿Las tres zonas urbanas de Colima (Metropolitana Colima–Villa de Álvarez, Costera Manzanillo y Valle Tecomán–Armería) tienen perfiles distintos de oferta de servicios para mascotas?**

- **Unidad de análisis:** Área Geoestadística Básica (**AGEB**) urbana con oferta registrada en la Capa Oro de INEGI DENUE ([`data/oro/denue_colima_geo.csv`](../../data/oro/denue_colima_geo.csv)).
- **Cobertura:** **240 AGEBs urbanas** distribuidas en las 3 zonas funcionales de E0 (de un total de 271 AGEBs en los 10 municipios de Colima; las 31 AGEBs de *Norte y Periférica* se mantienen en la matriz general pero se excluyen del contraste urbano para respetar el diseño de E0):
  - **Metropolitana Colima–Villa de Álvarez:** $n = 123$ AGEBs.
  - **Valle Tecomán–Armería:** $n = 63$ AGEBs.
  - **Costera Manzanillo:** $n = 54$ AGEBs.

---

## 2. Matriz multivariada (6 variables numéricas) y normalidad

Se construyeron **6 variables numéricas** linealmente independientes por AGEB:

| # | Variable | Descripción operativa | Unidad |
|---|---|---|---|
| 1 | `total_veterinarias` | Clínicas veterinarias para mascotas (SCIAN 541941) en la AGEB | Conteo |
| 2 | `total_pet_shops` | Tiendas de alimento y accesorios para mascotas en la AGEB | Conteo |
| 3 | `pct_micro` | Porcentaje de establecimientos micro (0 a 5 personas) | % (0–100) |
| 4 | `tamano_medio_personal` | Personal promedio estimado (punto medio del estrato DENUE) | Personas |
| 5 | `dist_vet_km` | Distancia geodésica (Haversine) del centroide de la AGEB a la clínica veterinaria más cercana | km |
| 6 | `antiguedad_media_anios` | Antigüedad promedio a nov-2026 a partir de `fecha_alta` en DENUE | Años |

Las matrices completas de covarianzas y correlaciones se encuentran en [`matriz_covarianzas.csv`](../../laboratorio/salidas/multivariado/matriz_covarianzas.csv) y [`matriz_correlaciones.csv`](../../laboratorio/salidas/multivariado/matriz_correlaciones.csv).

### Verificación de normalidad multivariada (Puerta 3)

| Prueba | Estadístico | Valor | $p$-valor | Resultado |
|---|---|---|---|---|
| **Mardia · Asimetría multivariada** | $b_{1,6}$ ($\chi^2$, $gl = 56$) | $b_{1,6} = 61.66$ ($\chi^2 = 2505.99$) | $< 0.0001$ | Rechaza normalidad |
| **Mardia · Curtosis multivariada** | $b_{2,6}$ ($Z$) | $b_{2,6} = 101.47$ ($Z = 42.59$) | $< 0.0001$ | Rechaza normalidad |

La gráfica Q-Q de distancias cuadradas de Mahalanobis ([`qq_mahalanobis.png`](../../laboratorio/salidas/multivariado/qq_mahalanobis.png)) muestra desviación clara en la cola derecha respecto a la referencia $\chi^2_6$, un comportamiento esperado en datos territoriales con conteos discretos y distancias geodésicas asimétricas.

> **Acción de la Puerta 3 (supuestos estadísticos):** Al no cumplirse normalidad multivariada exacta, en el MANOVA se prioriza la **Traza de Pillai** (el estadístico multivariado más robusto ante desviaciones de normalidad y homogeneidad de covarianzas) y se respalda con una **prueba no paramétrica por permutación** (500 permutaciones de las etiquetas de zona sobre la Traza de Pillai).

---

## 3. Análisis de Componentes Principales (PCA)

Debido a que las 6 variables están en unidades heterogéneas (conteos, porcentajes, kilómetros, años y personas), el PCA se calculó sobre la **matriz de correlaciones** (variables estandarizadas con Z-score).

### Varianza explicada y criterio de Kaiser

| Componente | Valor propio ($\lambda$) | Varianza explicada (%) | Varianza acumulada (%) | Nombre de negocio |
|---|---:|---:|---:|---|
| **PC1** | 1.8705 | **31.17 %** | 31.17 % | **Escala y profesionalización de la oferta** |
| **PC2** | 1.2500 | **20.83 %** | **52.01 %** | **Madurez y densidad de tiendas de mascotas** |
| **PC3** | 1.1632 | **19.39 %** | **71.40 %** | **Cobertura clínica veterinaria (acceso)** |
| PC4 | 0.8693 | 14.49 % | 85.88 % | — |
| PC5 | 0.6686 | 11.14 % | 97.03 % | — |
| PC6 | 0.1784 | 2.97 % | 100.00 % | — |

Los tres primeros componentes tienen $\lambda > 1$ y explican **71.40 %** de la varianza total ([`pca_sedimentacion.png`](../../laboratorio/salidas/multivariado/pca_sedimentacion.png)).

### Cargas factoriales e interpretación

| Variable | PC1 (Escala) | PC2 (Madurez/Tiendas) | PC3 (Acceso clínico) |
|---|---:|---:|---:|
| Personal promedio | **+0.9349** | +0.0580 | −0.1747 |
| % microempresas (0–5) | **−0.9279** | −0.0203 | +0.2235 |
| Tiendas de mascotas | −0.0206 | **+0.8082** | +0.0710 |
| Antigüedad media (años) | −0.0555 | **+0.7203** | −0.0751 |
| Clínicas veterinarias | +0.2164 | +0.1889 | **+0.7746** |
| Distancia a vet. cercana (km) | −0.2916 | +0.1964 | **−0.6871** |

- **PC1 (*Escala y profesionalización*):** opone AGEBs con establecimientos más grandes (`+0.935` en personal) contra AGEBs exclusivamente microempresariales (`−0.928` en `% micro`).
- **PC2 (*Madurez y densidad de tiendas*):** agrupa AGEBs con mayor concentración de tiendas/forrajeras (`+0.808`) y negocios más antiguos (`+0.720`).
- **PC3 (*Cobertura clínica*):** opone AGEBs con clínicas veterinarias propias (`+0.775`) contra zonas alejadas de cualquier veterinaria (`−0.687` en distancia).

El biplot interpretado se guarda en [`pca_biplot.png`](../../laboratorio/salidas/multivariado/pca_biplot.png) y la proyección interactiva de las 240 AGEBs se publica en la sección **"¿Cómo es la zona donde está tu clínica?"** de la pestaña **Tu competencia en Colima** de [`tablero/app.py`](../../tablero/app.py).

---

## 4. MANOVA: contraste de las tres zonas urbanas

### Resultados multivariados

| Estadístico | Valor | gl num | gl den | $F$ aprox. | $p$-valor |
|---|---:|---:|---:|---:|---:|
| **Lambda de Wilks** | **0.7828** | 12 | 464.0 | 5.0372 | $6.62 \times 10^{-8}$ |
| **Traza de Pillai** | **0.2221** | 12 | 466.0 | 4.8508 | $1.51 \times 10^{-7}$ |
| Traza de Hotelling–Lawley | 0.2713 | 12 | 357.8 | 5.2294 | $4.03 \times 10^{-8}$ |
| Raíz mayor de Roy | 0.2461 | 6 | 233.0 | 9.5573 | $2.15 \times 10^{-9}$ |
| **Respaldo no paramétrico (Puerta 3)** | Pillai = 0.2221 | — | 500 perm. | — | **$p_{\text{perm}} = 0.0020$** |

Los cuatro estadísticos paramétricos y el respaldo por permutación rechazan $H_0$ ($p < 0.002$): **los vectores de medias de las tres zonas urbanas de Colima son significativamente distintos.**

### ¿Por qué MANOVA no equivale a correr 6 ANOVAs separados?

1. **Control del error Tipo I familiar:** correr 6 ANOVAs independientes a $\alpha = 0.05$ infla la probabilidad de obtener al menos un falso positivo a $\alpha_{\text{fam}} = 1 - (1 - 0.05)^6 = 26.5\%$. Al aplicar corrección de Bonferroni en [`anovas_univariados.csv`](../../laboratorio/salidas/multivariado/anovas_univariados.csv), `total_pet_shops` deja de ser significativa ($p_{\text{Bonf}} = 0.092$), mientras que MANOVA evalúa las 6 respuestas en una sola prueba global a nivel $\alpha = 0.05$.
2. **Aprovechamiento de la covarianza entre respuestas:** MANOVA evalúa combinaciones lineales de las variables (por ejemplo, la relación inversa entre `pct_micro` y `tamano_medio_personal`, o entre `total_veterinarias` y `dist_vet_km`), detectando diferencias de perfil conjunto que los ANOVAs univariados ignoran al tratar cada variable como si fuera independiente.

---

## 5. Perfiles por zona y hallazgo para el cliente

| Zona urbana | AGEBs | Vet./AGEB | Tiendas/AGEB | % Micro | Personal prom. | Dist. vet. (km) | Antigüedad (años) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Metropolitana Colima–V. de Á.** | 123 | **0.59** | 1.52 | 78.0 % | **4.66** | **0.63** | 8.22 |
| **Costera Manzanillo** | 54 | 0.48 | 1.80 | 83.9 % | 3.65 | 0.78 | **7.92** |
| **Valle Tecomán–Armería** | 63 | **0.22** | **2.18** | **95.6 %** | **2.90** | **2.76** | **10.32** |

**Interpretación de negocio:**
- **Colima–Villa de Álvarez** es un mercado maduro, denso y más profesionalizado (clínicas más grandes y a menos de 650 metros en promedio): competir ahí exige diferenciación de especialidad.
- **Manzanillo** presenta un ecosistema intermedio y más joven (7.9 años de antigüedad promedio), en crecimiento comercial.
- **Valle Tecomán–Armería** revela una **brecha clara de cobertura clínica**: concentra más tiendas/forrajeras antiguas por AGEB (2.18), pero tiene **2.6× menos clínicas veterinarias** por AGEB y una distancia promedio a la veterinaria más cercana **4.4× mayor** (2.76 km vs. 0.63 km). Para veterinarias que buscan expandirse o distribuidoras de biológicos/medicamentos, esta zona muestra demanda comercial activa con baja competencia clínica.

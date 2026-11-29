"""Análisis multivariado (E3): Matriz por AGEB, normalidad (Mardia + Mahalanobis), PCA y MANOVA.

Responde la pregunta analítica de E0 para E3:
  ¿Las tres zonas urbanas de Colima (Metropolitana Colima-Villa de Álvarez,
  Costera Manzanillo y Valle Tecomán-Armería) tienen perfiles distintos de
  oferta de servicios para mascotas?

Unidad de análisis: AGEB urbana con oferta registrada en INEGI DENUE (Capa Oro).
Variables numéricas (6):
  1. total_veterinarias      - Clínicas veterinarias (SCIAN 541941) en la AGEB
  2. total_pet_shops         - Tiendas de alimento y accesorios (SCIAN 465312) en la AGEB
  3. pct_micro               - Porcentaje de establecimientos micro (0 a 5 personas)
  4. tamano_medio_personal   - Tamaño promedio estimado de plantilla (punto medio del estrato DENUE)
  5. dist_vet_km             - Distancia geodésica (km) del centroide de la AGEB a la veterinaria más cercana
  6. antiguedad_media_anios  - Antigüedad promedio (años a nov-2026) desde fecha_alta en DENUE

Uso: python -m laboratorio.multivariado
Salidas en laboratorio/salidas/multivariado/.
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.multivariate.manova import MANOVA

from pipeline.config import ORO, RAIZ

SALIDAS = RAIZ / "laboratorio" / "salidas" / "multivariado"

ZONAS_URBANAS_E0 = [
    "Metropolitana Colima-Villa de Álvarez",
    "Costera Manzanillo",
    "Valle Tecomán-Armería",
]

VARS_ANALISIS = [
    "total_veterinarias",
    "total_pet_shops",
    "pct_micro",
    "tamano_medio_personal",
    "dist_vet_km",
    "antiguedad_media_anios",
]

ETIQUETAS_VARS = {
    "total_veterinarias": "Clínicas veterinarias",
    "total_pet_shops": "Tiendas de mascotas",
    "pct_micro": "% microempresas (0-5)",
    "tamano_medio_personal": "Personal promedio",
    "dist_vet_km": "Distancia a vet. cercana (km)",
    "antiguedad_media_anios": "Antigüedad media (años)",
}

ESTRATOS_PUNTO_MEDIO = {
    "0 a 5 personas": 2.5,
    "6 a 10 personas": 8.0,
    "11 a 30 personas": 20.5,
    "31 a 50 personas": 40.5,
    "51 a 100 personas": 75.5,
    "101 a 250 personas": 175.5,
}


def _haversine_min_km(
    lats: np.ndarray, lons: np.ndarray, ref_lats: np.ndarray, ref_lons: np.ndarray
) -> np.ndarray:
    """Distancia geodésica mínima (km) de cada punto (lats, lons) a un conjunto de referencia."""
    r_tierra = 6371.0
    lat1 = np.radians(lats)[:, None]
    lon1 = np.radians(lons)[:, None]
    lat2 = np.radians(ref_lats)[None, :]
    lon2 = np.radians(ref_lons)[None, :]
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = np.sin(dlat / 2.0) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon / 2.0) ** 2
    dist = 2.0 * r_tierra * np.arcsin(np.sqrt(np.clip(a, 0.0, 1.0)))
    return dist.min(axis=1)


def _antiguedad_anios(fecha_alta: pd.Series, anio_ref: float = 2026 + 11 / 12) -> pd.Series:
    """Convierte fecha_alta ('YYYY-MM') a años de antigüedad respecto a noviembre 2026."""
    fechas = pd.to_datetime(fecha_alta.astype(str), format="%Y-%m", errors="coerce")
    anios = anio_ref - (fechas.dt.year + (fechas.dt.month - 0.5) / 12.0)
    return anios.fillna(anios.median()).clip(lower=0.0)


def construir_matriz_ageb(denue_path: Path | None = None) -> pd.DataFrame:
    """Construye la matriz multivariada por AGEB a partir de Capa Oro DENUE."""
    ruta = denue_path or (ORO / "denue_colima_geo.csv")
    df = pd.read_csv(ruta)
    df["ageb_id"] = df["municipio"].astype(str).str.strip() + "-" + df["ageb"].astype(str).str.strip()
    cat = df["categoria_servicio"].astype(str)
    df["es_vet"] = cat.str.contains("Clínica Veterinaria", case=False, na=False).astype(int)
    df["es_pet"] = cat.str.contains("Pet Shop", case=False, na=False).astype(int)
    df["es_estetica"] = cat.str.contains("Estética", case=False, na=False).astype(int)
    df["es_micro"] = (df["estrato_personal"].astype(str) == "0 a 5 personas").astype(int)
    df["personal_est"] = df["estrato_personal"].map(ESTRATOS_PUNTO_MEDIO).fillna(2.5)
    df["antiguedad_anios"] = _antiguedad_anios(df["fecha_alta"])

    agebs = (
        df.groupby(["ageb_id", "municipio", "zona_urbana"], as_index=False)
        .agg(
            total_establecimientos=("id_denue", "count"),
            total_veterinarias=("es_vet", "sum"),
            total_pet_shops=("es_pet", "sum"),
            total_esteticas=("es_estetica", "sum"),
            pct_micro=("es_micro", lambda s: round(100.0 * s.mean(), 2)),
            tamano_medio_personal=("personal_est", "mean"),
            antiguedad_media_anios=("antiguedad_anios", "mean"),
            lat_centro=("latitud", "mean"),
            lon_centro=("longitud", "mean"),
        )
        .sort_values("ageb_id")
        .reset_index(drop=True)
    )

    vets = df[df["es_vet"] == 1]
    agebs["dist_vet_km"] = _haversine_min_km(
        agebs["lat_centro"].to_numpy(),
        agebs["lon_centro"].to_numpy(),
        vets["latitud"].to_numpy(),
        vets["longitud"].to_numpy(),
    )

    for col in ("tamano_medio_personal", "antiguedad_media_anios", "dist_vet_km"):
        agebs[col] = agebs[col].round(4)

    return agebs


def prueba_mardia(x: np.ndarray) -> dict:
    """Prueba de normalidad multivariada de Mardia (asimetría b1p y curtosis b2p)."""
    n, p = x.shape
    xc = x - x.mean(axis=0, keepdims=True)
    s = np.cov(xc, rowvar=False, ddof=0)
    s_inv = np.linalg.pinv(s)
    g = xc @ s_inv @ xc.T

    b1p = float(np.mean(g**3))
    b2p = float(np.mean(np.diag(g) ** 2))

    # Estadístico chi-cuadrada para asimetría (con corrección de muestra pequeña)
    k = ((p + 1) * (n + 1) * (n + 3)) / (n * ((n + 1) * (p + 1) - 6))
    chi2_asim = float(n * k * b1p / 6.0)
    gl_asim = int(p * (p + 1) * (p + 2) // 6)
    p_asim = float(1.0 - stats.chi2.cdf(chi2_asim, df=gl_asim))

    # Estadístico Z para curtosis multivariada
    esp_b2p = p * (p + 2) * (n - 1) / (n + 1)
    var_b2p = 8.0 * p * (p + 2) / n
    z_curt = float((b2p - esp_b2p) / np.sqrt(var_b2p))
    p_curt = float(2.0 * (1.0 - stats.norm.cdf(abs(z_curt))))

    d2 = np.diag(g)
    return {
        "n": int(n),
        "p": int(p),
        "b1p_asimetria": round(b1p, 4),
        "chi2_asimetria": round(chi2_asim, 4),
        "gl_asimetria": gl_asim,
        "p_asimetria": p_asim,
        "b2p_curtosis": round(b2p, 4),
        "z_curtosis": round(z_curt, 4),
        "p_curtosis": p_curt,
        "normal_multivariada": bool(p_asim > 0.05 and p_curt > 0.05),
        "mahalanobis_d2": d2,
    }


def ejecutar_pca(df_urb: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """PCA sobre variables estandarizadas (Z-score) mediante descomposición espectral."""
    x = df_urb[VARS_ANALISIS].to_numpy(dtype=float)
    z = (x - x.mean(axis=0)) / x.std(axis=0, ddof=0)

    corr = np.corrcoef(z, rowvar=False)
    eigvals, eigvecs = np.linalg.eigh(corr)
    orden = np.argsort(eigvals)[::-1]
    eigvals = eigvals[orden]
    eigvecs = eigvecs[:, orden]

    # Orientación determinista de signos (carga positiva dominante)
    for j in range(eigvecs.shape[1]):
        idx_max = int(np.argmax(np.abs(eigvecs[:, j])))
        if eigvecs[idx_max, j] < 0:
            eigvecs[:, j] *= -1.0

    var_exp = eigvals / eigvals.sum()
    var_acum = np.cumsum(var_exp)

    df_var = pd.DataFrame(
        {
            "componente": [f"PC{i + 1}" for i in range(len(eigvals))],
            "valor_propio": np.round(eigvals, 4),
            "varianza_explicada_pct": np.round(100.0 * var_exp, 2),
            "varianza_acumulada_pct": np.round(100.0 * var_acum, 2),
        }
    )

    cargas = eigvecs * np.sqrt(np.maximum(eigvals, 0.0))
    df_cargas = pd.DataFrame(
        cargas,
        index=VARS_ANALISIS,
        columns=[f"PC{i + 1}" for i in range(len(eigvals))],
    ).round(4)
    df_cargas.insert(0, "variable", df_cargas.index)
    df_cargas.insert(1, "etiqueta", df_cargas["variable"].map(ETIQUETAS_VARS))

    scores = z @ eigvecs
    df_scores = df_urb[
        ["ageb_id", "municipio", "zona_urbana", "total_establecimientos", *VARS_ANALISIS]
    ].copy()
    for i in range(3):
        df_scores[f"PC{i + 1}"] = np.round(scores[:, i], 4)

    return df_var, df_cargas.reset_index(drop=True), df_scores


def _traza_pillai(y: np.ndarray, grupos: np.ndarray) -> float:
    """Calcula la traza de Pillai para respaldo por permutación (Puerta 3)."""
    media_global = y.mean(axis=0, keepdims=True)
    h_mat = np.zeros((y.shape[1], y.shape[1]))
    e_mat = np.zeros((y.shape[1], y.shape[1]))
    for g in np.unique(grupos):
        yg = y[grupos == g]
        mg = yg.mean(axis=0, keepdims=True)
        diff_g = mg - media_global
        h_mat += len(yg) * (diff_g.T @ diff_g)
        yc = yg - mg
        e_mat += yc.T @ yc
    t_mat = h_mat + e_mat
    eigvals = np.linalg.eigvals(np.linalg.pinv(t_mat) @ h_mat).real
    return float(np.sum(np.clip(eigvals, 0.0, 1.0)))


def ejecutar_manova(df_urb: pd.DataFrame, n_perm: int = 500) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """MANOVA de una vía comparando las 3 zonas urbanas de E0 + respaldo por permutación."""
    datos = df_urb[["zona_urbana", *VARS_ANALISIS]].copy()
    formula = " + ".join(VARS_ANALISIS) + " ~ C(zona_urbana)"
    res = MANOVA.from_formula(formula, data=datos).mv_test()
    tabla = res.results["C(zona_urbana)"]["stat"].reset_index()
    tabla.columns = ["estadistico", "valor", "num_df", "den_df", "f_value", "p_value"]
    for col in ("valor", "num_df", "den_df", "f_value"):
        tabla[col] = pd.to_numeric(tabla[col], errors="coerce").round(4)
    tabla["p_value"] = pd.to_numeric(tabla["p_value"], errors="coerce")

    # Respaldo no paramétrico (permutación de traza de Pillai) para Puerta 3
    y = datos[VARS_ANALISIS].to_numpy(dtype=float)
    y_std = (y - y.mean(axis=0)) / y.std(axis=0, ddof=0)
    grupos = datos["zona_urbana"].to_numpy()
    pillai_obs = _traza_pillai(y_std, grupos)
    rng = np.random.default_rng(2026)
    mayores = 0
    for _ in range(n_perm):
        g_perm = rng.permutation(grupos)
        if _traza_pillai(y_std, g_perm) >= pillai_obs:
            mayores += 1
    p_perm = float((mayores + 1) / (n_perm + 1))

    # ANOVAs univariados separados (para contrastar con MANOVA y Bonferroni)
    filas_uni = []
    for var in VARS_ANALISIS:
        muestras = [datos.loc[datos["zona_urbana"] == z, var].to_numpy() for z in ZONAS_URBANAS_E0]
        f_stat, p_val = stats.f_oneway(*muestras)
        filas_uni.append(
            {
                "variable": var,
                "etiqueta": ETIQUETAS_VARS[var],
                "f_anova": round(float(f_stat), 4),
                "p_anova": float(p_val),
                "p_bonferroni": min(1.0, float(p_val * len(VARS_ANALISIS))),
                "significativo_005": bool(p_val < 0.05),
                "significativo_bonferroni": bool(p_val * len(VARS_ANALISIS) < 0.05),
            }
        )
    df_uni = pd.DataFrame(filas_uni)

    info_perm = {
        "pillai_observado": round(pillai_obs, 4),
        "n_permutaciones": n_perm,
        "p_permutacion": round(p_perm, 4),
    }
    return tabla, df_uni, info_perm


def _graficar_salidas(
    d2: np.ndarray,
    df_var: pd.DataFrame,
    df_cargas: pd.DataFrame,
    df_scores: pd.DataFrame,
    salidas: Path,
) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    # 1. Q-Q de distancias cuadradas de Mahalanobis
    p = len(VARS_ANALISIS)
    n = len(d2)
    probs = (np.arange(1, n + 1) - 0.5) / n
    q_teo = stats.chi2.ppf(probs, df=p)
    d2_ord = np.sort(d2)

    fig, ax = plt.subplots(figsize=(6.5, 5))
    ax.scatter(q_teo, d2_ord, alpha=0.65, color="#2563eb", edgecolors="white", linewidth=0.4)
    lim = max(q_teo.max(), np.percentile(d2_ord, 98))
    ax.plot([0, lim], [0, lim], "r--", linewidth=1.2, label="Referencia normal multivariada")
    ax.set_xlabel(f"Cuantiles teóricos Chi-cuadrada (gl = {p})")
    ax.set_ylabel("Distancia cuadrada de Mahalanobis (D²)")
    ax.set_title("Gráfica Q-Q de distancias de Mahalanobis (AGEBs urbanas)")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(salidas / "qq_mahalanobis.png", dpi=150)
    plt.close(fig)

    # 2. Gráfica de sedimentación (Scree Plot)
    fig, ax = plt.subplots(figsize=(7, 4.5))
    x = np.arange(1, len(df_var) + 1)
    ax.bar(x, df_var["varianza_explicada_pct"], color="#3b82f6", alpha=0.8, label="Varianza individual (%)")
    ax.plot(
        x,
        df_var["varianza_acumulada_pct"],
        color="#f97316",
        marker="o",
        linewidth=2,
        label="Varianza acumulada (%)",
    )
    ax.axhline(80, color="#64748b", linestyle=":", linewidth=1, label="Referencia 80 %")
    ax.set_xticks(x, df_var["componente"])
    ax.set_ylabel("Porcentaje de varianza (%)")
    ax.set_title("Gráfica de sedimentación (PCA sobre 6 variables estandarizadas)")
    ax.set_ylim(0, 108)
    ax.legend(loc="center right")
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(salidas / "pca_sedimentacion.png", dpi=150)
    plt.close(fig)

    # 3. Biplot PC1 vs PC2
    colores = {
        "Metropolitana Colima-Villa de Álvarez": "#2563eb",
        "Costera Manzanillo": "#10b981",
        "Valle Tecomán-Armería": "#f97316",
    }
    fig, ax = plt.subplots(figsize=(8.5, 6))
    for zona in ZONAS_URBANAS_E0:
        sub = df_scores[df_scores["zona_urbana"] == zona]
        ax.scatter(
            sub["PC1"],
            sub["PC2"],
            label=f"{zona} (n={len(sub)})",
            color=colores[zona],
            alpha=0.65,
            s=38,
            edgecolors="white",
            linewidth=0.4,
        )

    escala = 3.2
    for _, row in df_cargas.iterrows():
        vx, vy = row["PC1"] * escala, row["PC2"] * escala
        ax.arrow(0, 0, vx, vy, color="#1e293b", alpha=0.85, head_width=0.12, length_includes_head=True)
        ax.text(vx * 1.12, vy * 1.12, row["etiqueta"], fontsize=8.5, color="#0f172a", fontweight="bold")

    v1 = df_var.loc[0, "varianza_explicada_pct"]
    v2 = df_var.loc[1, "varianza_explicada_pct"]
    ax.axhline(0, color="#94a3b8", linewidth=0.8)
    ax.axvline(0, color="#94a3b8", linewidth=0.8)
    ax.set_xlabel(f"PC1 ({v1:.1f} % var.) · Escala y profesionalización de la oferta")
    ax.set_ylabel(f"PC2 ({v2:.1f} % var.) · Madurez y densidad de tiendas de mascotas")
    ax.set_title("Biplot PCA · Perfiles multivariados por AGEB urbana en Colima")
    ax.legend(loc="upper right", fontsize=8.5)
    ax.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(salidas / "pca_biplot.png", dpi=150)
    plt.close(fig)


def ejecutar_multivariado(denue_path: Path | None = None, salidas_dir: Path | None = None) -> dict:
    """Ejecuta el flujo completo de análisis multivariado E3 y guarda tablas y gráficas."""
    sal = salidas_dir or SALIDAS
    sal.mkdir(parents=True, exist_ok=True)

    agebs_todos = construir_matriz_ageb(denue_path)
    df_urb = agebs_todos[agebs_todos["zona_urbana"].isin(ZONAS_URBANAS_E0)].reset_index(drop=True)

    # 1. Matrices de covarianzas y correlaciones
    cov = df_urb[VARS_ANALISIS].cov().round(4)
    corr = df_urb[VARS_ANALISIS].corr().round(4)
    df_urb.to_csv(sal / "matriz_ageb_urbana.csv", index=False)
    cov.to_csv(sal / "matriz_covarianzas.csv")
    corr.to_csv(sal / "matriz_correlaciones.csv")

    # 2. Normalidad multivariada (Mardia + Mahalanobis)
    mardia = prueba_mardia(df_urb[VARS_ANALISIS].to_numpy(dtype=float))
    d2 = mardia.pop("mahalanobis_d2")

    # 3. PCA
    df_var, df_cargas, df_scores = ejecutar_pca(df_urb)
    df_var.to_csv(sal / "pca_varianza.csv", index=False)
    df_cargas.to_csv(sal / "pca_cargas.csv", index=False)
    df_scores.to_csv(sal / "pca_agebs.csv", index=False)

    # 4. MANOVA + ANOVAs univariados + respaldo por permutación
    df_manova, df_uni, info_perm = ejecutar_manova(df_urb)
    df_manova.to_csv(sal / "manova_resultados.csv", index=False)
    df_uni.to_csv(sal / "anovas_univariados.csv", index=False)

    # 5. Gráficas
    _graficar_salidas(d2, df_var, df_cargas, df_scores, sal)

    # Resumen por zona
    resumen_zonas = (
        df_urb.groupby("zona_urbana")[VARS_ANALISIS].mean().round(3).reset_index().to_dict("records")
    )

    resumen = {
        "n_agebs_total_colima": int(len(agebs_todos)),
        "n_agebs_urbanas_e0": int(len(df_urb)),
        "conteo_zonas": df_urb["zona_urbana"].value_counts().to_dict(),
        "variables": VARS_ANALISIS,
        "mardia": mardia,
        "pca_var_pc1_pc2_pct": round(float(df_var.loc[1, "varianza_acumulada_pct"]), 2),
        "pca_var_pc1_pc3_pct": round(float(df_var.loc[2, "varianza_acumulada_pct"]), 2),
        "manova": df_manova.to_dict("records"),
        "manova_permutacion": info_perm,
        "resumen_zonas": resumen_zonas,
    }
    with open(sal / "resumen_multivariado.json", "w", encoding="utf-8") as f:
        json.dump(resumen, f, indent=2, ensure_ascii=False)

    return resumen


if __name__ == "__main__":
    r = ejecutar_multivariado()
    print(json.dumps(r, indent=2, ensure_ascii=False))

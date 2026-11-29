"""Medición cuantitativa de optimización del pipeline (E3): Antes vs. Después.

Compara la arquitectura inicial (E1/E2: validación fila por fila + almacenamiento CSV)
contra la arquitectura optimizada (E3: validación vectorizada + Parquet + lectura Parquet en Oro)
sobre copias temporales de los datos reales del observatorio, midiendo:
  1. Tiempo de ejecución (segundos)
  2. Uso de memoria pico (MB vía tracemalloc) y memoria en DataFrame
  3. Tamaño en almacenamiento (KB en Capa Plata)
  4. Reducción de errores (preservación de tipos/esquema al releer Capa Plata y clasificación en puerta)

Uso: python -m laboratorio.optimizacion
Salidas en laboratorio/salidas/optimizacion/.
"""

import json
import tempfile
import time
import tracemalloc
from pathlib import Path

import numpy as np
import pandas as pd

from pipeline import limpieza, oro
from pipeline.config import DENUE_BBOX_COLIMA, DENUE_MUNICIPIOS, DENUE_SECTORES, RAIZ, RANGOS

SALIDAS = RAIZ / "laboratorio" / "salidas" / "optimizacion"
REPETICIONES = 5


def _validar_banxico_antes(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Línea base sin pandera: validación fila por fila (iterrows)."""
    lo, hi = RANGOS["banxico"]
    malos = []
    motivos = []
    for i, row in df.iterrows():
        m = []
        f = str(row.get("fecha", ""))
        if len(f) != 10 or f[4] != "-" or f[7] != "-":
            m.append("fecha")
        if pd.isna(row.get("serie")):
            m.append("serie")
        v = row.get("valor")
        if pd.isna(v) or not (lo <= float(v) <= hi):
            m.append("valor")
        if m:
            malos.append(i)
            motivos.append(" | ".join(m))
    rej = df.loc[malos].copy()
    rej["motivo_rechazo"] = motivos
    return df.drop(index=malos).copy(), rej


def _validar_denue_antes(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Línea base DENUE: validación fila por fila con iterrows."""
    bbox = DENUE_BBOX_COLIMA
    malos = []
    motivos = []
    for i, row in df.iterrows():
        m = []
        if pd.isna(row.get("id_denue")) or str(row.get("id_denue", "")).strip() == "":
            m.append("id_denue")
        if pd.isna(row.get("nombre_comercial")) or str(row.get("nombre_comercial", "")).strip() == "":
            m.append("nombre_comercial")
        lat, lon = row.get("latitud"), row.get("longitud")
        if pd.isna(lat) or pd.isna(lon):
            m.append("coordenadas")
        else:
            try:
                if not (bbox["lat_min"] <= float(lat) <= bbox["lat_max"]):
                    m.append("latitud")
                if not (bbox["lon_min"] <= float(lon) <= bbox["lon_max"]):
                    m.append("longitud")
            except (ValueError, TypeError):
                m.append("coordenadas")
        if str(row.get("municipio", "")).strip() not in DENUE_MUNICIPIOS:
            m.append("municipio")
        if str(row.get("codigo_actividad", "")).strip() not in DENUE_SECTORES:
            m.append("codigo_actividad")
        if m:
            malos.append(i)
            motivos.append(" | ".join(m))
    rej = df.loc[malos].copy()
    rej["motivo_rechazo"] = motivos
    return df.drop(index=malos).copy(), rej


def _correr_antes(df_bmx: pd.DataFrame, df_denue: pd.DataFrame, tmp: Path) -> dict:
    """Simula el flujo original: iterrows + escritura CSV + lectura CSV sin dtype explícito."""
    tracemalloc.start()
    t0 = time.perf_counter()

    ok_bmx, _ = _validar_banxico_antes(df_bmx)
    ok_den, _ = _validar_denue_antes(df_denue)

    p_bmx = tmp / "banxico_antes.csv"
    p_den = tmp / "denue_antes.csv"
    ok_bmx.to_csv(p_bmx, index=False)
    ok_den.to_csv(p_den, index=False)

    # Relectura típica de Capa Plata en CSV (sin esquema preservado)
    r_bmx = pd.read_csv(p_bmx)
    r_den = pd.read_csv(p_den)
    _ = oro.a_mensual(r_bmx)

    dt = time.perf_counter() - t0
    _, pico_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    # Contar errores silenciosos de pérdida de tipo al releer CSV (ej. codigo_actividad como int)
    errores_esquema = 0
    if not pd.api.types.is_string_dtype(r_den["codigo_actividad"]):
        errores_esquema += 1
    if not pd.api.types.is_string_dtype(r_den["id_denue"]):
        errores_esquema += 1
    if not pd.api.types.is_string_dtype(r_bmx["serie"]):
        errores_esquema += 1

    tam_kb = (p_bmx.stat().st_size + p_den.stat().st_size) / 1024
    return {
        "tiempo_s": dt,
        "pico_ram_mb": pico_bytes / (1024 * 1024),
        "disco_kb": tam_kb,
        "errores_esquema_relectura": errores_esquema,
    }


def _correr_despues(df_bmx: pd.DataFrame, df_denue: pd.DataFrame, tmp: Path) -> dict:
    """Flujo optimizado E3: validación vectorizada (Pandera + máscaras) + Parquet + lectura Parquet."""
    tracemalloc.start()
    t0 = time.perf_counter()

    ok_bmx, _ = limpieza.validar(df_bmx, "banxico")
    ok_den, _ = limpieza.validar_denue(df_denue)

    p_bmx = tmp / "banxico_despues.parquet"
    p_den = tmp / "denue_despues.parquet"
    ok_bmx.to_parquet(p_bmx, index=False, compression="snappy")
    ok_den.to_parquet(p_den, index=False, compression="snappy")

    # Relectura desde Parquet: esquema y tipos preservados sin re-parseo
    r_bmx = pd.read_parquet(p_bmx)
    r_den = pd.read_parquet(p_den)
    _ = oro.a_mensual(r_bmx)

    dt = time.perf_counter() - t0
    _, pico_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    errores_esquema = 0
    if not pd.api.types.is_string_dtype(r_den["codigo_actividad"]):
        errores_esquema += 1
    if not pd.api.types.is_string_dtype(r_den["id_denue"]):
        errores_esquema += 1
    if not pd.api.types.is_string_dtype(r_bmx["serie"]):
        errores_esquema += 1

    tam_kb = (p_bmx.stat().st_size + p_den.stat().st_size) / 1024
    return {
        "tiempo_s": dt,
        "pico_ram_mb": pico_bytes / (1024 * 1024),
        "disco_kb": tam_kb,
        "errores_esquema_relectura": errores_esquema,
    }


def medir_optimizacion(
    repeticiones: int = REPETICIONES,
    escalas: tuple[int, ...] = (1, 20),
    guardar: bool = True,
) -> dict:
    if guardar:
        SALIDAS.mkdir(parents=True, exist_ok=True)
    bmx_base = limpieza.cargar_bronce("banxico")
    bmx_base = bmx_base.sort_values("capturado_en").drop_duplicates(["serie", "fecha"], keep="last")
    den_base = limpieza.cargar_bronce("denue")
    den_base = den_base.sort_values("capturado_en").drop_duplicates(["id_denue"], keep="last")

    # Asegurar tipos texto canónicos de bronce antes de medir
    den_base["id_denue"] = den_base["id_denue"].astype(str)
    den_base["codigo_actividad"] = den_base["codigo_actividad"].astype(str)
    bmx_base["serie"] = bmx_base["serie"].astype(str)

    filas = []
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        for escala in escalas:
            df_b = pd.concat([bmx_base] * escala, ignore_index=True)
            df_d = pd.concat([den_base] * escala, ignore_index=True)

            # Calentamiento
            _ = _correr_antes(df_b, df_d, tmp)
            _ = _correr_despues(df_b, df_d, tmp)

            res_antes = [_correr_antes(df_b, df_d, tmp) for _ in range(repeticiones)]
            res_desp = [_correr_despues(df_b, df_d, tmp) for _ in range(repeticiones)]

            pares = (
                ("Antes (CSV + iterrows)", res_antes),
                ("Después (Parquet + vectorizado)", res_desp),
            )
            for nombre, lista in pares:
                filas.append(
                    {
                        "escala": f"{escala}x",
                        "registros_totales": len(df_b) + len(df_d),
                        "configuracion": nombre,
                        "tiempo_medio_s": round(float(np.mean([r["tiempo_s"] for r in lista])), 4),
                        "pico_ram_mb": round(float(np.mean([r["pico_ram_mb"] for r in lista])), 3),
                        "disco_kb": round(float(np.mean([r["disco_kb"] for r in lista])), 2),
                        "errores_esquema_relectura": int(lista[0]["errores_esquema_relectura"]),
                    }
                )

    comp = pd.DataFrame(filas)

    # Calcular porcentajes de mejora para cada escala medida
    resumen = {"comparativa": filas}
    for escala in escalas:
        esc = f"{escala}x"
        a = comp[(comp["escala"] == esc) & (comp["configuracion"].str.startswith("Antes"))].iloc[0]
        d = comp[(comp["escala"] == esc) & (comp["configuracion"].str.startswith("Después"))].iloc[0]
        resumen[f"mejora_{esc}"] = {
            "reduccion_tiempo_pct": round(100 * (1 - d["tiempo_medio_s"] / a["tiempo_medio_s"]), 1),
            "reduccion_ram_pct": round(100 * (1 - d["pico_ram_mb"] / a["pico_ram_mb"]), 1),
            "reduccion_disco_pct": round(100 * (1 - d["disco_kb"] / a["disco_kb"]), 1),
            "errores_esquema_antes": int(a["errores_esquema_relectura"]),
            "errores_esquema_despues": int(d["errores_esquema_relectura"]),
        }

    if guardar:
        comp.to_csv(SALIDAS / "comparativa_antes_despues.csv", index=False)
        with open(SALIDAS / "resumen_optimizacion.json", "w", encoding="utf-8") as f:
            json.dump(resumen, f, indent=2, ensure_ascii=False)
        _graficar(comp, [f"{e}x" for e in escalas])

    print(comp.to_string(index=False))
    return resumen


def _graficar(comp: pd.DataFrame, escalas: list[str] | None = None) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    metricas = [
        ("tiempo_medio_s", "Tiempo de ejecución (s)"),
        ("pico_ram_mb", "Pico de memoria RAM (MB)"),
        ("disco_kb", "Almacenamiento en Plata (KB)"),
    ]
    etiquetas = escalas or ["1x", "20x"]
    x = np.arange(len(etiquetas))
    w = 0.35

    for ax, (col, titulo) in zip(axes, metricas, strict=True):
        antes = [
            comp[(comp["escala"] == e) & (comp["configuracion"].str.startswith("Antes"))][col].iloc[0]
            for e in etiquetas
        ]
        desp = [
            comp[(comp["escala"] == e) & (comp["configuracion"].str.startswith("Después"))][col].iloc[0]
            for e in etiquetas
        ]
        ax.bar(x - w / 2, antes, w, label="Antes (CSV + iterrows)", color="#94a3b8")
        ax.bar(x + w / 2, desp, w, label="Después (Parquet + vectorizado)", color="#2563eb")
        ax.set_xticks(x, etiquetas)
        ax.set_title(titulo)
        ax.grid(axis="y", alpha=0.3)
    axes[0].legend(loc="upper left", fontsize=8)
    fig.suptitle("Optimización medida del pipeline (E3): Antes vs. Después")
    fig.tight_layout()
    fig.savefig(SALIDAS / "optimizacion_antes_despues.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    medir_optimizacion()

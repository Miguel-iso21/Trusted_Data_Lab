"""Calidad de los datos de la capa oro según ISO/IEC 25012, medida (no supuesta).

Solo LEE data/oro/ y data/bronce/; no modifica ningún dato. Escribe calidad/iso25012.csv.

Características medidas por tabla (definiciones del modelo ISO/IEC 25012):
  - completitud   : % de celdas con valor en las columnas obligatorias de la tabla
  - exactitud     : % de registros cuyos valores están en el rango o dominio válido
  - consistencia  : claves sin duplicar, meses sin huecos y totales que cuadran entre tablas
  - credibilidad  : % de registros que vienen de una fuente oficial (INEGI o Banxico)
  - actualidad    : antigüedad del dato más reciente contra el rezago normal de la fuente
  - trazabilidad  : % de registros cuyo archivo de origen existe en la capa bronce
  - conformidad   : % de fechas con el formato acordado (YYYY-MM-DD)

Uso:  python -m pipeline.calidad_datos
"""
from datetime import date

import pandas as pd

from pipeline.config import BRONCE, DENUE_BBOX_COLIMA, DENUE_MUNICIPIOS, DENUE_SECTORES, ORO, RAIZ, RANGOS

SALIDA = RAIZ / "calidad" / "iso25012.csv"
FUENTES_OFICIALES = {"banxico-sie", "inegi-bise", "inegi-denue"}
META_PCT = 95.0  # umbral del Sello TDL para completitud; se usa igual para las demás métricas en %

# Columnas que siempre deben tener valor. Las demás pueden venir vacías por diseño
# (por ejemplo var_pct del primer mes, o número exterior de un local sin número).
OBLIGATORIAS = {
    "usd_mxn_mensual": ["mes", "usd_media", "usd_cierre", "n_obs", "archivo_bronce_origen",
                        "fecha_ingesta", "fuente_origen"],
    "vet_ingresos_mensual": ["mes", "indice_ingresos", "archivo_bronce_origen", "fecha_ingesta",
                             "fuente_origen"],
    "denue_colima_geo": ["id_denue", "nombre_comercial", "codigo_actividad", "estrato_personal",
                         "municipio", "latitud", "longitud", "archivo_bronce_origen", "fecha_ingesta",
                         "fuente_origen"],
}
# Subcarpeta de bronce y rezago normal de publicación (días) de cada tabla.
BRONCE_DE = {"usd_mxn_mensual": "banxico", "vet_ingresos_mensual": "inegi", "denue_colima_geo": "denue"}
REZAGO_DIAS = {"usd_mxn_mensual": 62, "vet_ingresos_mensual": 120, "denue_colima_geo": 2}


def _fila(tabla, caracteristica, metrica, valor, meta, cumple):
    return {"tabla": tabla, "caracteristica": caracteristica, "metrica": metrica,
            "valor": round(float(valor), 2), "meta": meta, "cumple": None if cumple is None else bool(cumple)}


def _pct(serie_bool) -> float:
    return 100.0 * float(serie_bool.mean()) if len(serie_bool) else 0.0


def completitud(df: pd.DataFrame, columnas: list[str]) -> float:
    sub = df[[c for c in columnas if c in df.columns]]
    faltan = [c for c in columnas if c not in df.columns]
    celdas = sub.size + len(df) * len(faltan)
    return 100.0 * float(sub.notna().sum().sum()) / celdas if celdas else 0.0


def meses_continuos(meses: pd.Series) -> bool:
    m = pd.to_datetime(meses).dt.to_period("M").sort_values()
    return bool(len(m) == 0 or (m.iloc[-1] - m.iloc[0]).n + 1 == m.nunique() == len(m))


def evaluar_serie(df: pd.DataFrame, tabla: str, col_valor: str, fuente: str, hoy: date) -> list[dict]:
    lo, hi = RANGOS[fuente]
    filas = [
        _fila(tabla, "completitud", "% celdas con valor en columnas obligatorias",
              completitud(df, OBLIGATORIAS[tabla]), f">= {META_PCT}", None),
        _fila(tabla, "exactitud", f"% de {col_valor} dentro del rango válido [{lo}, {hi}]",
              _pct(df[col_valor].between(lo, hi)), f">= {META_PCT}", None),
        _fila(tabla, "consistencia", "meses sin duplicar y sin huecos (1 = sí)",
              int(meses_continuos(df["mes"])), "1", None),
        _fila(tabla, "conformidad", "% de meses con formato YYYY-MM-DD",
              _pct(df["mes"].astype(str).str.fullmatch(r"\d{4}-\d{2}-\d{2}")), f">= {META_PCT}", None),
    ]
    dias = (pd.Timestamp(hoy) - pd.to_datetime(df["mes"]).max()).days
    filas.append(_fila(tabla, "actualidad", "días desde el último mes publicado",
                       dias, f"<= {REZAGO_DIAS[tabla]}", dias <= REZAGO_DIAS[tabla]))
    return filas


def evaluar_denue(geo: pd.DataFrame, resumen: pd.DataFrame | None, hoy: date) -> list[dict]:
    tabla, b = "denue_colima_geo", DENUE_BBOX_COLIMA
    dentro = geo["latitud"].between(b["lat_min"], b["lat_max"]) & geo["longitud"].between(
        b["lon_min"], b["lon_max"])
    valido = dentro & geo["municipio"].isin(DENUE_MUNICIPIOS) & geo["codigo_actividad"].astype(str).isin(
        DENUE_SECTORES)
    filas = [
        _fila(tabla, "completitud", "% celdas con valor en columnas obligatorias",
              completitud(geo, OBLIGATORIAS[tabla]), f">= {META_PCT}", None),
        _fila(tabla, "exactitud", "% con coordenadas en Colima, municipio y giro SCIAN válidos",
              _pct(valido), f">= {META_PCT}", None),
        _fila(tabla, "consistencia", "id_denue sin duplicar (1 = sí)",
              int(geo["id_denue"].is_unique), "1", None),
    ]
    if resumen is not None:
        cuadra = int(resumen["total_establecimientos"].sum()) == len(geo)
        filas.append(_fila(tabla, "consistencia", "suma del resumen municipal = establecimientos (1 = sí)",
                           int(cuadra), "1", None))
    ultima = pd.to_datetime(geo["fecha_ingesta"], utc=True).max().date()
    dias = max(0, (hoy - ultima).days)  # la captura se fecha en UTC; puede ir un día adelante
    filas.append(_fila(tabla, "actualidad", "días desde la última captura",
                       dias, f"<= {REZAGO_DIAS[tabla]}", dias <= REZAGO_DIAS[tabla]))
    return filas


def evaluar_comunes(df: pd.DataFrame, tabla: str) -> list[dict]:
    """Credibilidad y trazabilidad: aplican igual a todas las tablas con linaje."""
    existentes = {p.name for p in (BRONCE / BRONCE_DE[tabla]).glob("*.csv")}
    return [
        _fila(tabla, "credibilidad", "% de registros de fuente oficial (INEGI/Banxico)",
              _pct(df["fuente_origen"].isin(FUENTES_OFICIALES)), f">= {META_PCT}", None),
        _fila(tabla, "trazabilidad", "% de registros cuyo archivo de origen existe en bronce",
              _pct(df["archivo_bronce_origen"].isin(existentes)), f">= {META_PCT}", None),
    ]


def medir(hoy: date | None = None) -> pd.DataFrame:
    hoy = hoy or date.today()
    filas: list[dict] = []
    usd = pd.read_csv(ORO / "usd_mxn_mensual.csv")
    vet = pd.read_csv(ORO / "vet_ingresos_mensual.csv")
    filas += evaluar_serie(usd, "usd_mxn_mensual", "usd_media", "banxico", hoy)
    filas += evaluar_comunes(usd, "usd_mxn_mensual")
    filas += evaluar_serie(vet, "vet_ingresos_mensual", "indice_ingresos", "inegi", hoy)
    filas += evaluar_comunes(vet, "vet_ingresos_mensual")
    if (ORO / "denue_colima_geo.csv").exists():
        geo = pd.read_csv(ORO / "denue_colima_geo.csv", dtype={"codigo_actividad": str})
        ruta_res = ORO / "denue_resumen_municipal.csv"
        resumen = pd.read_csv(ruta_res) if ruta_res.exists() else None
        filas += evaluar_denue(geo, resumen, hoy)
        filas += evaluar_comunes(geo, "denue_colima_geo")
    tabla = pd.DataFrame(filas)
    # Las métricas en % cumplen con >= META_PCT; las de 1/0, con 1.
    sin_eval = tabla["cumple"].isna()
    es_pct = tabla["meta"].astype(str).str.startswith(">=")
    tabla.loc[sin_eval & es_pct, "cumple"] = tabla["valor"] >= META_PCT
    tabla.loc[sin_eval & ~es_pct, "cumple"] = tabla["valor"] == 1
    tabla["cumple"] = tabla["cumple"].astype(bool)
    return tabla


def completitud_global(tabla: pd.DataFrame) -> float:
    """Promedio de la completitud (columnas obligatorias) de las tablas de oro."""
    return float(tabla.loc[tabla["caracteristica"] == "completitud", "valor"].mean())


def completitud_todas_las_columnas() -> tuple[dict[str, float], float]:
    """% de celdas con valor contando TODAS las columnas (también las opcionales).

    Devuelve el valor por tabla y el global ponderado por número de celdas; es la cifra que se
    reporta en la solicitud del Sello TDL (docs/E3/sello-tdl.md).
    """
    por_tabla, con_valor, total = {}, 0, 0
    for ruta in sorted(ORO.glob("*.csv")):
        if ruta.stem == "diccionario_oro":
            continue
        df = pd.read_csv(ruta)
        por_tabla[ruta.stem] = 100.0 * float(df.notna().sum().sum()) / df.size if df.size else 0.0
        con_valor += int(df.notna().sum().sum())
        total += df.size
    return por_tabla, (100.0 * con_valor / total if total else 0.0)


if __name__ == "__main__":
    t = medir()
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    t.to_csv(SALIDA, index=False)
    print(t.to_string(index=False))
    print(f"\nCompletitud de la capa oro (columnas obligatorias): {completitud_global(t):.2f} %")
    por_tabla, ponderada = completitud_todas_las_columnas()
    for nombre, valor in por_tabla.items():
        print(f"  {nombre}: {valor:.2f} % de celdas con valor (todas las columnas)")
    print(f"Completitud global, todas las columnas, ponderada por celdas: {ponderada:.2f} % "
          f"(meta >= {META_PCT} %)")
    print(f"Métricas que cumplen: {int(t['cumple'].sum())} de {len(t)}")

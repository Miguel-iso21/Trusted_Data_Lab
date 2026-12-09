"""Pruebas de la medición ISO/IEC 25012 con tablas pequeñas de resultado conocido."""
from datetime import date

import pandas as pd

from pipeline import calidad_datos as cd


def _serie(meses, valores):
    return pd.DataFrame({
        "mes": meses, "indice_ingresos": valores, "archivo_bronce_origen": "x.csv",
        "fecha_ingesta": "2026-12-01T00:00:00+00:00", "fuente_origen": "inegi-bise",
    })


def _por(filas, caracteristica):
    return next(f for f in filas if f["caracteristica"] == caracteristica)


def test_completitud_cuenta_celdas_vacias_y_columnas_faltantes():
    df = pd.DataFrame({"a": [1, None], "b": [1, 2]})
    assert cd.completitud(df, ["a", "b"]) == 75.0
    assert cd.completitud(df, ["a", "b", "c"]) == 50.0  # la columna c no existe: cuenta como vacía


def test_meses_continuos_detecta_huecos_y_duplicados():
    assert cd.meses_continuos(pd.Series(["2026-01-01", "2026-02-01", "2026-03-01"]))
    assert not cd.meses_continuos(pd.Series(["2026-01-01", "2026-03-01"]))
    assert not cd.meses_continuos(pd.Series(["2026-01-01", "2026-01-01"]))


def test_serie_mide_exactitud_y_actualidad():
    df = _serie(["2026-08-01", "2026-09-01"], [120.0, 900.0])  # 900 fuera de [10, 500]
    filas = cd.evaluar_serie(df, "vet_ingresos_mensual", "indice_ingresos", "inegi", date(2026, 12, 9))
    assert _por(filas, "exactitud")["valor"] == 50.0
    assert _por(filas, "consistencia")["valor"] == 1
    assert _por(filas, "actualidad")["valor"] == 99 and _por(filas, "actualidad")["cumple"]


def test_denue_detecta_coordenadas_fuera_y_resumen_que_no_cuadra():
    geo = pd.DataFrame({
        "id_denue": ["1", "2"], "municipio": ["Colima", "Colima"], "codigo_actividad": ["541941", "541941"],
        "latitud": [19.24, 19.43], "longitud": [-103.72, -99.13],  # el segundo está en CDMX
        "fecha_ingesta": ["2026-12-09T00:00:00+00:00"] * 2,
    })
    resumen = pd.DataFrame({"total_establecimientos": [3]})
    filas = cd.evaluar_denue(geo, resumen, date(2026, 12, 9))
    assert _por(filas, "exactitud")["valor"] == 50.0
    cuadra = [f for f in filas if "resumen" in f["metrica"]][0]
    assert cuadra["valor"] == 0


def test_medicion_real_de_la_capa_oro_cumple_el_sello():
    tabla = cd.medir()
    assert set(tabla["caracteristica"]) >= {"completitud", "exactitud", "consistencia", "credibilidad",
                                            "actualidad", "trazabilidad"}
    assert cd.completitud_global(tabla) >= cd.META_PCT

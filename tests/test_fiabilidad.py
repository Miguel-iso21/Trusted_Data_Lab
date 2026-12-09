"""Pruebas del calculo de MTBF, MTTR y disponibilidad con bitacoras sinteticas."""
from datetime import UTC, datetime

import pandas as pd

from pipeline.fiabilidad import medir


def _bitacora(eventos):
    return pd.DataFrame(
        [{"timestamp_utc": t, "fuente": f, "estado": e} for t, f, e in eventos]
    )


def test_una_falla_reparada():
    # 4 dias diarios, una falla el dia 2 reparada 2 h despues
    b = _bitacora([
        ("2026-11-01T14:00:00+00:00", "x", "ok"),
        ("2026-11-02T14:00:00+00:00", "x", "falla"),
        ("2026-11-02T16:00:00+00:00", "x", "ok"),
        ("2026-11-04T14:00:00+00:00", "x", "ok"),
    ])
    r = medir(b).iloc[0]
    assert r["fallas"] == 1 and r["tasa_exito"] == 0.75
    assert r["mttr_horas"] == 2.0
    assert r["mtbf_horas"] == 70.0  # 72 h observadas - 2 h caida
    assert abs(r["disponibilidad"] - 70 / 72) < 1e-4


def test_sin_fallas_disponibilidad_total():
    b = _bitacora([
        ("2026-11-01T14:00:00+00:00", "x", "ok"),
        ("2026-11-02T14:00:00+00:00", "x", "ok"),
    ])
    r = medir(b).iloc[0]
    assert r["fallas"] == 0 and r["disponibilidad"] == 1.0
    assert pd.isna(r["mtbf_horas"]) and pd.isna(r["mttr_horas"])


def test_separa_por_fuente():
    b = _bitacora([
        ("2026-11-01T14:00:00+00:00", "a", "ok"),
        ("2026-11-01T14:00:00+00:00", "b", "falla"),
    ])
    assert sorted(medir(b)["fuente"]) == ["a", "b"]


def test_excluye_capturas_del_denue_anteriores_a_los_datos_reales():
    b = _bitacora([
        ("2026-11-23T20:00:00+00:00", "inegi-denue", "ok"),  # lista escrita a mano: no cuenta
        ("2026-11-27T20:00:00+00:00", "inegi-denue", "ok"),
        ("2026-11-28T20:00:00+00:00", "inegi-denue", "ok"),
    ])
    r = medir(b).iloc[0]
    assert r["ejecuciones"] == 2 and r["desde_utc"].startswith("2026-11-27")


def test_cobertura_diaria_cuenta_dias_sin_ejecucion():
    b = _bitacora([
        ("2026-11-28T20:00:00+00:00", "x", "ok"),
        ("2026-11-29T20:00:00+00:00", "x", "ok"),
        ("2026-12-01T20:00:00+00:00", "x", "ok"),  # el 30 no corrió
    ])
    r = medir(b).iloc[0]
    assert r["dias_con_captura"] == 3 and r["dias_periodo"] == 4 and r["cobertura_diaria"] == 0.75


def test_ventana_de_ultimos_dias():
    b = _bitacora([
        ("2026-11-01T20:00:00+00:00", "x", "falla"),
        ("2026-12-05T20:00:00+00:00", "x", "ok"),
        ("2026-12-08T20:00:00+00:00", "x", "ok"),
    ])
    r = medir(b, ultimos_dias=14, hoy=datetime(2026, 12, 9, tzinfo=UTC)).iloc[0]
    assert r["ejecuciones"] == 2 and r["fallas"] == 0

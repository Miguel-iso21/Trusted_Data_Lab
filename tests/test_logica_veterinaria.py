"""Pruebas unitarias de la lógica de decisión para clínicas veterinarias (tablero)."""

from datetime import date

import pandas as pd
import pytest

from tablero.logica_veterinaria import (
    calcular_estacionalidad_mensual,
    calcular_punto_reorden,
    evaluar_presion_dolar,
    resumir_competencia_local,
)


def _serie_vet_ejemplo() -> pd.DataFrame:
    fechas = pd.date_range("2024-01-01", periods=24, freq="MS")
    valores = [92, 93, 100, 99, 100, 103, 104, 104, 105, 97, 100, 110] * 2
    return pd.DataFrame({"mes": fechas, "indice_ingresos": valores})


def test_calcular_estacionalidad_devuelve_12_meses_con_notas():
    est = calcular_estacionalidad_mensual(_serie_vet_ejemplo())
    assert len(est) == 12
    assert est["nota_colima"].notna().all()
    assert est.loc[est["mes_num"] == 12, "temporada"].iloc[0] == "Alta"
    assert est.loc[est["mes_num"] == 1, "temporada"].iloc[0] == "Baja"


def test_evaluar_presion_dolar_clasifica_niveles():
    usd_alto = pd.DataFrame({"usd_media": [17.0] * 11 + [18.5], "var_pct": [0.0] * 11 + [8.8]})
    assert evaluar_presion_dolar(usd_alto)["nivel"] == "Alta"

    usd_est = pd.DataFrame({"usd_media": [17.5] * 12, "var_pct": [0.2] * 12})
    assert evaluar_presion_dolar(usd_est)["nivel"] == "Estable"

    usd_fav = pd.DataFrame({"usd_media": [18.5] * 11 + [17.0], "var_pct": [0.0] * 11 + [-8.1]})
    assert evaluar_presion_dolar(usd_fav)["nivel"] == "Favorable"


def _est_plana():
    """Estacionalidad sin variación, salvo septiembre +10 % (como en el histórico nacional)."""
    est = pd.DataFrame({"mes_num": range(1, 13), "var_vs_media_pct": [0.0] * 12, "nota_colima": ["-"] * 12})
    est.loc[est["mes_num"] == 9, "var_vs_media_pct"] = 10.0
    return est


USD_ESTABLE = {"nivel": "Estable", "diff_12m_pct": 0.0}


def _reorden(hoy, existencia, consumo_semanal=7, dias_entrega=3, categoria="Medicamentos generales"):
    return calcular_punto_reorden(
        hoy=hoy,
        existencia=existencia,
        consumo_semanal=consumo_semanal,
        dias_entrega=dias_entrega,
        categoria_insumo=categoria,
        estacionalidad=_est_plana(),
        presion_usd=USD_ESTABLE,
        pct_importado=0,
    )


def test_punto_reorden_calcula_fecha_de_pedido():
    # 1 unidad/día, entrega 3 días, colchón 3 -> punto de reorden 6; con 20 unidades pide en 14 días.
    r = _reorden(date(2026, 5, 4), existencia=20)
    assert r["punto_reorden"] == 6.0 and r["stock_seguridad"] == 3.0
    assert r["fecha_pedido"] == date(2026, 5, 18) and r["fecha_agotamiento"] == date(2026, 5, 24)
    assert r["semaforo"] == "verde" and r["cantidad_sugerida"] == 7


def test_punto_reorden_amarillo_dentro_de_la_semana():
    r = _reorden(date(2026, 5, 4), existencia=10)  # pide en 4 días
    assert r["semaforo"] == "amarillo" and r["fecha_pedido"] == date(2026, 5, 8)
    assert "viernes 8 de mayo" in r["veredicto"]


def test_punto_reorden_rojo_si_se_acaba_antes_de_la_entrega():
    r = _reorden(date(2026, 5, 4), existencia=2)  # se acaba en 2 días; el pedido tarda 3
    assert r["semaforo"] == "rojo" and r["fecha_pedido"] == date(2026, 5, 4)
    assert r["cantidad_sugerida"] == 7 + 3 + 3 - 2  # ciclo + entrega + colchón - existencia


def test_septiembre_no_sube_en_colima_y_antiparasitarios_si_en_lluvias():
    base = _reorden(date(2026, 9, 7), existencia=30)
    assert base["factor_temporada"] == 1.0  # se ignora el +10 % nacional en mes flojo local
    pulgas = _reorden(date(2026, 7, 6), existencia=30, categoria="Antiparasitarios (pulgas y garrapatas)")
    assert pulgas["factor_temporada"] == 1.15


def test_punto_reorden_rechaza_consumo_cero():
    with pytest.raises(ValueError):
        _reorden(date(2026, 5, 4), existencia=10, consumo_semanal=0)


def test_resumir_competencia_local_cuenta_categorias():
    df = pd.DataFrame(
        {
            "categoria_servicio": [
                "Clínica Veterinaria para Mascotas",
                "Tienda de Alimentos y Accesorios (Pet Shop)",
                "Estética, Hotel y Cuidado de Mascotas",
            ],
            "estrato_personal": ["0 a 5 personas", "0 a 5 personas", "6 a 10 personas"],
        }
    )
    res = resumir_competencia_local(df)
    assert res["total"] == 3
    assert res["clinicas"] == 1
    assert res["tiendas"] == 1
    assert res["esteticas"] == 1
    assert res["pct_micro"] == 66.7

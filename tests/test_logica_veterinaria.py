"""Pruebas unitarias de la lógica de decisión para clínicas veterinarias (tablero)."""

import pandas as pd

from tablero.logica_veterinaria import (
    calcular_estacionalidad_mensual,
    evaluar_presion_dolar,
    recomendar_resurtido,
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


def test_recomendar_resurtido_semaforo_rojo_y_verano_antiparasitarios():
    est = calcular_estacionalidad_mensual(_serie_vet_ejemplo())
    usd_est = {"nivel": "Estable", "diff_12m_pct": 0.0}

    critico = recomendar_resurtido(
        mes_num=5,
        gasto_semanal_mxn=5000.0,
        dias_inventario=4,
        dias_entrega=3,
        pct_importado=20,
        categoria_insumo="Medicamentos generales",
        estacionalidad=est,
        presion_usd=usd_est,
    )
    assert critico["semaforo"] == "rojo"
    assert critico["riesgo_desabasto"] is True
    assert critico["pedido_sugerido_mxn"] > 5000.0

    verano = recomendar_resurtido(
        mes_num=7,
        gasto_semanal_mxn=5000.0,
        dias_inventario=20,
        dias_entrega=4,
        pct_importado=20,
        categoria_insumo="Antiparasitarios (pulgas y garrapatas)",
        estacionalidad=est,
        presion_usd=usd_est,
    )
    assert verano["semaforo"] == "amarillo"
    assert verano["factor_sugerido"] >= 1.15
    assert verano["pedido_sugerido_mxn"] > 5000.0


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

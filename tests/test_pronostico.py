"""Pruebas del laboratorio estadistico de pronostico (E1) sin fuga de prueba."""

import numpy as np
import pandas as pd

from laboratorio import pronostico


def test_pronostico_main_serie_sintetica_y_sin_fuga(tmp_path):
    fechas = pd.date_range("2022-01-01", periods=48, freq="MS")
    t = np.arange(48, dtype=float)
    valores = 100.0 + 0.4 * t + 5.0 * np.sin(2.0 * np.pi * t / 12.0)
    archivo = tmp_path / "vet_sintetica.csv"
    pd.DataFrame({"mes": fechas, "indice_ingresos": valores}).to_csv(archivo, index=False)

    salidas = tmp_path / "salidas"
    pronostico.main(archivo, "indice_ingresos", salidas_dir=salidas)

    comp = pd.read_csv(salidas / "comparacion_modelos.csv")
    assert len(comp) == 4
    assert comp[["MAE", "RMSE", "MAPE"]].notna().all().all()

    fut = pd.read_csv(salidas / "pronostico.csv")
    assert len(fut) == 6
    assert (fut["inferior_95"] <= fut["mean"]).all()
    assert (fut["mean"] <= fut["superior_95"]).all()

    assert (salidas / "dickey_fuller.csv").exists()
    assert (salidas / "residuos.csv").exists()

"""Pruebas de la entrega E3: optimización medida, publicación de dataset curado y licencia."""

import pandas as pd

from laboratorio.optimizacion import medir_optimizacion
from pipeline.publicar import publicar_dataset


def test_publicar_dataset_genera_paquete_y_licencia(tmp_path):
    """Verifica que el dataset curado se publique con Parquet, CSV, GeoJSON, diccionario y licencia."""
    res = publicar_dataset(pub_dir=tmp_path)
    assert res["series_mensuales"] >= 200
    esperados = [
        "observatorio_vet_series_mensuales.csv",
        "observatorio_vet_series_mensuales.parquet",
        "observatorio_vet_denue_colima.csv",
        "observatorio_vet_denue_colima.parquet",
        "observatorio_vet_denue_colima.geojson",
        "observatorio_vet_resumen_municipal.csv",
        "diccionario_datos.csv",
        "LICENSE",
    ]
    for nombre in esperados:
        assert (tmp_path / nombre).exists(), f"Falta archivo publicado: {nombre}"

    lic = (tmp_path / "LICENSE").read_text(encoding="utf-8")
    assert "Creative Commons Attribution 4.0" in lic

    # Verificar que Parquet publicado conserva tipos sin nulos en linaje
    df_pq = pd.read_parquet(tmp_path / "observatorio_vet_series_mensuales.parquet")
    assert df_pq["archivo_bronce_origen"].notna().all()
    assert df_pq["fecha_ingesta"].notna().all()


def test_optimizacion_medida_reduce_errores_y_tiempo():
    """Verifica que el benchmark de optimización E3 genera métricas válidas y 0 errores de esquema."""
    res = medir_optimizacion(repeticiones=2, escalas=(1, 10), guardar=False)
    assert res["mejora_1x"]["errores_esquema_despues"] == 0
    assert res["mejora_10x"]["errores_esquema_despues"] == 0
    assert res["mejora_10x"]["reduccion_tiempo_pct"] > 50.0
    assert res["mejora_10x"]["reduccion_disco_pct"] > 50.0

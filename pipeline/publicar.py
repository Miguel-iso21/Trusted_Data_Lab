"""Publicación del dataset curado de la Capa Oro para terceros bajo licencia abierta CC BY 4.0.

Genera un paquete autocontenido en `data/publicacion/` listo para descarga o consumo externo:
  - observatorio_vet_series_mensuales.csv / .parquet (ingresos veterinarios + tipo de cambio FIX)
  - observatorio_vet_denue_colima.csv / .parquet / .geojson (directorio geoespacial sin datos personales)
  - observatorio_vet_resumen_municipal.csv (indicadores agregados por municipio de Colima)
  - diccionario_datos.csv (metadatos y linaje)
  - LICENSE (Creative Commons Atribución 4.0 Internacional)

Uso: python -m pipeline.publicar
"""

import shutil
from pathlib import Path

import pandas as pd

from pipeline.config import ORO, RAIZ

PUBLICACION = RAIZ / "data" / "publicacion"

TEXTO_LICENCIA = """Creative Commons Attribution 4.0 International (CC BY 4.0)

Observatorio Veterinario de Colima · Trusted Data Lab (TecNM 2026)
Autores: José Miguel Castellanos, Leonardo Rodríguez García

Usted es libre de:
- Compartir: copiar y redistribuir el material en cualquier medio o formato.
- Adaptar: remezclar, transformar y construir a partir del material para cualquier propósito,
  incluso comercialmente.

Bajo los siguientes términos:
- Atribución: Debe dar crédito de manera adecuada al equipo de Trusted Data Lab (TecNM) y citar
  las fuentes primarias oficiales (INEGI BISE, INEGI DENUE y Banco de México SIE), brindar un
  enlace a la licencia e indicar si se han realizado cambios.

Texto legal completo: https://creativecommons.org/licenses/by/4.0/legalcode.es
"""


def publicar_dataset(oro_dir: Path | None = None, pub_dir: Path | None = None) -> dict:
    """Empaqueta las tablas de Capa Oro en data/publicacion/ con licencia abierta."""
    src = oro_dir or ORO
    dst = pub_dir or PUBLICACION
    dst.mkdir(parents=True, exist_ok=True)

    # 1. Integrar series mensuales (ingresos veterinarios + tipo de cambio FIX) por mes
    vet = pd.read_csv(src / "vet_ingresos_mensual.csv")
    usd = pd.read_csv(src / "usd_mxn_mensual.csv")
    series = pd.merge(
        vet,
        usd[["mes", "usd_media", "usd_cierre", "n_obs", "var_pct", "usd_z", "usd_minmax"]],
        on="mes",
        how="left",
    )
    series.to_csv(dst / "observatorio_vet_series_mensuales.csv", index=False)
    series.to_parquet(dst / "observatorio_vet_series_mensuales.parquet", index=False, compression="snappy")

    resumen = {"series_mensuales": len(series)}

    # 2. Directorio geoespacial DENUE curado (sin datos personales)
    denue_csv = src / "denue_colima_geo.csv"
    if denue_csv.exists():
        denue = pd.read_csv(denue_csv)
        denue.to_csv(dst / "observatorio_vet_denue_colima.csv", index=False)
        denue.to_parquet(dst / "observatorio_vet_denue_colima.parquet", index=False, compression="snappy")
        resumen["denue_colima"] = len(denue)

    denue_geo = src / "denue_colima_geo.geojson"
    if denue_geo.exists():
        shutil.copy2(denue_geo, dst / "observatorio_vet_denue_colima.geojson")

    resumen_muni = src / "denue_resumen_municipal.csv"
    if resumen_muni.exists():
        shutil.copy2(resumen_muni, dst / "observatorio_vet_resumen_municipal.csv")

    # 3. Diccionario de datos y licencia abierta CC BY 4.0
    dic = src / "diccionario_oro.csv"
    if dic.exists():
        shutil.copy2(dic, dst / "diccionario_datos.csv")

    (dst / "LICENSE").write_text(TEXTO_LICENCIA, encoding="utf-8")
    return resumen


if __name__ == "__main__":
    res = publicar_dataset()
    print(f"Dataset publicado en {PUBLICACION}: {res}")

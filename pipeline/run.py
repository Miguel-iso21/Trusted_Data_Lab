"""Corre bronce -> plata -> oro para todas las fuentes. Falla (exit 1) si la puerta rechaza demasiado."""

import sys

from pipeline import limpieza, manifiesto, oro, publicar
from pipeline.config import BRONCE

MAX_RECHAZO = 0.05  # objetivo de calidad: <= 5% de registros en cuarentena


def ejecutar_pipeline(
    fuentes: list[str] | None = None,
    max_rechazo: float = MAX_RECHAZO,
    publicar_datos: bool = True,
) -> int:
    """Ejecuta limpieza -> oro -> manifiesto SHA-256 -> publicacion. Devuelve 0 si cumple rechazo."""
    peor = 0.0
    lista_fuentes = fuentes or ["banxico", "inegi"]
    if fuentes is None and (BRONCE / "denue").exists():
        lista_fuentes.append("denue")

    for fuente in lista_fuentes:
        r = limpieza.ejecutar(fuente)
        tasa = r["filas_cuarentena"] / max(r["filas_plata"] + r["filas_cuarentena"], 1)
        print(f"[{fuente}] tasa de rechazo: {tasa:.2%}")
        peor = max(peor, tasa)

    oro.ejecutar()
    manifiesto.generar_manifiesto()
    if publicar_datos:
        publicar.publicar_dataset()
    return 0 if peor <= max_rechazo else 1


if __name__ == "__main__":
    sys.exit(ejecutar_pipeline())

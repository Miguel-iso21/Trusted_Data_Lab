"""Manifiesto criptográfico SHA-256 de linaje Oro -> Plata -> Bronce (integridad de capas)."""

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path

from pipeline.config import BRONCE, ORO, PLATA

EXTENSIONES = {".csv", ".parquet", ".geojson"}


def _sha256(ruta: Path) -> str:
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(65536), b""):
            h.update(bloque)
    return h.hexdigest()


def _escanear_capa(carpeta: Path) -> dict[str, dict]:
    registros: dict[str, dict] = {}
    if not carpeta.exists():
        return registros
    for ruta in sorted(carpeta.rglob("*")):
        if ruta.is_file() and ruta.suffix.lower() in EXTENSIONES:
            rel = ruta.relative_to(carpeta).as_posix()
            registros[rel] = {
                "sha256": _sha256(ruta),
                "bytes": ruta.stat().st_size,
            }
    return registros


def generar_manifiesto(
    bronce: Path = BRONCE,
    plata: Path = PLATA,
    oro: Path = ORO,
) -> dict:
    """Genera oro/manifiesto_linaje.json con huellas SHA-256 de Bronce, Plata y Oro."""
    oro.mkdir(parents=True, exist_ok=True)
    manifiesto = {
        "generado_en_utc": datetime.now(UTC).isoformat(timespec="seconds"),
        "capas": {
            "bronce": _escanear_capa(bronce),
            "plata": _escanear_capa(plata),
            "oro": _escanear_capa(oro),
        },
    }
    destino = oro / "manifiesto_linaje.json"
    destino.write_text(json.dumps(manifiesto, indent=2, ensure_ascii=False), encoding="utf-8")
    return manifiesto


def verificar_manifiesto(
    bronce: Path = BRONCE,
    plata: Path = PLATA,
    oro: Path = ORO,
) -> list[str]:
    """Verifica que los archivos en Bronce, Plata y Oro coincidan con el manifiesto."""
    destino = oro / "manifiesto_linaje.json"
    if not destino.exists():
        return ["Falta data/oro/manifiesto_linaje.json"]

    manifiesto = json.loads(destino.read_text(encoding="utf-8"))
    errores: list[str] = []
    carpetas = {"bronce": bronce, "plata": plata, "oro": oro}
    for capa, carpeta in carpetas.items():
        esperados = manifiesto.get("capas", {}).get(capa, {})
        for rel, meta in esperados.items():
            ruta = carpeta / rel
            if not ruta.exists():
                errores.append(f"[{capa}] archivo faltante: {rel}")
                continue
            if _sha256(ruta) != meta["sha256"]:
                errores.append(f"[{capa}] SHA-256 distinto: {rel}")
    return errores


if __name__ == "__main__":
    m = generar_manifiesto()
    conteos = {k: len(v) for k, v in m["capas"].items()}
    print(f"Manifiesto generado: {conteos}")

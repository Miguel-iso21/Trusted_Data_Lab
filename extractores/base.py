"""Extractor etico: respeta robots.txt, se identifica y no satura sitios."""

import csv
import os
import time
import urllib.robotparser
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlparse

import requests

from pipeline.config import BITACORA

CONTACTO = os.environ.get("TDL_CONTACTO", "23460372@colima.tecnm.mx")
UA = f"TDL-Observatorio/1.0 (proyecto academico; contacto: {CONTACTO})"


def registrar_bitacora(
    fuente: str,
    estado: str,
    filas: int,
    segundos: float,
    error: str = "",
    bitacora: Path = BITACORA,
) -> None:
    """Registra el resultado de una ejecucion de captura en la bitacora CSV."""
    bitacora.parent.mkdir(parents=True, exist_ok=True)
    nuevo = not bitacora.exists()
    with open(bitacora, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if nuevo:
            w.writerow(["timestamp_utc", "fuente", "estado", "filas", "segundos", "error"])
        ahora = datetime.now(UTC).isoformat(timespec="seconds")
        w.writerow([ahora, fuente, estado, filas, round(segundos, 2), error])


class ExtractorEtico:
    def __init__(self, pausa=1.5):
        self.pausa = pausa  # segundos minimos entre peticiones al mismo dominio
        self.robots = {}
        self.ultimo = {}
        self.sesion = requests.Session()
        self.sesion.headers["User-Agent"] = UA

    def _reglas(self, url):
        p = urlparse(url)
        base = f"{p.scheme}://{p.netloc}"
        if base not in self.robots:
            rp = urllib.robotparser.RobotFileParser(base + "/robots.txt")
            try:
                rp.read()
            except OSError:
                rp.parse([])  # sin robots.txt accesible: sin restricciones declaradas
            self.robots[base] = rp
        return self.robots[base]

    def get(self, url, intentos=3, **kwargs):
        reglas = self._reglas(url)
        if not reglas.can_fetch(UA, url):
            raise PermissionError(f"robots.txt no permite {url}")
        dominio = urlparse(url).netloc
        pausa = max(self.pausa, reglas.crawl_delay(UA) or 0)
        espera = pausa - (time.time() - self.ultimo.get(dominio, 0))
        if espera > 0:
            time.sleep(espera)
        for i in range(intentos):
            try:
                r = self.sesion.get(url, timeout=30, **kwargs)
            except (requests.ConnectionError, requests.Timeout):
                if i < intentos - 1:
                    time.sleep(pausa * 2**i)
                continue
            self.ultimo[dominio] = time.time()
            if r.status_code == 429 or r.status_code >= 500:
                if i < intentos - 1:
                    time.sleep(pausa * 2**i)  # espera exponencial ante saturacion
                continue
            r.raise_for_status()
            return r
        raise RuntimeError(f"Sin respuesta valida de {url} tras {intentos} intentos")

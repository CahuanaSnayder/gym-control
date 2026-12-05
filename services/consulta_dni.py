"""Consulta de nombres y apellidos por DNI usando la API de Decolecta (RENIEC)."""

import json
import os
import re
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from config import DNI_API_URL, DNI_TOKEN_PATH


def _leer_token() -> str:
    token = os.environ.get("GYM_DNI_TOKEN", "").strip()
    if not token and DNI_TOKEN_PATH.exists():
        token = DNI_TOKEN_PATH.read_text(encoding="utf-8-sig").strip()
    if not token:
        raise ValueError("Falta el token de la API: péguelo en el archivo token_dni.txt.")
    return token


def consultar_dni(dni: str) -> tuple[str, str]:
    """Devuelve (nombres, apellidos). Lanza ValueError si no se puede consultar."""
    if not re.fullmatch(r"[0-9]{8}", dni):
        raise ValueError("El DNI debe tener 8 dígitos.")

    peticion = Request(f"{DNI_API_URL}?numero={dni}", headers={
        "Authorization": f"Bearer {_leer_token()}",
        "Accept": "application/json",
        "User-Agent": "GymControl/1.0",
    })
    try:
        with urlopen(peticion, timeout=8) as respuesta:
            datos = json.loads(respuesta.read().decode("utf-8"))
    except HTTPError as e:
        if e.code in (401, 403):
            raise ValueError("La API rechazó el token. Revise token_dni.txt.") from e
        if e.code == 404:
            raise ValueError("No se encontraron datos para ese DNI.") from e
        if e.code == 429:
            raise ValueError("Se alcanzó el límite de consultas de la API.") from e
        raise ValueError(f"No se pudo consultar el DNI (error {e.code}).") from e
    except (URLError, TimeoutError, OSError) as e:
        raise ValueError("Sin conexión con la API. Revise su internet.") from e
    except ValueError as e:
        raise ValueError("La API devolvió una respuesta no válida.") from e

    if not isinstance(datos, dict):
        raise ValueError("La API devolvió una respuesta no válida.")
    nombres = str(datos.get("first_name") or "").strip()
    apellidos = " ".join(
        str(datos.get(clave) or "").strip()
        for clave in ("first_last_name", "second_last_name")
    ).strip()
    if not nombres or not apellidos:
        raise ValueError("No se encontraron datos para ese DNI.")
    return nombres.title(), apellidos.title()

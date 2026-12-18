"""Descarga series del SIE de Banxico y las guarda como CSV en data/raw."""

import csv
import os
import sys
from datetime import date
from pathlib import Path

import requests

# Series a descargar: ID de Banxico -> nombre corto del indicador
SERIES = {
    "SF43718": "tipo_cambio_fix",
    "SF43783": "tiie_28",
    "SF61745": "tasa_objetivo",
    "SP1": "inpc",
}
FECHA_INICIO = "2015-01-01"
URL = "https://www.banxico.org.mx/SieAPIRest/service/v1/series/{ids}/datos/{inicio}/{fin}"
SALIDA = Path("data/raw/banxico_series.csv")


def descargar_series(token: str, inicio: str, fin: str) -> list[dict]:
    """Consulta la API del SIE y regresa la lista de series con sus datos.

    Args:
        token: Token de consulta de Banxico.
        inicio: Fecha inicial en formato AAAA-MM-DD.
        fin: Fecha final en formato AAAA-MM-DD.

    Returns:
        Lista de series tal como las entrega la API.
    """
    url = URL.format(ids=",".join(SERIES), inicio=inicio, fin=fin)
    respuesta = requests.get(url, headers={"Bmx-Token": token}, timeout=60)
    respuesta.raise_for_status()
    return respuesta.json()["bmx"]["series"]


def a_filas(series: list[dict]) -> list[dict]:
    """Convierte la respuesta anidada de la API en filas planas.

    Args:
        series: Lista de series regresada por descargar_series.

    Returns:
        Una fila por cada dato, con id_serie, indicador, fecha y dato como texto.
    """
    filas = []
    for serie in series:
        for registro in serie.get("datos", []):
            filas.append({
                "id_serie": serie["idSerie"],
                "indicador": SERIES[serie["idSerie"]],
                "fecha": registro["fecha"],
                "dato": registro["dato"],
            })
    return filas


def main() -> None:
    token = os.environ.get("BANXICO_TOKEN")
    if not token:
        sys.exit("Falta la variable BANXICO_TOKEN. Revisa tu archivo .env y direnv.")

    series = descargar_series(token, FECHA_INICIO, date.today().isoformat())
    filas = a_filas(series)

    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    Path("data/db").mkdir(parents=True, exist_ok=True)
    with SALIDA.open("w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=["id_serie", "indicador", "fecha", "dato"])
        escritor.writeheader()
        escritor.writerows(filas)

    print(f"{len(filas)} registros guardados en {SALIDA}")


if __name__ == "__main__":
    main()
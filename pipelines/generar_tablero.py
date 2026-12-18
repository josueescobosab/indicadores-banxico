"""Genera un tablero HTML interactivo con los indicadores de Banxico a partir del mart de dbt."""

import os
from datetime import date
from pathlib import Path

import duckdb
import plotly.graph_objects as go

DB = os.environ.get("DB", "data/db/banxico.duckdb")
SALIDA = Path("sitio/index.html")
REPO = "https://github.com/josueescobosab/indicadores-banxico"


def leer_mart() -> dict[str, list]:
    """Lee mart_indicadores_mensuales y regresa un diccionario de columnas.

    Returns:
        Diccionario con una lista de valores por columna, ordenado por mes.
    """
    consulta = """
        select mes, tipo_cambio_fix, tipo_cambio_promedio_movil_3m,
               tasa_objetivo, inflacion_anual, tasa_real_ex_post
        from main.mart_indicadores_mensuales
        order by mes
    """
    with duckdb.connect(DB, read_only=True) as con:
        filas = con.execute(consulta).fetchall()
    columnas = ["mes", "tipo_cambio", "tipo_cambio_movil", "tasa_objetivo", "inflacion", "tasa_real"]
    return {col: [fila[i] for fila in filas] for i, col in enumerate(columnas)}


def grafica_tipo_cambio(datos: dict) -> go.Figure:
    """Tipo de cambio FIX mensual con su promedio móvil de 3 meses."""
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=datos["mes"], y=datos["tipo_cambio"], name="Promedio mensual"))
    fig.add_trace(go.Scatter(x=datos["mes"], y=datos["tipo_cambio_movil"], name="Promedio móvil 3 meses",
                             line={"dash": "dot"}))
    fig.update_layout(title="Tipo de cambio FIX", yaxis_title="Pesos por dólar")
    return fig


def grafica_tasas(datos: dict) -> go.Figure:
    """Tasa objetivo de Banxico contra la inflación anual."""
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=datos["mes"], y=datos["tasa_objetivo"], name="Tasa objetivo"))
    fig.add_trace(go.Scatter(x=datos["mes"], y=datos["inflacion"], name="Inflación anual"))
    fig.update_layout(title="Tasa objetivo e inflación anual", yaxis_title="Porcentaje")
    return fig


def grafica_tasa_real(datos: dict) -> go.Figure:
    """Tasa de interés real ex post: tasa objetivo menos inflación anual."""
    fig = go.Figure(go.Bar(x=datos["mes"], y=datos["tasa_real"], name="Tasa real"))
    fig.update_layout(title="Tasa de interés real ex post", yaxis_title="Puntos porcentuales")
    return fig


def main() -> None:
    datos = leer_mart()
    figuras = [grafica_tipo_cambio(datos), grafica_tasas(datos), grafica_tasa_real(datos)]

    partes = []
    for i, fig in enumerate(figuras):
        fig.update_layout(template="plotly_white", height=420, hovermode="x unified",
                          margin={"l": 50, "r": 20, "t": 60, "b": 40})
        partes.append(fig.to_html(full_html=False, include_plotlyjs="cdn" if i == 0 else False))

    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Indicadores de Banxico</title>
<style>
  body {{ font-family: system-ui, sans-serif; max-width: 1000px; margin: 0 auto; padding: 24px; color: #222; }}
  p {{ color: #555; }}
</style>
</head>
<body>
<h1>Indicadores económicos de Banxico</h1>
<p>Actualizado el {date.today().isoformat()}. Fuente: Sistema de Información Económica (SIE) de Banxico.
El mes en curso es parcial y la inflación del último mes aparece cuando el INEGI publica el INPC.</p>
{"".join(partes)}
<p>Código: <a href="{REPO}">{REPO}</a></p>
</body>
</html>
"""
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text(html, encoding="utf-8")
    print(f"Tablero generado en {SALIDA}")


if __name__ == "__main__":
    main()
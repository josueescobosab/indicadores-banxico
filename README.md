# Indicadores económicos de Banxico

[![Pipeline](https://github.com/josueescobosab/indicadores-banxico/actions/workflows/pipeline.yml/badge.svg)](https://github.com/josueescobosab/indicadores-banxico/actions/workflows/pipeline.yml)

**Tablero en vivo:** https://josueescobosab.github.io/indicadores-banxico/

Pipeline de datos automatizado que extrae series del Sistema de Información Económica (SIE) de Banxico, las transforma con dbt y publica un tablero interactivo. Se actualiza solo cada día hábil con GitHub Actions.

## Arquitectura

```
API SIE de Banxico ──► Python (requests) ──► CSV ──► dbt + DuckDB ──► Plotly ──► GitHub Pages
     extracción                                  staging → intermediate → mart     tablero
```

| Etapa | Herramienta | Archivo |
|---|---|---|
| Extracción | Python + `requests`, token como secret | `pipelines/extraer_banxico.py` |
| Transformación y tests | dbt Core + DuckDB | `models/`, `tests/` |
| Visualización | Plotly | `pipelines/generar_tablero.py` |
| Orquestación | GitHub Actions (cron, PR y manual) | `.github/workflows/pipeline.yml` |

## Series

| Serie SIE | Indicador | Frecuencia |
|---|---|---|
| SF43718 | Tipo de cambio FIX (pesos por dólar) | diaria |
| SF43783 | TIIE a 28 días | diaria |
| SF61745 | Tasa objetivo de Banxico | diaria |
| SP1 | INPC (Índice Nacional de Precios al Consumidor) | mensual |

Periodo: enero de 2015 a la fecha.

## Modelos de dbt

- **`stg_banxico__series`** (staging): convierte fechas `dd/mm/aaaa` a `date` y valores a número; crea una llave única por serie y fecha.
- **`int_indicadores_mensuales`** (intermediate): promedia cada serie por mes y pasa de formato largo a ancho, con una columna por indicador.
- **`mart_indicadores_mensuales`** (mart): calcula la inflación anual, la variación mensual del tipo de cambio, su promedio móvil de 3 meses y la tasa de interés real ex post con funciones de ventana (`lag`, `avg() over`).

Calidad de datos: 11 tests de dbt (unicidad, no nulos, valores aceptados y un test singular que revisa que la inflación esté en un rango razonable). El workflow corre `dbt build` en cada pull request y la rama `main` está protegida: no se puede hacer merge si falla.

## Decisiones de diseño

- **Promedio mensual, no cierre de mes:** las series diarias se resumen con el promedio del mes, que refleja mejor el nivel del periodo que el último dato.
- **Inflación anual con `lag(12)`:** compara el INPC con el del mismo mes del año anterior. Supone que no faltan meses en la serie; el modelo intermedio tiene un test de unicidad por mes.
- **Tasa real ex post aproximada:** `tasa_objetivo - inflacion_anual`. Es la resta simple, no la fórmula de Fisher exacta, y usa inflación observada, no esperada.
- **Mes en curso parcial:** el promedio del mes actual cambia cada día y el INEGI publica el INPC con rezago, así que la inflación del último mes aparece vacía hasta que hay dato.
- **ELT:** el CSV se guarda tal como llega (todo como texto) y la limpieza ocurre en dbt, para que cada transformación quede versionada y probada.

## Cómo reproducirlo

Requisitos: [uv](https://docs.astral.sh/uv/) y un token gratuito del SIE de Banxico.

```bash
git clone https://github.com/josueescobosab/indicadores-banxico.git
cd indicadores-banxico
uv sync

# Crea un archivo .env con tu token (no se sube al repo):
# BANXICO_TOKEN=tu_token
set -a; source .env; set +a
export DB="$PWD/data/db/banxico.duckdb"

uv run python pipelines/extraer_banxico.py
uv run dbt build
uv run python pipelines/generar_tablero.py   # genera sitio/index.html
```

## Autor

Josué Escobosa · [GitHub](https://github.com/josueescobosab) · [LinkedIn](https://www.linkedin.com/in/josue-escobosa-50967a283)
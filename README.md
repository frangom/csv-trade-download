# Binance CSV Downloader

Aplicación web para descargar histórico de velas (OHLCV) desde [api.binance.com](https://api.binance.com) y exportarlo como CSV listo para análisis de datos.

## Características

- Selección de activo, temporalidad y rango de fechas
- Paginación automática (sin límite de velas)
- Vista previa de los datos descargados
- Métricas rápidas: precio apertura/cierre y cambio porcentual
- Exportación directa a CSV

## Instalación

```bash
git clone https://github.com/frangom/csv-trade-download.git
cd csv-trade-download
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Uso

```bash
streamlit run app.py
```

Abre http://localhost:8501 en el navegador, rellena el formulario y descarga el CSV.

## Temporalidades disponibles

`1m` `3m` `5m` `15m` `30m` `1h` `2h` `4h` `6h` `8h` `12h` `1d` `3d` `1w` `1M`

## Columnas del CSV

| Columna | Descripción |
|---|---|
| `open_time` | Timestamp de apertura (UTC) |
| `open` | Precio de apertura |
| `high` | Precio máximo |
| `low` | Precio mínimo |
| `close` | Precio de cierre |
| `volume` | Volumen en activo base |
| `close_time` | Timestamp de cierre (UTC) |
| `quote_asset_volume` | Volumen en activo cotizado |
| `num_trades` | Número de operaciones |
| `taker_buy_base_volume` | Volumen comprador taker (base) |
| `taker_buy_quote_volume` | Volumen comprador taker (cotizado) |

## Requisitos

- Python 3.8+
- Conexión a internet (acceso a api.binance.com)

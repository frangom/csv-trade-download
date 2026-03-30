"""
Binance OHLCV CSV Downloader
Descarga datos de klines de api.binance.com con paginación automática.
"""

import requests
import pandas as pd
from datetime import datetime, timezone
from typing import Optional

BASE_URL = "https://api.binance.com/api/v3/klines"
MAX_LIMIT = 1000  # Máximo permitido por Binance por request

COLUMNS = [
    "open_time",
    "open",
    "high",
    "low",
    "close",
    "volume",
    "close_time",
    "quote_asset_volume",
    "num_trades",
    "taker_buy_base_volume",
    "taker_buy_quote_volume",
    "ignore",
]

INTERVAL_MS = {
    "1m": 60_000,
    "3m": 180_000,
    "5m": 300_000,
    "15m": 900_000,
    "30m": 1_800_000,
    "1h": 3_600_000,
    "2h": 7_200_000,
    "4h": 14_400_000,
    "6h": 21_600_000,
    "8h": 28_800_000,
    "12h": 43_200_000,
    "1d": 86_400_000,
    "3d": 259_200_000,
    "1w": 604_800_000,
    "1M": 2_592_000_000,
}


def validate_symbol(symbol: str) -> bool:
    """Verifica que el símbolo existe en Binance."""
    url = "https://api.binance.com/api/v3/exchangeInfo"
    resp = requests.get(url, params={"symbol": symbol.upper()}, timeout=10)
    return resp.status_code == 200


def fetch_klines(
    symbol: str,
    interval: str,
    start_ms: int,
    end_ms: int,
    progress_callback=None,
) -> pd.DataFrame:
    """
    Descarga todos los klines entre start_ms y end_ms con paginación.
    progress_callback(current, total) se llama en cada batch.
    """
    symbol = symbol.upper()
    all_rows = []
    current_start = start_ms
    interval_duration = INTERVAL_MS[interval]
    total_candles = (end_ms - start_ms) // interval_duration
    fetched = 0

    while current_start < end_ms:
        params = {
            "symbol": symbol,
            "interval": interval,
            "startTime": current_start,
            "endTime": end_ms,
            "limit": MAX_LIMIT,
        }
        resp = requests.get(BASE_URL, params=params, timeout=30)
        resp.raise_for_status()
        data = resp.json()

        if not data:
            break

        all_rows.extend(data)
        fetched += len(data)

        if progress_callback:
            progress_callback(fetched, max(fetched, total_candles))

        # Siguiente batch empieza justo después del último close_time
        last_close_time = data[-1][6]
        current_start = last_close_time + 1

        # Si recibimos menos de MAX_LIMIT, no hay más datos
        if len(data) < MAX_LIMIT:
            break

    if not all_rows:
        return pd.DataFrame(columns=COLUMNS)

    df = pd.DataFrame(all_rows, columns=COLUMNS)
    df.drop(columns=["ignore"], inplace=True)

    # Convertir tipos
    numeric_cols = [
        "open", "high", "low", "close", "volume",
        "quote_asset_volume", "taker_buy_base_volume", "taker_buy_quote_volume",
    ]
    df[numeric_cols] = df[numeric_cols].astype(float)
    df["num_trades"] = df["num_trades"].astype(int)

    # Convertir timestamps a datetime UTC
    df["open_time"] = pd.to_datetime(df["open_time"], unit="ms", utc=True)
    df["close_time"] = pd.to_datetime(df["close_time"], unit="ms", utc=True)

    return df


def to_ms(dt: datetime) -> int:
    """Convierte datetime a milisegundos UNIX."""
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return int(dt.timestamp() * 1000)

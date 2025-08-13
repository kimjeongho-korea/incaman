from __future__ import annotations

from typing import List

import pandas as pd
from loguru import logger
import ccxt


def fetch_ohlcv_df(
    client: ccxt.Exchange,
    symbol: str,
    timeframe: str,
    limit: int = 200,
) -> pd.DataFrame:
    logger.debug(
        f"Fetching OHLCV: symbol={symbol}, timeframe={timeframe}, limit={limit}"
    )
    ohlcv: List[List[float]] = client.fetch_ohlcv(symbol=symbol, timeframe=timeframe, limit=limit)
    if not ohlcv:
        raise RuntimeError("Empty OHLCV response")

    df = pd.DataFrame(
        ohlcv,
        columns=["timestamp", "open", "high", "low", "close", "volume"],
    )
    df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms", utc=True)
    df.set_index("timestamp", inplace=True)
    return df
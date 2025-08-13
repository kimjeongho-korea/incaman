import os
from dataclasses import dataclass
from dotenv import load_dotenv


def _to_bool(value: str | None, default: bool) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "t", "yes", "y", "on"}


def _to_int(value: str | None, default: int) -> int:
    try:
        return int(value) if value is not None else default
    except ValueError:
        return default


def _to_float(value: str | None, default: float) -> float:
    try:
        return float(value) if value is not None else default
    except ValueError:
        return default


@dataclass
class Config:
    exchange_id: str
    symbol: str
    timeframe: str
    limit_candles: int
    fast_sma: int
    slow_sma: int
    position_size_usdt: float
    risk_per_trade: float
    use_testnet: bool
    dry_run: bool
    loop_interval_sec: int
    api_key: str | None
    api_secret: str | None


def load_config() -> Config:
    load_dotenv(override=False)

    exchange_id = os.getenv("EXCHANGE", "binance").strip()
    symbol = os.getenv("SYMBOL", "BTC/USDT").strip()
    timeframe = os.getenv("TIMEFRAME", "1m").strip()
    limit_candles = _to_int(os.getenv("LIMIT_CANDLES"), 200)
    fast_sma = _to_int(os.getenv("FAST_SMA"), 10)
    slow_sma = _to_int(os.getenv("SLOW_SMA"), 20)
    position_size_usdt = _to_float(os.getenv("POSITION_SIZE_USDT"), 50.0)
    risk_per_trade = _to_float(os.getenv("RISK_PER_TRADE"), 0.01)
    use_testnet = _to_bool(os.getenv("USE_TESTNET"), False)
    dry_run = _to_bool(os.getenv("DRY_RUN"), True)
    loop_interval_sec = _to_int(os.getenv("LOOP_INTERVAL_SEC"), 60)

    api_key = os.getenv("API_KEY") or None
    api_secret = os.getenv("API_SECRET") or None

    return Config(
        exchange_id=exchange_id,
        symbol=symbol,
        timeframe=timeframe,
        limit_candles=limit_candles,
        fast_sma=fast_sma,
        slow_sma=slow_sma,
        position_size_usdt=position_size_usdt,
        risk_per_trade=risk_per_trade,
        use_testnet=use_testnet,
        dry_run=dry_run,
        loop_interval_sec=loop_interval_sec,
        api_key=api_key,
        api_secret=api_secret,
    )
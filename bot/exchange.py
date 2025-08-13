from __future__ import annotations

from typing import Optional

from loguru import logger
import ccxt


def _instantiate_exchange(exchange_id: str, params: Optional[dict] = None) -> ccxt.Exchange:
    if not hasattr(ccxt, exchange_id):
        raise ValueError(f"Unsupported exchange id: {exchange_id}")
    exchange_class = getattr(ccxt, exchange_id)
    return exchange_class(params or {})


def create_public_client(exchange_id: str, use_testnet: bool) -> ccxt.Exchange:
    client = _instantiate_exchange(
        exchange_id,
        {
            "enableRateLimit": True,
        },
    )
    # Enable sandbox/testnet if available
    try:
        client.set_sandbox_mode(bool(use_testnet))
    except Exception as exc:  # noqa: BLE001
        logger.debug(f"Sandbox mode not supported or failed for {exchange_id}: {exc}")
    return client


def create_private_client(
    exchange_id: str,
    api_key: str,
    api_secret: str,
    use_testnet: bool,
) -> ccxt.Exchange:
    client = _instantiate_exchange(
        exchange_id,
        {
            "enableRateLimit": True,
            "apiKey": api_key,
            "secret": api_secret,
        },
    )
    try:
        client.set_sandbox_mode(bool(use_testnet))
    except Exception as exc:  # noqa: BLE001
        logger.debug(f"Sandbox mode not supported or failed for {exchange_id}: {exc}")
    return client
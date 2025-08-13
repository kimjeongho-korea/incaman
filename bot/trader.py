from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from loguru import logger

from .config import Config
from .exchange import create_public_client, create_private_client
from .data import fetch_ohlcv_df
from .strategy import generate_sma_crossover_signal


@dataclass
class TradeDecision:
    signal: int  # -1 sell, 0 hold, 1 buy
    price: float
    amount: float
    side: Optional[str]


class Trader:
    def __init__(self, config: Config) -> None:
        self.config = config
        self.public_client = create_public_client(config.exchange_id, use_testnet=config.use_testnet)
        self.private_client = None
        if not config.dry_run and config.api_key and config.api_secret:
            self.private_client = create_private_client(
                config.exchange_id, config.api_key, config.api_secret, config.use_testnet
            )

    def _compute_amount(self, price: float) -> float:
        usdt = max(self.config.position_size_usdt, 1.0)
        amount = usdt / max(price, 1e-9)
        return float(round(amount, 6))

    def analyze(self) -> TradeDecision:
        df = fetch_ohlcv_df(
            client=self.public_client,
            symbol=self.config.symbol,
            timeframe=self.config.timeframe,
            limit=self.config.limit_candles,
        )
        signal = generate_sma_crossover_signal(df, self.config.fast_sma, self.config.slow_sma)
        last_close = float(df["close"].iloc[-1])
        side = "buy" if signal == 1 else ("sell" if signal == -1 else None)
        amount = self._compute_amount(last_close) if side else 0.0
        return TradeDecision(signal=signal, price=last_close, amount=amount, side=side)

    def execute(self, decision: TradeDecision) -> None:
        if decision.side is None:
            logger.info("No trade signal. Holding position.")
            return

        msg = f"Signal {decision.signal}: {decision.side.upper()} {decision.amount} {self.config.symbol.split('/')[0]} @ {decision.price}"
        if self.config.dry_run or self.private_client is None:
            logger.info(f"[DRY-RUN] {msg}")
            return

        logger.info(f"Placing order: {msg}")
        try:
            order = self.private_client.create_order(
                symbol=self.config.symbol,
                type="market",
                side=decision.side,
                amount=decision.amount,
            )
            logger.info(f"Order placed: {order}")
        except Exception as exc:  # noqa: BLE001
            logger.error(f"Order failed: {exc}")

    def run_once(self) -> None:
        decision = self.analyze()
        self.execute(decision)
from __future__ import annotations

import argparse
import time

from loguru import logger

from bot.config import load_config
from bot.trader import Trader


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Simple BTC auto-trading bot (SMA crossover)")
    parser.add_argument("--once", action="store_true", help="Run a single analyze/execute cycle and exit")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = load_config()

    logger.remove()
    logger.add(lambda msg: print(msg, end=""), level="INFO")

    logger.info(
        f"Starting bot: exchange={config.exchange_id}, symbol={config.symbol}, timeframe={config.timeframe}, dry_run={config.dry_run}"
    )

    trader = Trader(config)

    if args.once:
        trader.run_once()
        return

    while True:
        trader.run_once()
        time.sleep(max(config.loop_interval_sec, 5))


if __name__ == "__main__":
    main()
from __future__ import annotations

import pandas as pd


def add_sma_columns(df: pd.DataFrame, fast_window: int, slow_window: int) -> pd.DataFrame:
    df = df.copy()
    df[f"sma_{fast_window}"] = df["close"].rolling(window=fast_window, min_periods=fast_window).mean()
    df[f"sma_{slow_window}"] = df["close"].rolling(window=slow_window, min_periods=slow_window).mean()
    return df


def generate_sma_crossover_signal(df: pd.DataFrame, fast_window: int, slow_window: int) -> int:
    if len(df) < max(fast_window, slow_window) + 1:
        return 0

    df = add_sma_columns(df, fast_window, slow_window)

    fast = df.iloc[-2:][f"sma_{fast_window}"]
    slow = df.iloc[-2:][f"sma_{slow_window}"]

    prev_fast, curr_fast = fast.iloc[0], fast.iloc[1]
    prev_slow, curr_slow = slow.iloc[0], slow.iloc[1]

    crossed_up = prev_fast <= prev_slow and curr_fast > curr_slow
    crossed_down = prev_fast >= prev_slow and curr_fast < curr_slow

    if crossed_up:
        return 1
    if crossed_down:
        return -1
    return 0
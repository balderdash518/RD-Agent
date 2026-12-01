"""run 4_csi300_r2 loop 11 (accepted)
factor: RangeScaledReversal_5D
description: [Reversal Factor] A 5-day return reversal factor scaled by the previous day's intraday range relative to close. The negative of the 5-day cumulative close-to-close return is multiplied by the prior day's (high-low)/close ratio. This conditions mean-reversion on recent price-path smoothness: when the prior day's range was wide (high volatility), the factor magnitude shrinks, avoiding exposure to sharp sell-offs (falling knives); when the range was narrow (smooth path), the reversal signal is amplified. High values indicate a recent decline in a calm price environment (expected to rebound), low values indicate recent gains with low volatility (expected to reverse).
formulation: \text{RSR}_{t} = -\left( \prod_{i=0}^{4} \frac{$close_{t-i}}{$close_{t-i-1}} - 1 \right) \cdot \frac{1}{\frac{$high_{t-1} - $low_{t-1}}{$close_{t-1} + \epsilon} + \epsilon}
"""
import pandas as pd
import numpy as np

def calculate_RangeScaledReversal_5D():
    df = pd.read_hdf("daily_pv.h5", key="data")
    df = df.sort_index()

    close = df["$close"]
    high = df["$high"]
    low = df["$low"]

    # 5-day cumulative return: close_t / close_{t-5} - 1
    ret5 = close.groupby(level="instrument").transform(
        lambda x: x / x.shift(5) - 1
    )

    # Previous day's intraday range relative to close: (high_{t-1} - low_{t-1}) / close_{t-1}
    high_prev = high.groupby(level="instrument").transform(lambda x: x.shift(1))
    low_prev = low.groupby(level="instrument").transform(lambda x: x.shift(1))
    close_prev = close.groupby(level="instrument").transform(lambda x: x.shift(1))

    eps = 1e-8
    range_ratio = (high_prev - low_prev) / (close_prev + eps)

    # Factor: negative 5-day return scaled by 1 / (range_ratio + eps)
    factor = -ret5 / (range_ratio + eps)

    factor.name = "RangeScaledReversal_5D"
    result = factor.to_frame()
    result = result.dropna(subset=["RangeScaledReversal_5D"])

    result.to_hdf("result.h5", key="data", mode="w")
    print(result.head())
    print(result.info())
    return result

if __name__ == "__main__":
    calculate_RangeScaledReversal_5D()
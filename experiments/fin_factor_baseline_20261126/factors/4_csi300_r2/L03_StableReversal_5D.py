"""run 4_csi300_r2 loop 3 (accepted)
factor: StableReversal_5D
description: [Reversal Factor with Range-Contraction Condition] 5-day price reversal that only counts negative-return days whose intraday (high-low) range is smaller than the previous day's range. This 'stable-reversal' filters out falling-knife days where price falls while volatility (range) is expanding, retaining only orderly declines that are more likely to mean-revert.
formulation: \text{SR}_{t} = -\sum_{i=0}^{4} r_{t-i} \cdot \mathbb{1}\{r_{t-i} < 0\} \cdot \mathbb{1}\{\text{Range}_{t-i} < \text{Range}_{t-i-1}\}, \quad r_{s} = \frac{$close_{s}}{$close_{s-1}} - 1, \quad \text{Range}_{s} = $high_{s} - $low_{s}
"""
import pandas as pd
import numpy as np

def calculate_StableReversal_5D():
    df = pd.read_hdf("daily_pv.h5", key="data")
    df = df.sort_index()

    close = df["$close"]
    high = df["$high"]
    low = df["$low"]

    # Daily return per instrument: r_s = close_s/close_{s-1} - 1
    daily_ret = close.groupby(level="instrument").transform(
        lambda x: x / x.shift(1) - 1
    )

    # Intraday range: high - low
    intraday_range = high - low

    # Previous day's range
    prev_range = intraday_range.groupby(level="instrument").transform(
        lambda x: x.shift(1)
    )

    # Condition: negative return and range contraction
    neg_ret = (daily_ret < 0).astype(float)
    range_contract = (intraday_range < prev_range).astype(float)

    # Term: r_s * indicator(neg) * indicator(range contraction)
    term = daily_ret * neg_ret * range_contract

    # Sum over last 5 days (i=0..4), then negate
    rolling_sum = term.groupby(level="instrument").transform(
        lambda x: x.rolling(window=5, min_periods=5).sum()
    )

    factor = -rolling_sum

    factor.name = "StableReversal_5D"
    result = factor.to_frame()
    result = result.dropna(subset=["StableReversal_5D"])

    result.to_hdf("result.h5", key="data", mode="w")
    print(result.head())
    print(result.info())
    return result

if __name__ == "__main__":
    calculate_StableReversal_5D()

"""run 4_csi300_r2 loop 0 (accepted)
factor: VolumeConfirmedTrend_5D
description: [Trend with Volume Confirmation Factor] 5-day price trend weighted by the ratio of daily volume to its 20-day simple moving average. Captures persistent price moves that are supported by above-average volume.
formulation: \text{VCT}_{t} = \sum_{i=0}^{4} r_{t-i} \cdot \frac{V_{t-i}}{\text{SMA}_{20}(V)_{t-i}}
"""
import pandas as pd
import numpy as np


def calculate_VolumeConfirmedTrend_5D():
    df = pd.read_hdf("daily_pv.h5", key="data")
    df = df.sort_index()

    close = df["$close"]
    volume = df["$volume"]

    # Daily return: close_t / close_{t-1} - 1
    daily_return = close.groupby(level="instrument").pct_change()

    # 20-day SMA of volume per instrument
    vol_sma20 = volume.groupby(level="instrument").transform(
        lambda x: x.rolling(window=20, min_periods=20).mean()
    )

    # Volume ratio: daily volume / 20-day SMA of volume
    vol_ratio = volume / vol_sma20

    # Weighted return for each day: r_t * (V_t / SMA20(V)_t)
    weighted_return = daily_return * vol_ratio

    # Sum over the last 5 days (i=0..4)
    factor = weighted_return.groupby(level="instrument").transform(
        lambda x: x.rolling(window=5, min_periods=5).sum()
    )

    factor.name = "VolumeConfirmedTrend_5D"
    result = factor.to_frame()
    result = result.dropna(subset=["VolumeConfirmedTrend_5D"])

    result.to_hdf("result.h5", key="data", mode="w")
    print(result.head())
    print(result.info())
    return result


if __name__ == "__main__":
    calculate_VolumeConfirmedTrend_5D()

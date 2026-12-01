"""run 4_csi300_r2 loop 2 (accepted)
factor: unknown
"""
import pandas as pd
import numpy as np

def calculate_DownVolumeWeightedReversal_5D():
    df = pd.read_hdf("daily_pv.h5", key="data")
    df = df.sort_index()

    close = df["$close"]
    volume = df["$volume"]

    # Daily return: close_t / close_{t-1} - 1
    daily_return = close.groupby(level="instrument").transform(
        lambda x: x / x.shift(1) - 1
    )

    # Indicator for negative return
    neg_return = (daily_return < 0).astype(float)

    # Down-volume: volume * indicator (with epsilon to avoid division by zero later)
    eps = 1e-8
    down_volume = volume * neg_return
    down_volume_ratio = down_volume / (volume + eps)

    # Average down-volume ratio over last 5 days (i=0..4)
    avg_down_vol_ratio = down_volume_ratio.groupby(level="instrument").transform(
        lambda x: x.rolling(window=5, min_periods=5).mean()
    )

    # 5-day cumulative return: close_t / close_{t-5} - 1
    cum_return_5d = close.groupby(level="instrument").transform(
        lambda x: x / x.shift(5) - 1
    )

    # Factor: negative of 5-day cumulative return scaled by average down-volume ratio
    factor = -cum_return_5d * avg_down_vol_ratio

    factor.name = "DownVolumeWeightedReversal_5D"
    result = factor.to_frame()
    result = result.dropna(subset=["DownVolumeWeightedReversal_5D"])

    result.to_hdf("result.h5", key="data", mode="w")
    print(result.head())
    print(result.info())
    return result

if __name__ == "__main__":
    calculate_DownVolumeWeightedReversal_5D()
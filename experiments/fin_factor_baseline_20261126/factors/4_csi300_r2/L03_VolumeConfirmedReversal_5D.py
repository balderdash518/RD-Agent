"""run 4_csi300_r2 loop 3 (accepted)
factor: VolumeConfirmedReversal_5D
description: [Reversal Factor with Abnormal-Volume Confirmation] 5-day price reversal that only counts negative-return days whose volume is above its 20-day simple moving average. Declines on abnormal volume are treated as genuine selling pressure / potential capitulation (oversold), while low-volume drift-downs are ignored, mitigating falling-knife exposure.
formulation: \text{VCR}_{t} = -\sum_{i=0}^{4} r_{t-i} \cdot \mathbb{1}\{r_{t-i} < 0\} \cdot \mathbb{1}\{V_{t-i} > \text{SMA}_{20}(V)_{t-i}\}, \quad r_{s} = \frac{$close_{s}}{$close_{s-1}} - 1
"""
import pandas as pd
import numpy as np

def calculate_VolumeConfirmedReversal_5D():
    df = pd.read_hdf("daily_pv.h5", key="data")
    df = df.sort_index()

    close = df["$close"]
    volume = df["$volume"]

    # Daily return
    ret = close.groupby(level="instrument").transform(lambda x: x / x.shift(1) - 1)

    # 20-day SMA of volume per instrument
    vol_sma20 = volume.groupby(level="instrument").transform(
        lambda x: x.rolling(window=20, min_periods=20).mean()
    )

    # Indicator: negative return and volume above 20-day SMA
    indicator = ((ret < 0) & (volume > vol_sma20)).astype(float)

    # Sum of negative returns over last 5 days where indicator is true
    # For each day t, sum over i=0..4 of ret_{t-i} * indicator_{t-i}
    # Use rolling sum on ret * indicator
    product = ret * indicator
    sum_5d = product.groupby(level="instrument").transform(
        lambda x: x.rolling(window=5, min_periods=5).sum()
    )

    # Factor is negative of that sum
    factor = -sum_5d

    factor.name = "VolumeConfirmedReversal_5D"
    result = factor.to_frame()
    result = result.dropna(subset=["VolumeConfirmedReversal_5D"])

    result.to_hdf("result.h5", key="data", mode="w")
    print(result.head())
    print(result.info())
    return result

if __name__ == "__main__":
    calculate_VolumeConfirmedReversal_5D()
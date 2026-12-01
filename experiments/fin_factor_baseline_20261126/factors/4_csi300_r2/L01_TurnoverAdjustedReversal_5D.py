"""run 4_csi300_r2 loop 1 (accepted)
factor: TurnoverAdjustedReversal_5D
description: [Reversal Factor with Liquidity Adjustment] 5-day price reversal adjusted by abnormal turnover. The negative of the 5-day cumulative return is scaled by the ratio of average daily volume to its 20-day simple moving average, explicitly capturing liquidity risk. High values indicate strong recent price declines on high turnover (potential oversold with liquidity stress), while low values indicate price gains on low turnover.
formulation: \text{TAR}_{t} = -\left(\prod_{i=0}^{4} \frac{$close_{t-i}}{$close_{t-i-1}} - 1\right) \cdot \frac{\frac{1}{5}\sum_{i=0}^{4} V_{t-i}}{\text{SMA}_{20}(V)_{t}}
"""
import pandas as pd
import numpy as np

def calculate_TurnoverAdjustedReversal_5D():
    df = pd.read_hdf("daily_pv.h5", key="data")
    df = df.sort_index()

    close = df["$close"]
    volume = df["$volume"]

    # 20-day SMA of volume per instrument
    vol_sma20 = volume.groupby(level="instrument").transform(
        lambda x: x.rolling(window=20, min_periods=20).mean()
    )

    # Average volume over last 5 days (i=0..4)
    vol_avg5 = volume.groupby(level="instrument").transform(
        lambda x: x.rolling(window=5, min_periods=5).mean()
    )

    # Volume ratio: average 5-day volume / 20-day SMA of volume
    vol_ratio = vol_avg5 / vol_sma20

    # 5-day cumulative return: prod(close_{t-i}/close_{t-i-1}) - 1 for i=0..4
    # This equals close_t / close_{t-5} - 1
    close_ratio = close.groupby(level="instrument").transform(
        lambda x: x / x.shift(5) - 1
    )

    # Negative of 5-day cumulative return scaled by volume ratio
    factor = -close_ratio * vol_ratio

    factor.name = "TurnoverAdjustedReversal_5D"
    result = factor.to_frame()
    result = result.dropna(subset=["TurnoverAdjustedReversal_5D"])

    result.to_hdf("result.h5", key="data", mode="w")
    print(result.head())
    print(result.info())
    return result

if __name__ == "__main__":
    calculate_TurnoverAdjustedReversal_5D()

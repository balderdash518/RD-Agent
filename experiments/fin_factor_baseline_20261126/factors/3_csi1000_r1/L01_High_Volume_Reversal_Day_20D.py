"""run 3_csi1000_r1 loop 1 (accepted)
factor: High_Volume_Reversal_Day_20D
description: [Volume-Conditioned Reversal Factor] Cumulative return on days within the past 20 trading days when volume exceeds its 20-day moving average, multiplied by -1. This captures the reversal of positive returns that occur on abnormally high-volume days, which tend to reverse.
formulation: HVRD_{20D,t} = -\sum_{i=0}^{19} R_{t-i} \cdot \mathbb{I}(Volume_{t-i} > \overline{Volume}_{20,t-i})
"""
import pandas as pd
import numpy as np

def calculate_High_Volume_Reversal_Day_20D():
    df = pd.read_hdf("daily_pv.h5", key="data")

    close = df["$close"]
    volume = df["$volume"]

    # Daily return R_t = Close_t / Close_{t-1} - 1, grouped by instrument
    prev_close = close.groupby(level="instrument").shift(1)
    ret = close / prev_close - 1.0

    # 20-day simple moving average of volume ending at each day (per instrument)
    vol_ma20 = volume.groupby(level="instrument").transform(
        lambda s: s.rolling(window=20, min_periods=20).mean()
    )

    # Indicator: 1 if volume > 20-day MA of volume, else 0
    indicator = (volume > vol_ma20).astype(float)

    # Mask out where indicator not valid (NaN in ma window)
    indicator = indicator.where(vol_ma20.notna(), np.nan)

    # Element: R_t * Indicator_t
    element = ret * indicator

    # Sum over past 20 trading days (i=0..19): window of size 20 ending at t, summed
    def rolling_sum(s):
        return s.rolling(window=20, min_periods=20).sum()

    hvrd_sum = element.groupby(level="instrument").transform(rolling_sum)

    # Multiply by -1
    factor = -hvrd_sum
    factor = factor.replace([np.inf, -np.inf], np.nan)

    result = factor.to_frame(name="High_Volume_Reversal_Day_20D")
    result = result.dropna()
    result.index.names = ["datetime", "instrument"]

    result.to_hdf("result.h5", key="data", mode="w")
    print(result)
    return result

if __name__ == "__main__":
    calculate_High_Volume_Reversal_Day_20D()

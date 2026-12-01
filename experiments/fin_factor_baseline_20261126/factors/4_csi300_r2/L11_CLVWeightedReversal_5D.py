"""run 4_csi300_r2 loop 11 (accepted)
factor: CLVWeightedReversal_5D
description: [Reversal Factor] A 5-day volume-weighted close-location-value (CLV) reversal factor. For each of the past 5 days, compute the close-location value $CLV = (close - low) / (high - low + \epsilon)$, subtract 0.5 to center it around zero (so positive values indicate closing near the high, negative near the low), and weight by the day's share of total volume over the same window. The factor is the negative of the resulting weighted sum, so that high values indicate recent days where closes were near lows on heavy volume (expected to rebound), and low values indicate performance near highs on heavy volume (expected to reverse down). This directly integrates price and volume information with the proven reversal direction.
formulation: \text{CLVWR}_{t} = -\sum_{i=0}^{4} \left( \frac{$close_{t-i} - $low_{t-i}}{$high_{t-i} - $low_{t-i} + \epsilon} - 0.5 \right) \cdot \frac{V_{t-i}}{\sum_{j=0}^{4} V_{t-j} + \epsilon}
"""
import pandas as pd
import numpy as np

def calculate_CLVWeightedReversal_5D():
    df = pd.read_hdf("daily_pv.h5", key="data")
    df = df.sort_index()

    close = df["$close"]
    high = df["$high"]
    low = df["$low"]
    volume = df["$volume"]

    eps = 1e-8

    # Close-location value: (close - low) / (high - low + eps) - 0.5
    clv = (close - low) / (high - low + eps) - 0.5

    # Volume sum over the last 5 days (t-4 .. t)
    vol_sum5 = volume.groupby(level="instrument").transform(
        lambda x: x.rolling(window=5, min_periods=5).sum()
    )

    # Weighted CLV contribution: CLV * V
    clv_vol = clv * volume

    # Sum of weighted CLV over the last 5 days
    weighted_sum = clv_vol.groupby(level="instrument").transform(
        lambda x: x.rolling(window=5, min_periods=5).sum()
    )

    # Negative of volume-weighted CLV over the 5-day window
    factor = -weighted_sum / (vol_sum5 + eps)

    factor.name = "CLVWeightedReversal_5D"
    result = factor.to_frame()
    result = result.dropna(subset=["CLVWeightedReversal_5D"])

    result.to_hdf("result.h5", key="data", mode="w")
    print(result.head())
    print(result.info())
    return result

if __name__ == "__main__":
    calculate_CLVWeightedReversal_5D()

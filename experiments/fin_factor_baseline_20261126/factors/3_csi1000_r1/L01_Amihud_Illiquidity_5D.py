"""run 3_csi1000_r1 loop 1 (accepted)
factor: Amihud_Illiquidity_5D
description: [Liquidity Factor] Amihud illiquidity measure over the past 5 trading days, computed as the average of absolute daily returns divided by daily trading volume. Higher values indicate greater price impact per unit of volume, i.e., lower liquidity and potentially stronger reversal effects.
formulation: ILLIQ_{5D,t} = \frac{1}{5} \sum_{i=0}^{4} \frac{|R_{t-i}|}{Volume_{t-i}}
"""
import pandas as pd
import numpy as np

def calculate_Amihud_Illiquidity_5D():
    df = pd.read_hdf("daily_pv.h5", key="data")

    close = df["$close"]
    volume = df["$volume"]

    # Daily return
    ret = close / close.groupby(level="instrument").shift(1) - 1.0

    # Absolute return divided by volume
    daily_illiq = ret.abs() / volume
    daily_illiq = daily_illiq.replace([np.inf, -np.inf], np.nan)

    # Average over past 5 trading days (including current day)
    factor = daily_illiq.groupby(level="instrument").rolling(
        window=5, min_periods=5
    ).mean()
    factor = factor.reset_index(level=0, drop=True)
    factor = factor.replace([np.inf, -np.inf], np.nan)

    result = factor.to_frame(name="Amihud_Illiquidity_5D")
    result = result.dropna()
    result.index.names = ["datetime", "instrument"]

    result.to_hdf("result.h5", key="data", mode="w")
    print(result)
    return result

if __name__ == "__main__":
    calculate_Amihud_Illiquidity_5D()
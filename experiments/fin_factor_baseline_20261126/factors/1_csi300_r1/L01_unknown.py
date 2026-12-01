"""run 1_csi300_r1 loop 1 (accepted)
factor: unknown
"""
import pandas as pd
import numpy as np

def calculate_ILLIQ20_RANK():
    # Load the daily price and volume data
    df = pd.read_hdf("daily_pv.h5", key="data")

    # Ensure the index is sorted for groupby operations
    df = df.sort_index()

    # Extract needed columns
    close = df["$close"]
    volume = df["$volume"]

    # Previous day's close via groupby shift within each instrument
    prev_close = close.groupby(level="instrument").shift(1)

    # Absolute daily return term: |close_t / close_{t-1} - 1|
    abs_ret = (close / prev_close - 1).abs()

    # Dollar volume
    dollar_volume = close * volume

    # Daily illiquidity: |return| / (dollar_volume + 1e-12)
    daily_illiq = abs_ret / (dollar_volume + 1e-12)

    # 20-day trailing mean per instrument (window includes current day)
    illiq20 = (
        daily_illiq.groupby(level="instrument")
        .rolling(window=20, min_periods=20)
        .mean()
        .reset_index(level=0, drop=True)
    )

    # Cross-sectional rank normalization each day
    # rank(pct=True) gives uniform [0,1] ranks across instruments
    illiq20_rank = illiq20.groupby(level="datetime").rank(pct=True)

    # Build the result DataFrame with the same MultiIndex (datetime, instrument)
    result = pd.DataFrame({"ILLIQ20_RANK": illiq20_rank}, index=df.index)

    # Save to result.h5
    result.to_hdf("result.h5", key="data", mode="w")

    return result

if __name__ == "__main__":
    result = calculate_ILLIQ20_RANK()
    print(result)
    print(result.info())
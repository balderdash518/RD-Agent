"""run 1_csi300_r1 loop 14 (accepted)
factor: HLP20_RANK
description: [Volatility / Illiquidity Factor] 20-day average amplitude-normalized high-low trading range, cross-sectionally rank-normalized. Measures the persistent relative trading range as a proxy for illiquidity and volatility, scaled by price level so it is comparable across stocks. Rank normalization removes residual scale and market-wide effects and aligns the factor with portfolio sorting.
formulation: HLP_t = \frac{\$high_t - \$low_t}{\$high_t + \$low_t + 10^{-12}}; \quad HLP20_t = \frac{1}{20} \sum_{i=0}^{19} HLP_{t-i}; \quad HLP20\_RANK_t = \text{CSRank}(HLP20_t)
"""
import pandas as pd
import numpy as np

def calculate_HLP20_RANK():
    # Load the daily price and volume data
    df = pd.read_hdf("daily_pv.h5", key="data")

    # Ensure the index is sorted for groupby operations
    df = df.sort_index()

    # Extract needed columns
    high = df["$high"]
    low = df["$low"]

    # Daily amplitude-normalized high-low range
    hlp = (high - low) / (high + low + 1e-12)

    # 20-day trailing mean per instrument (window includes current day)
    hlp20 = (
        hlp.groupby(level="instrument")
        .rolling(window=20, min_periods=20)
        .mean()
        .reset_index(level=0, drop=True)
    )

    # Cross-sectional rank normalization each day (map to [0,1])
    # Group by datetime and rank; pct=True gives uniform [0,1] ranks
    hlp20_rank = hlp20.groupby(level="datetime").rank(pct=True, method="average")

    # Build the result DataFrame with the same MultiIndex (datetime, instrument)
    result = pd.DataFrame({"HLP20_RANK": hlp20_rank}, index=df.index)

    # Save to result.h5
    result.to_hdf("result.h5", key="data", mode="w")

    return result

if __name__ == "__main__":
    result = calculate_HLP20_RANK()
    print(result)
    print(result.info())
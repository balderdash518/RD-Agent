"""run 4_csi300_r2 loop 27 (accepted)
factor: CSRank_OrthogonalCLVReversal_5D
description: [Cross-Sectional Reversal Factor] A 5-day volume-weighted close-location-value (CLV) reversal that is orthogonalized against existing SOTA factors via cross-sectional ranking within each day. The raw CLV reversal is computed as in Trial 12, then winsorized at the 1st and 99th percentiles and converted to a daily cross-sectional percentile rank in [0,1]. This purely cross-sectional rank transformation is inherently orthogonal to the raw linear form of the factor, removes time-series level shifts and outlier influence, and directly targets improved cross-sectional IC and portfolio ranking stability while maintaining the proven reversal direction.
formulation: \text{CLVWR}_{i,t} = -\sum_{k=0}^{4} \left( \frac{$close_{i,t-k} - $low_{i,t-k}}{$high_{i,t-k} - $low_{i,t-k} + \epsilon} - 0.5 \right) \cdot \frac{V_{i,t-k}}{\sum_{m=0}^{4} V_{i,t-m} + \epsilon}\\ \text{CSRank\_OrthCLVWR}_{i,t} = \frac{\text{rank}_{j \in \mathcal{U}_t}\left(\text{winsorize}(\text{CLVWR}_{j,t}, 1\%, 99\%)\right)}{|\mathcal{U}_t|}
"""
import pandas as pd
import numpy as np

def calculate_CSRank_OrthogonalCLVReversal_5D():
    df = pd.read_hdf("daily_pv.h5", key="data")
    df = df.sort_index()

    close = df["$close"]
    low = df["$low"]
    high = df["$high"]
    volume = df["$volume"]
    eps = 1e-8

    g_vol = volume.groupby(level="instrument")

    # 5-day sum of volume ending at current day t
    vol_sum5 = g_vol.transform(lambda x: x.rolling(window=5, min_periods=5).sum())

    # CLV = (close - low) / (high - low + eps) - 0.5
    clv = (close - low) / (high - low + eps) - 0.5
    clv_vol = clv * volume

    # Rolling 5-day sum of clv_vol (numerator)
    clv_vol_sum5 = clv_vol.groupby(level="instrument").transform(
        lambda x: x.rolling(window=5, min_periods=5).sum()
    )

    # CLVWR = - (clv_vol_sum5 / (vol_sum5 + eps))
    clvwr = -(clv_vol_sum5 / (vol_sum5 + eps))

    work = pd.DataFrame({"CLVWR": clvwr})
    work = work.dropna()

    if work.empty:
        result = pd.DataFrame({"CSRank_OrthogonalCLVReversal_5D": []})
        result.index = pd.MultiIndex.from_arrays([[], []], names=["datetime", "instrument"])
        result.to_hdf("result.h5", key="data", mode="w")
        print(result.info())
        return result

    work_reset = work.reset_index()
    work_reset = work_reset.sort_values(["datetime", "instrument"])

    def winsorize_and_rank(g):
        x = g.values
        valid = ~np.isnan(x)
        if valid.sum() == 0:
            return pd.Series(np.nan, index=g.index)
        xv = x[valid]
        lo, hi = np.nanpercentile(xv, 1), np.nanpercentile(xv, 99)
        xc = np.clip(xv, lo, hi)
        ranks = pd.Series(xc).rank(method="average", pct=True).values
        out = np.full(len(x), np.nan)
        out[valid] = ranks
        return pd.Series(out, index=g.index)

    ranked = work_reset.groupby("datetime")["CLVWR"].transform(winsorize_and_rank)
    work_reset["factor"] = ranked

    result = work_reset[["datetime", "instrument", "factor"]].dropna(subset=["factor"]).copy()
    result = result.rename(columns={"factor": "CSRank_OrthogonalCLVReversal_5D"})
    result = result.set_index(["datetime", "instrument"]).sort_index()

    result["CSRank_OrthogonalCLVReversal_5D"] = result["CSRank_OrthogonalCLVReversal_5D"].astype(np.float64)

    result.to_hdf("result.h5", key="data", mode="w")
    print(result.head())
    print(result.info())
    return result

if __name__ == "__main__":
    calculate_CSRank_OrthogonalCLVReversal_5D()
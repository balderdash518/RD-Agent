"""run 1_csi300_r1 loop 32 (accepted)
factor: INTRADAY_EFF20_RANK
description: [Microstructure / Price-Path Efficiency Factor] 20-day average of the ratio of absolute intraday close-to-open return to the day's amplitude-normalized high-low range, cross-sectionally rank-normalized. Measures how much of the daily trading range is realized as a directional close-to-open movement: high values indicate efficient directional intraday trends (close moves strongly relative to open), low values indicate choppy, range-bound sessions where the close ends near the open. Captures persistent intraday price-path efficiency, a dimension not explicitly represented in the existing SOTA library (which focuses on overnight gaps, close-location, and illiquidity). Rank normalization removes scale and market-wide effects.
formulation: RNG_t = \frac{\$high_t - \$low_t}{\$high_t + \$low_t + 10^{-12}}; \quad EFF_t = \frac{\left| \frac{\$close_t}{\$open_t} - 1 \right|}{RNG_t + 10^{-12}}; \quad INTRADAY\_EFF20_t = \frac{1}{20} \sum_{i=0}^{19} EFF_{t-i}; \quad INTRADAY\_EFF20\_RANK_t = \text{CSRank}(INTRADAY\_EFF20_t)
"""
import pandas as pd
import numpy as np

def calculate_INTRADAY_EFF20_RANK(df):
    """Calculate the 20-day average of intraday efficiency, cross-sectionally rank-normalized.

    RNG_t = (high_t - low_t) / (high_t + low_t + 1e-12)
    EFF_t = |close_t/open_t - 1| / (RNG_t + 1e-12)
    INTRADAY_EFF20_t = (1/20) * sum_{i=0}^{19} EFF_{t-i}
    INTRADAY_EFF20_RANK_t = CSRank(INTRADAY_EFF20_t)
    """
    eps = 1e-12
    open_ = df['$open']
    high = df['$high']
    low = df['$low']
    close = df['$close']

    rng = (high - low) / (high + low + eps)
    eff = np.abs(close / open_ - 1) / (rng + eps)

    eff_20 = eff.groupby(level='instrument').rolling(window=20, min_periods=20).mean()
    eff_20.index = eff_20.index.droplevel(0)
    eff_20 = eff_20.reorder_levels(['datetime', 'instrument']).sort_index()

    rank = eff_20.groupby(level='datetime').rank(pct=True)

    result = rank.to_frame(name='INTRADAY_EFF20_RANK')
    return result

if __name__ == '__main__':
    df = pd.read_hdf('daily_pv.h5', key='data')
    result = calculate_INTRADAY_EFF20_RANK(df)
    result.to_hdf('result.h5', key='data')
    print(result)

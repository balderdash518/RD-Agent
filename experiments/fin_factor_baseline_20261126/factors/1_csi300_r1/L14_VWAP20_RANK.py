"""run 1_csi300_r1 loop 14 (accepted)
factor: VWAP20_RANK
description: [Microstructure / Price-Pressure Factor] 20-day average close-location value using the close position within the day's high-low range, cross-sectionally rank-normalized. Captures consistent intraday buying pressure (closes near the high) versus selling pressure (closes near the low), smoothed over 20 trading days. Rank normalization removes scale and market-wide effects and aligns the factor with portfolio sorting.
formulation: CLV_t = \frac{\$close_t - \$low_t}{\$high_t - \$low_t + 10^{-12}}; \quad VWAP20_t = \frac{1}{20} \sum_{i=0}^{19} CLV_{t-i}; \quad VWAP20\_RANK_t = \text{CSRank}(VWAP20_t)
"""
import pandas as pd
import numpy as np

def calculate_VWAP20_RANK(df):
    """Calculate the 20-day average close-location value, cross-sectionally rank-normalized.

    CLV_t = (close_t - low_t) / (high_t - low_t + 1e-12)
    VWAP20_t = mean of CLV over last 20 days
    VWAP20_RANK_t = cross-sectional rank (percentile) per day
    """
    eps = 1e-12
    clv = (df['$close'] - df['$low']) / (df['$high'] - df['$low'] + eps)
    # rolling mean per instrument
    clv20 = clv.groupby(level='instrument').rolling(window=20, min_periods=20).mean()
    clv20.index = clv20.index.droplevel(0)
    clv20 = clv20.reorder_levels(['datetime', 'instrument']).sort_index()
    # cross-sectional rank per day, normalized to [0,1]
    rank = clv20.groupby(level='datetime').rank(pct=True)
    result = rank.to_frame(name='VWAP20_RANK')
    return result

if __name__ == '__main__':
    df = pd.read_hdf('daily_pv.h5', key='data')
    result = calculate_VWAP20_RANK(df)
    result.to_hdf('result.h5', key='data')
    print(result)

"""run 1_csi300_r1 loop 1 (accepted)
factor: CLV20_RANK
description: [Microstructure / Price-Pressure Factor] 20-day average close-location value, cross-sectionally rank-normalized. Measures where the close sits within the day's high-low range as a proxy for intraday buying/selling pressure, smoothed over a month to capture persistent positioning effects. Rank normalization removes scale and market-wide effects.
formulation: CLV20_t = \frac{1}{20} \sum_{i=0}^{19} \frac{\$close_{t-i} - \$low_{t-i}}{\$high_{t-i} - \$low_{t-i} + 10^{-12}}; \quad CLV20\_RANK_t = \text{CSRank}(CLV20_t)
"""
import pandas as pd
import numpy as np

def calculate_CLV20_RANK(df):
    """Calculate the 20-day average close-location value (CLV20) and cross-sectionally rank-normalize it.

    CLV20_t = (1/20) * sum_{i=0}^{19} (close_{t-i} - low_{t-i}) / (high_{t-i} - low_{t-i} + 1e-12)
    CLV20_RANK_t = CSRank(CLV20_t)
    """
    eps = 1e-12
    clv = (df['$close'] - df['$low']) / (df['$high'] - df['$low'] + eps)
    clv20 = clv.groupby(level='instrument').rolling(window=20, min_periods=20).mean()
    # The rolling result has a MultiIndex (instrument, datetime); restore original ordering
    clv20.index = clv20.index.droplevel(0)
    clv20 = clv20.reorder_levels(['datetime', 'instrument']).sort_index()
    # Cross-sectional rank
    clv20_rank = clv20.groupby(level='datetime').rank(pct=True)
    result = clv20_rank.to_frame(name='CLV20_RANK')
    return result

if __name__ == '__main__':
    df = pd.read_hdf('daily_pv.h5', key='data')
    result = calculate_CLV20_RANK(df)
    result.to_hdf('result.h5', key='data')
    print(result)

"""run 1_csi300_r1 loop 32 (accepted)
factor: INTRADAY_REV20_RANK
description: [Reversal / Intraday Overreaction Factor] 20-day average of the negative close-to-open return scaled by the day's close-location value (low/high ratio), cross-sectionally rank-normalized. Captures persistent intraday overreaction that tends to reverse: positive intraday moves that close near the high receive a strong negative weight (overbought), while negative intraday moves that close near the low receive a strong positive weight (oversold/rebound). The close-to-open return is scaled by low/high to emphasize days where the close-to-open move occurred and the close ended at an extreme of the day's range. Rank normalization removes scale and market-wide effects. Uses only open, high, low, and close with a fixed 20-day window, and is orthogonal to existing SOTA gap, close-location, and illiquidity factors by construction.
formulation: ID_t = \frac{\$close_t}{\$open_t} - 1; \quad POS_t = \frac{\$low_t}{\$high_t + 10^{-12}}; \quad REV_t = -ID_t \cdot POS_t; \quad INTRADAY\_REV20_t = \frac{1}{20} \sum_{i=0}^{19} REV_{t-i}; \quad INTRADAY\_REV20\_RANK_t = \text{CSRank}(INTRADAY\_REV20_t)
"""
import pandas as pd
import numpy as np

def calculate_INTRADAY_REV20_RANK(df):
    """Calculate the 20-day average of negative intraday close-to-open return scaled by low/high ratio, cross-sectionally rank-normalized.

    ID_t = close_t / open_t - 1
    POS_t = low_t / (high_t + 1e-12)
    REV_t = -ID_t * POS_t
    INTRADAY_REV20_t = (1/20) * sum_{i=0}^{19} REV_{t-i}
    INTRADAY_REV20_RANK_t = CSRank(INTRADAY_REV20_t)
    """
    eps = 1e-12
    open_ = df['$open']
    high = df['$high']
    low = df['$low']
    close = df['$close']

    id_ret = close / open_ - 1
    pos = low / (high + eps)
    rev = -id_ret * pos

    # 20-day rolling mean per instrument
    rev_20 = rev.groupby(level='instrument').rolling(window=20, min_periods=20).mean()
    rev_20.index = rev_20.index.droplevel(0)
    rev_20 = rev_20.reorder_levels(['datetime', 'instrument']).sort_index()

    # Cross-sectional rank-normalize each day to [0,1]
    rank = rev_20.groupby(level='datetime').rank(pct=True)

    result = rank.to_frame(name='INTRADAY_REV20_RANK')
    return result

if __name__ == '__main__':
    df = pd.read_hdf('daily_pv.h5', key='data')
    result = calculate_INTRADAY_REV20_RANK(df)
    result.to_hdf('result.h5', key='data')
    print(result)
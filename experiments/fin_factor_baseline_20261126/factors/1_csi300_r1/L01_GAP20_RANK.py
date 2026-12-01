"""run 1_csi300_r1 loop 1 (accepted)
factor: GAP20_RANK
description: [Reversal Factor] 20-day average overnight gap reversal, cross-sectionally rank-normalized. Captures persistent overreaction to overnight news that tends to mean-revert over a monthly horizon. Rank normalization removes market-wide and scale effects, improving cross-sectional comparability.
formulation: GAP20_t = \frac{1}{20} \sum_{i=0}^{19} \left( \frac{\$open_{t-i}}{\text{Ref}(\$close, 1)_{t-i}} - 1 \right); \quad GAP20\_RANK_t = \text{CSRank}(GAP20_t)
"""
import pandas as pd
import numpy as np

def calculate_GAP20_RANK(daily_pv_path="daily_pv.h5"):
    # Load data
    df = pd.read_hdf(daily_pv_path, key="data")
    # Ensure sorted
    df = df.sort_index()

    # Extract needed columns
    open_px = df['$open']
    close_px = df['$close']

    # Previous close per instrument (level 1 is instrument)
    prev_close = close_px.groupby(level='instrument').shift(1)

    # Overnight gap return
    gap = open_px / prev_close - 1.0

    # Rolling 20-day mean per instrument
    gap20 = gap.groupby(level='instrument').transform(lambda s: s.rolling(window=20, min_periods=20).mean())

    # Cross-sectional rank normalization (per day)
    def csrank(x):
        return x.rank(method='average', pct=True)
    gap20_rank = gap20.groupby(level='datetime').transform(csrank)

    # Build result dataframe
    result = gap20_rank.to_frame(name='GAP20_RANK')
    # Drop NaNs (where insufficient history or missing data)
    result = result.dropna()

    # Save
    result.to_hdf("result.h5", key="data", mode="w")
    return result

if __name__ == "__main__":
    result = calculate_GAP20_RANK()
    print(result)
    print('\nData type:', type(result))
    print('Shape:', result.shape)
    print('Columns:', result.columns.tolist())
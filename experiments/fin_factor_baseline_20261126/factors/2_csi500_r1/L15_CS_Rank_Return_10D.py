"""run 2_csi500_r1 loop 15 (accepted)
factor: CS_Rank_Return_10D
description: [Cross-Sectional Rank Momentum Factor] 10-day cross-sectional rank of the cumulative close-to-close return, converted to a percentile score in [0, 1]. Captures persistent relative performance without high-moment estimation, robust to outliers, and orthogonal to raw signed overnight/intraday cumulative returns that dominate the SOTA library.
formulation: \text{rank}_{10D,t} = \frac{\mathrm{rank}_{\text{cross-section}}\left( \sum_{i=1}^{10} \left( \frac{close_{t-i+1}}{close_{t-i}} - 1 \right) \right) - 0.5}{N_t}, \quad \text{output} = 2 \cdot \text{rank}_{10D,t} - 1
"""
import pandas as pd
import numpy as np

def calculate_CS_Rank_Return_10D():
    # Read the data
    df = pd.read_hdf('daily_pv.h5', key='data')

    close_prices = df['$close']

    # Calculate daily close-to-close return
    daily_return = close_prices.groupby(level='instrument').pct_change()

    # Cumulative return over past 10 trading days (sum of daily returns)
    cum_return_10d = (
        daily_return.groupby(level='instrument')
        .rolling(window=10, min_periods=10)
        .sum()
        .reset_index(level=0, drop=True)
    )

    # Align with original index
    cum_return_10d = cum_return_10d.reindex(df.index)

    # Cross-sectional rank on each day
    def cs_rank(s):
        valid = s.dropna()
        n = len(valid)
        if n == 0:
            return pd.Series(np.nan, index=s.index)
        ranks = valid.rank(method='average', ascending=True)
        pct = (ranks - 0.5) / n
        out = 2 * pct - 1
        return out.reindex(s.index)

    factor_series = cum_return_10d.groupby(level='datetime').transform(cs_rank)

    # Create result DataFrame
    result = pd.DataFrame({'CS_Rank_Return_10D': factor_series})
    result.index.names = ['datetime', 'instrument']

    # Save to HDF5
    result.to_hdf('result.h5', key='data')

if __name__ == '__main__':
    calculate_CS_Rank_Return_10D()

"""run 2_csi500_r1 loop 1 (accepted)
factor: ID_Momentum_10D
description: [Intraday Momentum Factor] Cumulative intraday return over the past 10 trading days, a medium-window version capturing more persistent institutional continuation with smoother signal.
formulation: \sum_{i=1}^{10} \left( \frac{close_{t-i+1}}{open_{t-i+1}} - 1 \right)
"""
import pandas as pd
import numpy as np

def calculate_ID_Momentum_10D():
    # Read the data
    df = pd.read_hdf('daily_pv.h5', key='data')

    # Extract open and close prices
    open_prices = df['$open']
    close_prices = df['$close']

    # Calculate daily intraday return
    intraday_return = close_prices / open_prices - 1

    # Group by instrument and compute rolling sum over past 10 trading days
    factor_series = (
        intraday_return.groupby(level='instrument')
        .rolling(window=10, min_periods=10)
        .sum()
        .reset_index(level=0, drop=True)
    )

    # Align with original index
    factor_series = factor_series.reindex(df.index)

    # Create result DataFrame
    result = pd.DataFrame({'ID_Momentum_10D': factor_series})
    result.index.names = ['datetime', 'instrument']

    # Save to HDF5
    result.to_hdf('result.h5', key='data')

if __name__ == '__main__':
    calculate_ID_Momentum_10D()
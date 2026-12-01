"""run 2_csi500_r1 loop 1 (accepted)
factor: ID_Momentum_5D
description: [Intraday Momentum Factor] Cumulative intraday return over the past 5 trading days, expected to exhibit momentum (positive predictive sign) reflecting persistent institutional flows in the CSI500. Isolated as a signed signal without differencing.
formulation: \sum_{i=1}^{5} \left( \frac{close_{t-i+1}}{open_{t-i+1}} - 1 \right)
"""
import pandas as pd
import numpy as np

def calculate_ID_Momentum_5D(daily_pv_path: str, output_path: str = 'result.h5') -> pd.DataFrame:
    df = pd.read_hdf(daily_pv_path, key='data')

    # Compute intraday return for each day: close/open - 1
    intraday_ret = df['$close'] / df['$open'] - 1.0
    intraday_ret = intraday_ret.replace([np.inf, -np.inf], np.nan)

    # For each instrument, sum intraday returns over the past 5 trading days
    grouped = intraday_ret.groupby(level='instrument')
    factor = grouped.transform(lambda s: s.rolling(window=5, min_periods=5).sum())

    factor.name = 'ID_Momentum_5D'
    result = factor.to_frame()

    result.index.names = ['datetime', 'instrument']

    result.to_hdf(output_path, key='data')
    return result

if __name__ == '__main__':
    import os
    base_dir = os.path.dirname(os.path.abspath(__file__))
    daily_pv_path = os.path.join(base_dir, 'daily_pv.h5')
    output_path = os.path.join(base_dir, 'result.h5')
    result = calculate_ID_Momentum_5D(daily_pv_path, output_path)
    print(result)
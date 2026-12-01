"""run 6_csi1000_r2 loop 0 (accepted)
factor: intraday_return_1d
description: [Price Behavior / Intraday Momentum Factor] Measures the intraday return from open to close, capturing intraday momentum or reversal behavior within a single trading session. Static 1-day window, orthogonal to overnight gap.
formulation: Ret^{intra}_t = \frac{\$close_t}{\$open_t} - 1
"""
import pandas as pd
import numpy as np


def calculate_intraday_return_1d(daily_pv_path='daily_pv.h5', output_path='result.h5'):
    df = pd.read_hdf(daily_pv_path, key='data')
    close = df['$close']
    open_ = df['$open']
    factor = close / open_ - 1.0
    factor = factor.replace([np.inf, -np.inf], np.nan)
    factor.name = 'intraday_return_1d'
    result = factor.to_frame()
    result = result.dropna()
    result.to_hdf(output_path, key='data', mode='w')
    return result


if __name__ == '__main__':
    result = calculate_intraday_return_1d()
    print(result)
    print(result.info())

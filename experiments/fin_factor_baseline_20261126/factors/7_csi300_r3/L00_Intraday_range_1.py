"""run 7_csi300_r3 loop 0 (accepted)
factor: Intraday_range_1
description: [Volatility Factor] Intraday range normalized by the prior close, measuring realized intraday price dispersion (volatility proxy).
formulation: \text{IntradayRange}_t = \frac{\$high_t - \$low_t}{\$close_{t-1}}
"""
import pandas as pd
import numpy as np

def calculate_Intraday_range_1(df):
    """
    Calculate Intraday range factor: (high_t - low_t) / close_{t-1}
    """
    # Ensure sorted by datetime and instrument
    df = df.sort_index()

    # Previous close per instrument (shift by 1 within each instrument)
    prev_close = df.groupby(level='instrument')['$close'].shift(1)

    factor = (df['$high'] - df['$low']) / prev_close

    result = factor.to_frame(name='Intraday_range_1')
    result = result.replace([np.inf, -np.inf], np.nan)
    return result


if __name__ == '__main__':
    df = pd.read_hdf('daily_pv.h5', key='data')
    result = calculate_Intraday_range_1(df)
    result.to_hdf('result.h5', key='data', mode='w')
    print(result)

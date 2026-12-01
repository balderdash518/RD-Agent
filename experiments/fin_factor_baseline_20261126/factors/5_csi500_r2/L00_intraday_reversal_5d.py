"""run 5_csi500_r2 loop 0 (accepted)
factor: intraday_reversal_5d
description: [Price-Volume Factor] Average intraday return (Close/Open - 1) over the past 5 trading days, capturing same-day mean reversion. Intraday returns tend to exhibit reversal, contrasting with overnight momentum.
formulation: IR_t = \frac{1}{5}\sum_{i=1}^{5}\left(\frac{Close_{t-i}}{Open_{t-i}} - 1\right)
"""
import pandas as pd
import numpy as np

def calculate_intraday_reversal_5d(daily_pv_path='daily_pv.h5', output_path='result.h5'):
    df = pd.read_hdf(daily_pv_path, key='data')
    df = df.sort_index()

    close_ = df['$close']
    open_ = df['$open']

    # Intraday return on day t: Close_t / Open_t - 1
    intraday_ret = close_ / open_ - 1.0

    # 5-day rolling average of intraday return, using days t-1..t-5 (i.e. shift by 1 then roll window 5)
    ret_shifted = intraday_ret.groupby(level='instrument').shift(1)
    factor = ret_shifted.groupby(level='instrument').rolling(window=5, min_periods=5).mean()
    factor = factor.reset_index(level=0, drop=True)

    result = factor.to_frame(name='intraday_reversal_5d')
    result = result.dropna()
    result = result.sort_index()

    result.to_hdf(output_path, key='data', mode='w')
    print(result)
    return result

if __name__ == '__main__':
    calculate_intraday_reversal_5d()

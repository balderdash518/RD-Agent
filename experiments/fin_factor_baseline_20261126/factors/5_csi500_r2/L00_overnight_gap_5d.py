"""run 5_csi500_r2 loop 0 (accepted)
factor: overnight_gap_5d
description: [Price-Volume Factor] Average overnight return gap over the past 5 trading days, capturing persistent overnight information/momentum. Decomposes daily returns into the overnight component, which often carries distinct predictive sign relative to intraday returns.
formulation: OG_t = \frac{1}{5}\sum_{i=1}^{5}\left(\frac{Open_{t-i}}{Close_{t-i-1}} - 1\right)
"""
import pandas as pd
import numpy as np


def calculate_overnight_gap_5d(daily_pv_path='daily_pv.h5', output_path='result.h5'):
    df = pd.read_hdf(daily_pv_path, key='data')
    df = df.sort_index()

    open_ = df['$open']
    close_ = df['$close']

    # Previous day's close within each instrument
    prev_close = close_.groupby(level='instrument').shift(1)

    # Overnight gap on day t: Open_t / Close_{t-1} - 1
    overnight_gap = open_ / prev_close - 1.0

    # 5-day rolling average of overnight gap, using days t-1..t-5 (i.e. shift by 1 then roll window 5)
    gap_shifted = overnight_gap.groupby(level='instrument').shift(1)
    factor = gap_shifted.groupby(level='instrument').rolling(window=5, min_periods=5).mean()
    factor = factor.reset_index(level=0, drop=True)

    result = factor.to_frame(name='overnight_gap_5d')
    result = result.dropna()
    result = result.sort_index()

    result.to_hdf(output_path, key='data', mode='w')
    print(result)
    return result


if __name__ == '__main__':
    calculate_overnight_gap_5d()

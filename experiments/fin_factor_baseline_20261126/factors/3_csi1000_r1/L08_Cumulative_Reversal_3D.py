"""run 3_csi1000_r1 loop 8 (accepted)
factor: Cumulative_Reversal_3D
description: [Price Reversal Factor] 3-day cumulative return reversal signal. This factor sums the daily returns over the past 3 trading days and is negated, capturing overreaction at a horizon between the existing 1-day and proposed 2-day close reversals.
formulation: CR_{3D,t} = -\sum_{i=0}^{2} R_{t-i}, \quad R_{t-i} = \frac{Close_{t-i}}{Close_{t-i-1}} - 1
"""
import pandas as pd
import numpy as np

def calculate_Cumulative_Reversal_3D():
    df = pd.read_hdf('daily_pv.h5', key='data')
    df = df.reset_index()
    df = df.sort_values(['instrument', 'datetime'])

    close = df['$close']
    prev_close = df.groupby('instrument')['$close'].shift(1)

    daily_ret = close / prev_close - 1.0

    # cumulative return over past 3 days (t, t-1, t-2)
    cum_ret = daily_ret.groupby(df['instrument']).rolling(3).sum().reset_index(level=0, drop=True)

    cr3 = -cum_ret

    result = pd.DataFrame({
        'Cumulative_Reversal_3D': cr3.values
    }, index=pd.MultiIndex.from_arrays([df['datetime'].values, df['instrument'].values], names=['datetime', 'instrument']))

    result = result.dropna()
    result.to_hdf('result.h5', key='data')
    print(result)

if __name__ == '__main__':
    calculate_Cumulative_Reversal_3D()

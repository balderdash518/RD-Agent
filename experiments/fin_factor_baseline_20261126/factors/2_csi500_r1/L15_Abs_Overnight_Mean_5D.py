"""run 2_csi500_r1 loop 15 (accepted)
factor: Abs_Overnight_Mean_5D
description: [Overnight Volatility Factor] 5-day mean absolute overnight return, measuring after-hours volatility and information flow intensity. A robust absolute-deviation measure that avoids third-moment estimation noise; orthogonal to signed cumulative overnight reversal factors in the SOTA library.
formulation: \text{AbsON}_{5,t} = \frac{1}{5} \sum_{i=1}^{5} \left| \frac{open_{t-i+1}}{close_{t-i}} - 1 \right|
"""
import pandas as pd
import numpy as np

def calculate_Abs_Overnight_Mean_5D():
    df = pd.read_hdf("daily_pv.h5", key="data")
    df = df[['$open', '$close']].copy()
    df = df.sort_index()

    open_s = df['$open']
    close_s = df['$close']

    # overnight return: open_t / close_{t-1} - 1
    prev_close = close_s.groupby(level='instrument').shift(1)
    overnight_ret = open_s / prev_close - 1.0

    abs_on = overnight_ret.abs().to_frame('abs_on')

    grp = abs_on.groupby(level='instrument')['abs_on']
    roll_mean = grp.rolling(5, min_periods=5).mean()

    roll_mean.index = roll_mean.index.droplevel(0)
    roll_mean = roll_mean.reindex(abs_on.index)

    result = roll_mean.to_frame('Abs_Overnight_Mean_5D')
    result = result.dropna()

    result.to_hdf('result.h5', key='data', mode='w')

    return result

if __name__ == '__main__':
    result = calculate_Abs_Overnight_Mean_5D()
    print(result)

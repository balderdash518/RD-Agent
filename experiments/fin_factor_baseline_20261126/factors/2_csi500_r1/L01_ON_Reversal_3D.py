"""run 2_csi500_r1 loop 1 (accepted)
factor: ON_Reversal_3D
description: [Overnight Reversal Factor] Cumulative overnight return over the past 3 trading days, a shorter-window version capturing faster retail overreaction reversal with reduced noise and lower turnover.
formulation: \sum_{i=1}^{3} \left( \frac{open_{t-i+1}}{close_{t-i}} - 1 \right)
"""
import pandas as pd
import numpy as np

def calculate_ON_Reversal_3D():
    df = pd.read_hdf("daily_pv.h5", key="data")
    df = df[['$open', '$close']].copy()
    df = df.sort_index()

    open_s = df['$open']
    close_s = df['$close']

    # overnight return: open_t / close_{t-1} - 1
    prev_close = close_s.groupby(level='instrument').shift(1)
    overnight_ret = open_s / prev_close - 1.0

    # cumulative overnight return over past 3 trading days
    # sum of overnight returns from t-2 to t (i.e., lag 0 to lag 2)
    overnight_ret_df = overnight_ret.to_frame('on')
    grp = overnight_ret_df.groupby(level='instrument')['on']
    cum = grp.rolling(3, min_periods=3).sum().reset_index(level=0, drop=True)
    cum = cum.reindex(overnight_ret_df.index)

    result = cum.to_frame('ON_Reversal_3D')
    result = result.dropna()

    result.to_hdf('result.h5', key='data', mode='w')

    return result

if __name__ == '__main__':
    result = calculate_ON_Reversal_3D()
    print(result)

"""run 2_csi500_r1 loop 1 (accepted)
factor: ON_Reversal_5D_VolAdj
description: [Overnight Reversal Factor] Volatility-adjusted cumulative overnight return over the past 5 trading days, normalized by the standard deviation of overnight returns to reduce noise and stabilize the reversal signal.
formulation: \frac{\sum_{i=1}^{5} \left( \frac{open_{t-i+1}}{close_{t-i}} - 1 \right)}{\sqrt{\frac{1}{5}\sum_{i=1}^{5} \left( \frac{open_{t-i+1}}{close_{t-i}} - 1 - \mu_{5} \right)^2} + \epsilon}
"""
import pandas as pd
import numpy as np

def calculate_ON_Reversal_5D_VolAdj():
    df = pd.read_hdf("daily_pv.h5", key="data")
    df = df[['$open', '$close']].copy()
    df = df.sort_index()

    open_s = df['$open']
    close_s = df['$close']

    # overnight return: open_t / close_{t-1} - 1
    prev_close = close_s.groupby(level='instrument').shift(1)
    overnight_ret = open_s / prev_close - 1.0

    on_df = overnight_ret.to_frame('on')

    # rolling statistics over past 5 trading days (lag 0 to lag 4)
    grp = on_df.groupby(level='instrument')['on']
    roll_sum = grp.rolling(5, min_periods=5).sum()
    roll_std = grp.rolling(5, min_periods=5).std(ddof=0)

    # Drop the extra 'instrument' level so index matches on_df index
    roll_sum.index = roll_sum.index.droplevel(0)
    roll_std.index = roll_std.index.droplevel(0)

    # Align to original index
    roll_sum = roll_sum.reindex(on_df.index)
    roll_std = roll_std.reindex(on_df.index)

    eps = 1e-6
    factor = roll_sum / (roll_std + eps)

    result = factor.to_frame('ON_Reversal_5D_VolAdj')
    result = result.dropna()

    result.to_hdf('result.h5', key='data', mode='w')

    return result

if __name__ == '__main__':
    result = calculate_ON_Reversal_5D_VolAdj()
    print(result)

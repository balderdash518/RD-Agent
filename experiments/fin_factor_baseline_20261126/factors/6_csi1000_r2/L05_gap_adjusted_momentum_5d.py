"""run 6_csi1000_r2 loop 5 (accepted)
factor: gap_adjusted_momentum_5d
description: [Momentum Factor / Continuous Price Component] 5-day close-to-close momentum that excludes the overnight gap contribution, isolating the continuous (non-gap) component of price change. It sums the daily intraday returns over the 5-day window, which is equivalent to close-to-close momentum adjusted for overnight gaps. This preserves the raw daily information of the successful 1-day factors, aggregates them over a static 5-day window, and captures a distinct, low-turnover dimension orthogonal to the overnight gap and quiet intraday factors.
formulation: r^{intra}_t = \frac{\$close_t}{\$open_t} - 1, \quad GapAdjMom_5_t = \sum_{i=0}^{4} r^{intra}_{t-i} = \sum_{i=0}^{4} \left( \frac{\$close_{t-i}}{\$open_{t-i}} - 1 \right)
"""
import pandas as pd
import numpy as np

def calculate_gap_adjusted_momentum_5d(daily_pv_path='daily_pv.h5', output_path='result.h5'):
    df = pd.read_hdf(daily_pv_path, key='data')
    close = df['$close']
    open_ = df['$open']
    intraday_ret = close / open_ - 1.0
    intraday_ret = intraday_ret.replace([np.inf, -np.inf], np.nan)
    factor = intraday_ret.groupby(level='instrument').rolling(window=5, min_periods=5).sum()
    factor = factor.reset_index(level=0, drop=True)
    factor.name = 'gap_adjusted_momentum_5d'
    result = factor.to_frame()
    result = result.dropna()
    result.to_hdf(output_path, key='data', mode='w')
    return result

if __name__ == '__main__':
    result = calculate_gap_adjusted_momentum_5d()
    print(result)
    print(result.info())
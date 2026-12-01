"""run 5_csi500_r2 loop 13 (accepted)
factor: volume_weighted_return_5d
description: [Price-Volume/Momentum Factor] 5-day average volume-weighted close-to-close return, where each daily return is weighted by its relative volume over the 5-day window. Captures the information content of trading activity: returns on high-volume days receive greater weight, reflecting stronger conviction or informed trading. This is a simple, raw, short-window signal that avoids normalization, cross-sectional demeaning, or slow averaging.
formulation: r_{t} = \frac{Close_{t}}{Close_{t-1}} - 1, \quad w_{t-i} = \frac{Volume_{t-i}}{\sum_{j=1}^{5} Volume_{t-j}}, \quad VWR_{5,t} = \sum_{i=1}^{5} w_{t-i} \cdot r_{t-i}
"""
import pandas as pd
import numpy as np

def calculate_volume_weighted_return_5d(daily_pv_path='daily_pv.h5', output_path='result.h5'):
    df = pd.read_hdf(daily_pv_path, key='data')
    df = df.sort_index()

    close_ = df['$close']
    volume_ = df['$volume']

    # Daily simple return r_t = Close_t / Close_{t-1} - 1
    ret = close_ / close_.groupby(level='instrument').shift(1) - 1.0

    # For each day t, we need the previous 5 days [t-5, t-1] (strictly excluding day t).
    # Use transform to ensure alignment to the original index.
    # Rolling sum over window of 5 ending at t-1, then shifted by 1 to align with t.
    vol_sum_prev5 = volume_.groupby(level='instrument').transform(
        lambda x: x.rolling(window=5, min_periods=5).sum().shift(1)
    )

    # Volume-weighted return sum over [t-5, t-1]: sum of Volume * ret over the window, then shifted by 1.
    vol_ret = volume_ * ret
    vol_ret_sum_prev5 = vol_ret.groupby(level='instrument').transform(
        lambda x: x.rolling(window=5, min_periods=5).sum().shift(1)
    )

    # Factor = (sum of Volume * ret over [t-5,t-1]) / (sum of Volume over [t-5,t-1])
    factor = vol_ret_sum_prev5 / vol_sum_prev5

    result = factor.to_frame(name='volume_weighted_return_5d')
    result = result.dropna()
    result = result.sort_index()

    result.to_hdf(output_path, key='data', mode='w')
    print(result)
    return result

if __name__ == '__main__':
    calculate_volume_weighted_return_5d()

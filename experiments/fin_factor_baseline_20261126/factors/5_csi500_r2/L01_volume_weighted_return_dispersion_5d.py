"""run 5_csi500_r2 loop 1 (accepted)
factor: volume_weighted_return_dispersion_5d
description: [Volatility/Risk Factor] 5-day standard deviation of volume-weighted signed returns, capturing volume-driven volatility and signed return dispersion. Computed as the population standard deviation over the window of daily returns scaled by relative volume (volume divided by its 5-day mean).
formulation: VWRD_{5,t} = \sqrt{\frac{1}{5}\sum_{i=1}^{5}\left(s_{t-i} - \bar{s}_t\right)^2}, \quad s_{t-i} = r_{t-i}\cdot\frac{Volume_{t-i}}{\frac{1}{5}\sum_{j=1}^{5}Volume_{t-j}}, \quad r_{t-i} = \frac{Close_{t-i}}{Close_{t-i-1}} - 1, \quad \bar{s}_t = \frac{1}{5}\sum_{i=1}^{5}s_{t-i}
"""
import pandas as pd
import numpy as np

def calculate_volume_weighted_return_dispersion_5d(daily_pv_path='daily_pv.h5', output_path='result.h5'):
    df = pd.read_hdf(daily_pv_path, key='data')
    df = df.sort_index()

    close_ = df['$close']
    volume_ = df['$volume']

    # Daily simple return r_t = Close_t / Close_{t-1} - 1
    ret = close_ / close_.groupby(level='instrument').shift(1) - 1.0

    # 5-day rolling mean of volume (over t-4..t)
    vol_ma5 = volume_.groupby(level='instrument').rolling(window=5, min_periods=5).mean()
    vol_ma5 = vol_ma5.reset_index(level=0, drop=True)

    # Relative volume = Volume_t / mean(Volume over 5-day window ending at t)
    rel_vol = volume_ / vol_ma5

    # Volume-scaled signed return s_t = r_t * rel_vol_t
    s = ret * rel_vol

    # 5-day standard deviation of s over window ending at t (population std, ddof=0)
    factor = s.groupby(level='instrument').rolling(window=5, min_periods=5).std(ddof=0)
    factor = factor.reset_index(level=0, drop=True)

    result = factor.to_frame(name='volume_weighted_return_dispersion_5d')
    result = result.dropna()
    result = result.sort_index()

    result.to_hdf(output_path, key='data', mode='w')
    print(result)
    return result

if __name__ == '__main__':
    calculate_volume_weighted_return_dispersion_5d()

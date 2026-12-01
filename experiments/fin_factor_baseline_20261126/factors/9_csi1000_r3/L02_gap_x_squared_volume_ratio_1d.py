"""run 9_csi1000_r3 loop 2 (accepted)
factor: gap_x_squared_volume_ratio_1d
description: [Volume-Conditioned Reversal Factor] Overnight gap weighted by the square of the 20-day relative volume ratio. The squared volume ratio emphasizes extreme volume shocks where overreaction to overnight gaps is strongest, while still filtering out low-conviction gaps. The factor is oriented so that high values predict negative future returns (reversal).
formulation: f_t = -\ln\left(\frac{open_t}{close_{t-1}}\right) \cdot \left(\frac{V_t}{\frac{1}{20}\sum_{i=0}^{19} V_{t-i}}\right)^2
"""
import pandas as pd
import numpy as np


def calculate_gap_x_squared_volume_ratio_1d(daily_pv_path='daily_pv.h5', output_path='result.h5'):
    df = pd.read_hdf(daily_pv_path, key='data')

    df = df[['$open', '$close', '$volume']].copy()
    df = df.sort_index()

    close_prev = df['$close'].groupby(level='instrument').shift(1)
    open_t = df['$open']
    volume_t = df['$volume']

    gap = np.log(open_t / close_prev)
    gap = gap.replace([np.inf, -np.inf], np.nan)

    volume_mean_20 = volume_t.groupby(level='instrument').transform(
        lambda s: s.rolling(window=20, min_periods=20).mean()
    )

    volume_ratio = volume_t / volume_mean_20
    volume_ratio_sq = volume_ratio ** 2

    factor = -gap * volume_ratio_sq
    factor = factor.replace([np.inf, -np.inf], np.nan)

    result = pd.DataFrame({'gap_x_squared_volume_ratio_1d': factor})
    result = result.dropna(subset=['gap_x_squared_volume_ratio_1d'])
    result = result.astype({'gap_x_squared_volume_ratio_1d': 'float64'})

    result.to_hdf(output_path, key='data', mode='w')
    return result


if __name__ == '__main__':
    result = calculate_gap_x_squared_volume_ratio_1d()
    print(result)

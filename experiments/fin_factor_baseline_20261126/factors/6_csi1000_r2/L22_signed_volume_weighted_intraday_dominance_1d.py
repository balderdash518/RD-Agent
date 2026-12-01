"""run 6_csi1000_r2 loop 22 (accepted)
factor: signed_volume_weighted_intraday_dominance_1d
description: [Price Behavior / Signed Volume-Weighted Intraday Dominance Factor] Static 1-day factor that measures the signed, scale-free dominance of the intraday move relative to the full-day move, amplified by relative volume. It multiplies the sign of the daily close-to-close return by the absolute intraday return, then weights by relative volume expansion to emphasize high-conviction intraday information. Positive values indicate the intraday move has the same sign as the full-day move on high volume (strong intraday momentum), while negative values indicate the intraday move opposed the full-day direction on high volume (intraday reversal). Bounded in spirit, scale-free, and orthogonal to both the signed gap dominance factor and the accepted absolute-magnitude information-ratio factors.
formulation: r^{intra}_t = \frac{\$close_t}{\$open_t} - 1, \quad r^{cc}_t = \frac{\$close_t}{\$close_{t-1}} - 1, \quad s^{cc}_t = \operatorname{sign}\left(r^{cc}_t\right), \quad v^{rel}_t = \frac{\$volume_t}{\frac{1}{5}\sum_{i=0}^{4} \$volume_{t-i}}, \quad SWID_t = s^{cc}_t \cdot |r^{intra}_t| \cdot v^{rel}_t
"""
import pandas as pd
import numpy as np

def calculate_signed_volume_weighted_intraday_dominance_1d(daily_pv_path='daily_pv.h5', output_path='result.h5'):
    df = pd.read_hdf(daily_pv_path, key='data')
    open_ = df['$open']
    close = df['$close']
    volume = df['$volume']

    grouped_close = close.groupby(level='instrument')
    prev_close = grouped_close.shift(1)

    r_intra = close / open_ - 1.0
    r_cc = close / prev_close - 1.0
    s_cc = np.sign(r_cc)

    v_bar_5 = volume.groupby(level='instrument').transform(lambda s: s.rolling(5, min_periods=5).mean())
    v_rel = volume / v_bar_5

    factor = s_cc * r_intra.abs() * v_rel
    factor = factor.replace([np.inf, -np.inf], np.nan)
    factor.name = 'signed_volume_weighted_intraday_dominance_1d'
    result = factor.to_frame()
    result = result.dropna()
    result.to_hdf(output_path, key='data', mode='w')
    return result

if __name__ == '__main__':
    result = calculate_signed_volume_weighted_intraday_dominance_1d()
    print(result)
    print(result.info())

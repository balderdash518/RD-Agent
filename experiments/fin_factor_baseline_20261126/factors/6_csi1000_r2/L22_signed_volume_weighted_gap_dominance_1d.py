"""run 6_csi1000_r2 loop 22 (accepted)
factor: signed_volume_weighted_gap_dominance_1d
description: [Price Behavior / Signed Volume-Weighted Gap Dominance Factor] Static 1-day factor that measures the signed, scale-free dominance of the overnight gap relative to the full-day move, amplified by relative volume. It multiplies the sign of the daily close-to-close return by the absolute overnight gap ratio, then weights by relative volume expansion to emphasize high-conviction overnight information. Positive values indicate the overnight gap has the same sign as the full-day move on high volume (strong continuation), while negative values indicate the overnight gap opposed the full-day direction on high volume (reversal). Bounded in spirit, scale-free, and orthogonal to the accepted absolute-magnitude information-ratio factors.
formulation: g_t = \frac{\$open_t}{\$close_{t-1}} - 1, \quad r^{cc}_t = \frac{\$close_t}{\$close_{t-1}} - 1, \quad s^{cc}_t = \operatorname{sign}\left(r^{cc}_t\right), \quad v^{rel}_t = \frac{\$volume_t}{\frac{1}{5}\sum_{i=0}^{4} \$volume_{t-i}}, \quad SVGD_t = s^{cc}_t \cdot |g_t| \cdot v^{rel}_t
"""
import pandas as pd
import numpy as np

def calculate_signed_volume_weighted_gap_dominance_1d():
    df = pd.read_hdf('daily_pv.h5', key='data')
    df = df[['$open', '$close', '$volume']].copy()
    df = df.sort_index()
    prev_close = df.groupby(level='instrument')['$close'].shift(1)
    gap = df['$open'] / prev_close - 1
    ret_cc = df['$close'] / prev_close - 1
    sign_cc = np.sign(ret_cc)
    vol = df['$volume']
    vol_ma5 = vol.groupby(level='instrument').rolling(window=5, min_periods=5).mean()
    vol_ma5 = vol_ma5.reset_index(level=0, drop=True)
    vol_rel = vol / vol_ma5
    factor = sign_cc * gap.abs() * vol_rel
    factor = factor.replace([np.inf, -np.inf], np.nan)
    factor.name = 'signed_volume_weighted_gap_dominance_1d'
    result = factor.to_frame()
    result = result.dropna()
    result = result.astype('float64')
    result.to_hdf('result.h5', key='data', mode='w')

if __name__ == '__main__':
    calculate_signed_volume_weighted_gap_dominance_1d()
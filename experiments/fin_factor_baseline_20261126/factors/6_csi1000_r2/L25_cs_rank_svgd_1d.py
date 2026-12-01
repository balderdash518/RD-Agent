"""run 6_csi1000_r2 loop 25 (accepted)
factor: cs_rank_svgd_1d
description: [Cross-Sectional Rank / Signed Volume-Weighted Gap Dominance Factor] Daily cross-sectional percentile rank (in [0,1]) of the signed volume-weighted gap dominance (SVGD) across the full CSI1000 universe. SVGD = sign(close_t/close_{t-1}-1) * |open_t/close_{t-1}-1| * (volume_t / mean(volume,5)). The rank transform converts the heavy-tailed raw dominance into a bounded, outlier-insensitive cross-sectional ordering, isolating persistent relative stock pressure that the LGBM can exploit to raise IC while preserving the low-turnover direction-aware properties of the raw signal.
formulation: g_t = \frac{\$open_t}{\$close_{t-1}} - 1, \quad r^{cc}_t = \frac{\$close_t}{\$close_{t-1}} - 1, \quad s^{cc}_t = \operatorname{sign}(r^{cc}_t), \quad v^{rel}_t = \frac{\$volume_t}{\frac{1}{5}\sum_{i=0}^{4} \$volume_{t-i}}, \quad SVGD_t = s^{cc}_t \cdot |g_t| \cdot v^{rel}_t, \quad F_t = \operatorname{rank}_{\text{cross-section}}(SVGD_t) \in [0,1]
"""
import pandas as pd

def calculate_cs_rank_svgd_1d():
    df = pd.read_hdf('daily_pv.h5', key='data')
    df = df[['$open', '$close', '$volume']].copy()
    df = df.sort_index()
    prev_close = df.groupby(level='instrument')['$close'].shift(1)
    gap = df['$open'] / prev_close - 1
    r_cc = df['$close'] / prev_close - 1
    sign_r = r_cc.apply(lambda x: 1 if x > 0 else (-1 if x < 0 else 0))
    vol = df['$volume']
    vol_mean5 = vol.groupby(level='instrument').rolling(window=5, min_periods=5).mean()
    vol_mean5 = vol_mean5.reset_index(level=0, drop=True)
    v_rel = vol / vol_mean5
    svgd = sign_r * gap.abs() * v_rel
    svgd.name = 'svgd'
    svgd_df = svgd.to_frame()
    rank_factor = svgd_df.groupby(level='datetime')['svgd'].rank(pct=True, method='average')
    rank_factor.name = 'cs_rank_svgd_1d'
    result = rank_factor.to_frame()
    result = result.dropna()
    result = result.astype('float64')
    result.to_hdf('result.h5', key='data', mode='w')

if __name__ == '__main__':
    calculate_cs_rank_svgd_1d()
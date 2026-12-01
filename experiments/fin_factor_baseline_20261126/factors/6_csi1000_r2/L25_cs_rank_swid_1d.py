"""run 6_csi1000_r2 loop 25 (accepted)
factor: cs_rank_swid_1d
description: [Cross-Sectional Rank / Signed Volume-Weighted Intraday Dominance Factor] Daily cross-sectional percentile rank (in [0,1]) of the signed volume-weighted intraday dominance (SWID) across the full CSI1000 universe. SWID = sign(close_t/close_{t-1}-1) * |close_t/open_t-1| * (volume_t / mean(volume,5)). The rank transform bounds the heavy-tailed raw signal and directly encodes cross-sectional ordering, improving the model's ability to separate winners from losers on a rank basis while inheriting the low-turnover, direction-aware properties of the raw dominance factor.
formulation: r^{intra}_t = \frac{\$close_t}{\$open_t} - 1, \quad r^{cc}_t = \frac{\$close_t}{\$close_{t-1}} - 1, \quad s^{cc}_t = \operatorname{sign}(r^{cc}_t), \quad v^{rel}_t = \frac{\$volume_t}{\frac{1}{5}\sum_{i=0}^{4} \$volume_{t-i}}, \quad SWID_t = s^{cc}_t \cdot |r^{intra}_t| \cdot v^{rel}_t, \quad F_t = \operatorname{rank}_{\text{cross-section}}(SWID_t) \in [0,1]
"""
import pandas as pd

def calculate_cs_rank_swid_1d():
    df = pd.read_hdf('daily_pv.h5', key='data')
    df = df[['$open', '$close', '$volume']].copy()
    df = df.sort_index()
    grouped = df.groupby(level='instrument')
    prev_close = grouped['$close'].shift(1)
    r_cc = df['$close'] / prev_close - 1
    r_intra = df['$close'] / df['$open'] - 1
    sign_cc = r_cc.apply(lambda x: 1 if x > 0 else (-1 if x < 0 else 0))
    # trailing 5-day mean volume ending on t (includes t)
    vol_mean = grouped['$volume'].rolling(window=5, min_periods=5).mean()
    vol_mean = vol_mean.reset_index(level=0, drop=True)
    v_rel = df['$volume'] / vol_mean
    swid = sign_cc * r_intra.abs() * v_rel
    swid = swid.replace([float('inf'), float('-inf')], pd.NA)
    # cross-sectional percentile rank per day
    factor = swid.groupby(level='datetime').rank(pct=True)
    factor = factor.replace([float('inf'), float('-inf')], pd.NA)
    factor.name = 'cs_rank_swid_1d'
    result = factor.to_frame()
    result = result.dropna()
    result = result.astype('float64')
    result.to_hdf('result.h5', key='data', mode='w')

if __name__ == '__main__':
    calculate_cs_rank_swid_1d()
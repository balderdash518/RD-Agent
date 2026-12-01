"""run 6_csi1000_r2 loop 5 (accepted)
factor: volume_weighted_gap_5d
description: [Price Behavior / Volume-Weighted Overnight Information] Static 5-day volume-weighted average of the overnight gap ratio, weighting each day's overnight price change by the volume traded that day. Captures overnight information flow weighted by trading conviction. It is economically distinct from the raw 1-day overnight gap (Trial 1) and from volume-weighted close-to-close return (Trial 4) because it isolates the overnight component and is less noisy than the raw 1-day gap.
formulation: g_t = \frac{\$open_t}{\$close_{t-1}} - 1, \quad VWGap_5_t = \frac{\sum_{i=0}^{4} g_{t-i} \cdot \$volume_{t-i}}{\sum_{i=0}^{4} \$volume_{t-i}}
"""
import pandas as pd

def calculate_volume_weighted_gap_5d():
    df = pd.read_hdf('daily_pv.h5', key='data')
    df = df[['$open', '$close', '$volume']].copy()
    df = df.sort_index()
    prev_close = df.groupby(level='instrument')['$close'].shift(1)
    gap = df['$open'] / prev_close - 1
    df['gap'] = gap
    weighted_gap = df['gap'] * df['$volume']
    weighted_gap.name = 'weighted_gap'
    vol = df['$volume']
    num = weighted_gap.groupby(level='instrument').rolling(window=5, min_periods=5).sum()
    den = vol.groupby(level='instrument').rolling(window=5, min_periods=5).sum()
    num = num.reset_index(level=0, drop=True)
    den = den.reset_index(level=0, drop=True)
    den = den.replace(0, pd.NA)
    factor = num / den
    factor = factor.replace([float('inf'), float('-inf')], pd.NA)
    factor.name = 'volume_weighted_gap_5d'
    result = factor.to_frame()
    result = result.dropna()
    result = result.astype('float64')
    result.to_hdf('result.h5', key='data', mode='w')

if __name__ == '__main__':
    calculate_volume_weighted_gap_5d()
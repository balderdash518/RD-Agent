"""run 6_csi1000_r2 loop 5 (accepted)
factor: unknown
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
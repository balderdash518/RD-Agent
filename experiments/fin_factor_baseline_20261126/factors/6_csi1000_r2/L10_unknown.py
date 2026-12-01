"""run 6_csi1000_r2 loop 10 (accepted)
factor: unknown
"""
import pandas as pd

def calculate_overnight_gap_dispersion_5d():
    df = pd.read_hdf('daily_pv.h5', key='data')
    df = df[['$open', '$close']].copy()
    df = df.sort_index()
    prev_close = df.groupby(level='instrument')['$close'].shift(1)
    gap = df['$open'] / prev_close - 1
    cc_ret = df['$close'] / prev_close - 1
    diff = (gap - cc_ret).abs()
    factor = diff.groupby(level='instrument').rolling(5).mean().reset_index(level=0, drop=True)
    factor.name = 'overnight_gap_dispersion_5d'
    result = factor.to_frame()
    result = result.dropna()
    result.to_hdf('result.h5', key='data', mode='w')

if __name__ == '__main__':
    calculate_overnight_gap_dispersion_5d()

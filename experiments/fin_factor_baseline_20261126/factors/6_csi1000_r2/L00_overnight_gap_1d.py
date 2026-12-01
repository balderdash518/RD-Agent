"""run 6_csi1000_r2 loop 0 (accepted)
factor: overnight_gap_1d
description: [Price Behavior / Overnight Information Factor] Captures the overnight return gap between the previous day's close and today's open, reflecting overnight information flow and sentiment shifts. A static 1-day lookback, near-orthogonal to intraday and momentum factors.
formulation: Gap_t = \frac{\$open_t}{\$close_{t-1}} - 1
"""
import pandas as pd

def calculate_overnight_gap_1d():
    df = pd.read_hdf('daily_pv.h5', key='data')
    df = df[['$open', '$close']].copy()
    df = df.sort_index()
    prev_close = df.groupby(level='instrument')['$close'].shift(1)
    factor = df['$open'] / prev_close - 1
    factor.name = 'overnight_gap_1d'
    result = factor.to_frame()
    result = result.dropna()
    result.to_hdf('result.h5', key='data', mode='w')

if __name__ == '__main__':
    calculate_overnight_gap_1d()

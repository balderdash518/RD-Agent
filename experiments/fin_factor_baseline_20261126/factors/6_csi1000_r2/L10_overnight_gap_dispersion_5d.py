"""run 6_csi1000_r2 loop 10 (accepted)
factor: overnight_gap_dispersion_5d
description: [Price Behavior / Intraday Dispersion of Overnight Information] Static 5-day average of the absolute difference between the day's overnight gap and the day's close-to-close return. This measures how much of the daily close-to-close return is realized through the overnight jump versus intraday drift. Large values indicate 'jump-style' information arrival (gap dominates), small values indicate smooth intraday price discovery. It is a low-turnover, volatility-type signal orthogonal to the rejected overnight gap volatility (which measured dispersion of gap returns) and to the accepted gap-adjusted momentum (which measures net direction).
formulation: g_t = \frac{\$open_t}{\$close_{t-1}} - 1, \quad r^{cc}_t = \frac{\$close_t}{\$close_{t-1}} - 1, \quad D_5_t = \frac{1}{5} \sum_{i=0}^{4} |g_{t-i} - r^{cc}_{t-i}|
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

"""run 6_csi1000_r2 loop 10 (accepted)
factor: overnight_gap_to_intraday_ratio_1d
description: [Price Behavior / Overnight-to-Intraday Information Ratio] Static 1-day ratio of the absolute overnight gap to the absolute intraday return, rescaled to a bounded [-1, 1] range. This factor measures the relative dominance of overnight information flow versus intraday price discovery for a given day. When the overnight gap is large relative to the intraday move, the close-to-open information is the primary driver; when the intraday move dominates, continuous trading conveys more information. The factor is near-orthogonal to the raw level factors already in SOTA and to their 5-day smoothed/autocorrelated variants, and it is extremely fast to compute.
formulation: g_t = \frac{\$open_t}{\$close_{t-1}} - 1, \quad r^{intra}_t = \frac{\$close_t}{\$open_t} - 1, \quad R_t = \frac{|g_t| - |r^{intra}_t|}{|g_t| + |r^{intra}_t| + \epsilon}
"""
import pandas as pd

def calculate_overnight_gap_to_intraday_ratio_1d():
    df = pd.read_hdf('daily_pv.h5', key='data')
    df = df[['$open', '$close']].copy()
    df = df.sort_index()
    prev_close = df.groupby(level='instrument')['$close'].shift(1)
    g = df['$open'] / prev_close - 1
    r_intra = df['$close'] / df['$open'] - 1
    eps = 1e-8
    factor = (g.abs() - r_intra.abs()) / (g.abs() + r_intra.abs() + eps)
    factor.name = 'overnight_gap_to_intraday_ratio_1d'
    result = factor.to_frame()
    result = result.dropna()
    result.to_hdf('result.h5', key='data', mode='w')

if __name__ == '__main__':
    calculate_overnight_gap_to_intraday_ratio_1d()

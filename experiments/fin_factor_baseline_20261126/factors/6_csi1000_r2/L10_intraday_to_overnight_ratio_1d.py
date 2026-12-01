"""run 6_csi1000_r2 loop 10 (accepted)
factor: intraday_to_overnight_ratio_1d
description: [Price Behavior / Intraday-to-Overnight Information Ratio] Static 1-day ratio of the absolute intraday return to the absolute overnight gap, rescaled to a bounded [-1, 1] range. This is the complementary view of the overnight/intraday balance: positive values indicate intraday trading dominates the day's information flow, negative values indicate overnight news dominates. It is economically distinct from the raw level factors and from the autocorrelation/aggregate variants, and captures the microstructure split between continuous and overnight trading.
formulation: g_t = \frac{\$open_t}{\$close_{t-1}} - 1, \quad r^{intra}_t = \frac{\$close_t}{\$open_t} - 1, \quad Q_t = \frac{|r^{intra}_t| - |g_t|}{|r^{intra}_t| + |g_t| + \epsilon}
"""
import pandas as pd


def calculate_intraday_to_overnight_ratio_1d():
    df = pd.read_hdf('daily_pv.h5', key='data')
    df = df[['$open', '$close']].copy()
    df = df.sort_index()

    prev_close = df.groupby(level='instrument')['$close'].shift(1)

    g = df['$open'] / prev_close - 1.0
    r_intra = df['$close'] / df['$open'] - 1.0

    abs_intra = r_intra.abs()
    abs_gap = g.abs()

    eps = 1e-8
    factor = (abs_intra - abs_gap) / (abs_intra + abs_gap + eps)
    factor.name = 'intraday_to_overnight_ratio_1d'

    result = factor.to_frame()
    result = result.dropna()
    result = result.replace([float('inf'), float('-inf')], pd.NA).dropna()
    result.to_hdf('result.h5', key='data', mode='w')


if __name__ == '__main__':
    calculate_intraday_to_overnight_ratio_1d()

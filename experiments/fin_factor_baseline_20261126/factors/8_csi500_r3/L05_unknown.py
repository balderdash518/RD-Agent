"""run 8_csi500_r3 loop 5 (accepted)
factor: unknown
"""
import pandas as pd
import numpy as np

def calculate_intraday_momentum_vol_norm_10d(daily_pv_path='daily_pv.h5', output_path='result.h5'):
    df = pd.read_hdf(daily_pv_path, key='data')
    df = df[['$open', '$close']].copy()
    df = df.sort_index()
    df['intraday_ret'] = df['$close'] / df['$open'] - 1

    window = 10
    eps = 1e-8

    def calc_factor(group):
        ret = group['intraday_ret']
        roll_mean = ret.rolling(window, min_periods=window).mean()
        roll_std = ret.rolling(window, min_periods=window).std(ddof=0)
        factor = roll_mean / (roll_std + eps)
        return factor

    factor_series = df.groupby(level='instrument', group_keys=False).apply(calc_factor)
    factor_series.name = 'intraday_momentum_vol_norm_10d'
    result = factor_series.to_frame()
    result = result.dropna(subset=['intraday_momentum_vol_norm_10d'])
    result.to_hdf(output_path, key='data', mode='w')
    return result

if __name__ == '__main__':
    result = calculate_intraday_momentum_vol_norm_10d()
    print(result.head())
    print(result.shape)

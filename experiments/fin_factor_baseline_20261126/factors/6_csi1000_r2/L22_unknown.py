"""run 6_csi1000_r2 loop 22 (accepted)
factor: unknown
"""
import pandas as pd
import numpy as np

def calculate_signed_volume_weighted_intraday_dominance_1d(daily_pv_path='daily_pv.h5', output_path='result.h5'):
    df = pd.read_hdf(daily_pv_path, key='data')
    open_ = df['$open']
    close = df['$close']
    volume = df['$volume']

    grouped_close = close.groupby(level='instrument')
    prev_close = grouped_close.shift(1)

    r_intra = close / open_ - 1.0
    r_cc = close / prev_close - 1.0
    s_cc = np.sign(r_cc)

    v_bar_5 = volume.groupby(level='instrument').transform(lambda s: s.rolling(5, min_periods=5).mean())
    v_rel = volume / v_bar_5

    factor = s_cc * r_intra.abs() * v_rel
    factor = factor.replace([np.inf, -np.inf], np.nan)
    factor.name = 'signed_volume_weighted_intraday_dominance_1d'
    result = factor.to_frame()
    result = result.dropna()
    result.to_hdf(output_path, key='data', mode='w')
    return result

if __name__ == '__main__':
    result = calculate_signed_volume_weighted_intraday_dominance_1d()
    print(result)
    print(result.info())

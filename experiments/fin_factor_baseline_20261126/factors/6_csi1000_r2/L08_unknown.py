"""run 6_csi1000_r2 loop 8 (accepted)
factor: unknown
"""
import pandas as pd
import numpy as np

def calculate_dollar_volume_adjusted_reversal_5d_20d(daily_pv_path='daily_pv.h5', output_path='result.h5'):
    df = pd.read_hdf(daily_pv_path, key='data')
    close = df['$close']
    volume = df['$volume']
    # 5-day close-to-close return: close_t / close_{t-5} - 1
    ret_5d = close.groupby(level='instrument').pct_change(5)
    # 20-day average dollar volume: mean of close*volume over past 20 days
    dollar_volume = close * volume
    adv_20 = dollar_volume.groupby(level='instrument').rolling(window=20, min_periods=20).mean().reset_index(level=0, drop=True)
    # Align indices
    adv_20 = adv_20.reindex(ret_5d.index)
    # Dollar-volume-adjusted reversal factor
    epsilon = 1e-8
    factor = ret_5d / (adv_20 + epsilon)
    factor = factor.replace([np.inf, -np.inf], np.nan)
    factor.name = 'dollar_volume_adjusted_reversal_5d_20d'
    result = factor.to_frame()
    result = result.dropna()
    result.to_hdf(output_path, key='data', mode='w')
    return result

if __name__ == '__main__':
    result = calculate_dollar_volume_adjusted_reversal_5d_20d()
    print(result)
    print(result.info())

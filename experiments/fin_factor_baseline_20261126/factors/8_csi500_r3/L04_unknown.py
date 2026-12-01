"""run 8_csi500_r3 loop 4 (accepted)
factor: unknown
"""
import pandas as pd
import numpy as np

def calculate_intraday_momentum_5d():
    df = pd.read_hdf('daily_pv.h5', key='data')
    df = df.reset_index()
    df = df.sort_values(['instrument', 'datetime'])
    df['intraday_ret'] = df['$close'] / df['$open'] - 1.0
    df['intraday_momentum_5d'] = df.groupby('instrument')['intraday_ret'].transform(
        lambda x: x.rolling(window=5, min_periods=5).mean()
    )
    result = df[['datetime', 'instrument', 'intraday_momentum_5d']].dropna()
    result = result.set_index(['datetime', 'instrument'])
    result = result.rename(columns={'intraday_momentum_5d': 'intraday_momentum_5d'})
    result.to_hdf('result.h5', key='data')
    print(result)

if __name__ == '__main__':
    calculate_intraday_momentum_5d()

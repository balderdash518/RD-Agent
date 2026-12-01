"""run 3_csi1000_r1 loop 14 (accepted)
factor: unknown
"""
import pandas as pd
import numpy as np

def calculate_Total_Volatility_20D():
    df = pd.read_hdf('daily_pv.h5', key='data')
    df = df.reset_index()
    df = df.sort_values(['instrument', 'datetime'])

    # Compute daily returns
    close = df['$close']
    prev_close = df.groupby('instrument')['$close'].shift(1)
    df['ret'] = close / prev_close - 1.0

    # 20-day rolling standard deviation of daily returns (sample std, ddof=1)
    df['vol_20'] = df.groupby('instrument')['ret'].transform(
        lambda x: x.rolling(window=20, min_periods=20).std(ddof=1)
    )

    # Negate volatility for low-volatility anomaly
    df['factor'] = -df['vol_20']

    result = pd.DataFrame({
        'Total_Volatility_20D': df['factor'].values
    }, index=pd.MultiIndex.from_arrays([df['datetime'].values, df['instrument'].values], names=['datetime', 'instrument']))

    result = result.dropna()
    result.to_hdf('result.h5', key='data')
    print(result)

if __name__ == '__main__':
    calculate_Total_Volatility_20D()
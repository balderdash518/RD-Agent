"""run 3_csi1000_r1 loop 14 (accepted)
factor: Total_Volatility_20D
description: [Volatility Factor] 20-day realized volatility of raw daily returns, negated to capture the low-volatility anomaly. This is the sample standard deviation of the daily returns over the trailing 20 trading days. A higher (negated) value indicates lower total volatility, which is hypothesized to earn higher future returns in the csi1000 universe.
formulation: TVOL_{20D,t} = -\sqrt{\frac{1}{N-1}\sum_{i=0}^{19} \left(R_{t-i} - \bar{R}_t\right)^2}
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
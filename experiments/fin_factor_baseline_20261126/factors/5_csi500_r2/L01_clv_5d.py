"""run 5_csi500_r2 loop 1 (accepted)
factor: clv_5d
description: [Microstructure/Order-Flow Factor] 5-day average Close Location Value (CLV = (Close-Low)/(High-Low)), a proxy for intraday buying/selling pressure and order-flow imbalance. Values near 1 indicate closes near the high (buying pressure), near 0 indicate closes near the low (selling pressure).
formulation: CLV_{5,t} = \frac{1}{5}\sum_{i=1}^{5}\frac{Close_{t-i} - Low_{t-i}}{High_{t-i} - Low_{t-i}}
"""
import pandas as pd
import numpy as np

def calculate_clv_5d(daily_pv_path='daily_pv.h5', output_path='result.h5'):
    df = pd.read_hdf(daily_pv_path, key='data')
    df = df.sort_index()

    close_ = df['$close']
    high_ = df['$high']
    low_ = df['$low']

    # CLV on day t: (Close - Low) / (High - Low)
    denom = high_ - low_
    # avoid division by zero: if high == low, set CLV to NaN (will be excluded from mean)
    clv = (close_ - low_) / denom.replace(0, np.nan)

    # 5-day rolling average of CLV, using days t-1..t-5
    clv_shifted = clv.groupby(level='instrument').shift(1)
    factor = clv_shifted.groupby(level='instrument').rolling(window=5, min_periods=5).mean()
    factor = factor.reset_index(level=0, drop=True)

    result = factor.to_frame(name='clv_5d')
    result = result.dropna()
    result = result.sort_index()

    result.to_hdf(output_path, key='data', mode='w')
    print(result)
    return result

if __name__ == '__main__':
    calculate_clv_5d()
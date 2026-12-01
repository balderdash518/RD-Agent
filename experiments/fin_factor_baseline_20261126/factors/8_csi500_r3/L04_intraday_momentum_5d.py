"""run 8_csi500_r3 loop 4 (accepted)
factor: intraday_momentum_5d
description: [Intraday Price Dynamics Factor] Five-day average intraday momentum, capturing the persistent component of open-to-close returns. The intraday return is defined as the return from the open to the close on the same day, and the factor averages this return over the past 5 trading days. This factor follows the intraday trend, reflecting continued buying or selling pressure within trading hours, which may predict future returns over a short horizon.
formulation: \text{IntradayRet}_t = \frac{Close_t}{Open_t} - 1. \quad \text{factor}_t = \frac{1}{5} \sum_{i=1}^{5} \text{IntradayRet}_{t-i+1}.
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

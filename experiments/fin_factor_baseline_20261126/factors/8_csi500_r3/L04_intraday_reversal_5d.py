"""run 8_csi500_r3 loop 4 (accepted)
factor: intraday_reversal_5d
description: [Intraday Price Dynamics Factor] Five-day average intraday reversal, capturing the mean-reverting behavior of open-to-close returns. The intraday return is defined as the return from the open to the close on the same day, and the factor averages the negative of this return over the past 5 trading days. This factor bets on the reversal of intraday price movements, reflecting short-term overreaction or liquidity effects that are distinct from overnight information.
formulation: \text{IntradayRet}_t = \frac{Close_t}{Open_t} - 1. \quad \text{factor}_t = -\frac{1}{5} \sum_{i=1}^{5} \text{IntradayRet}_{t-i+1}.
"""
import pandas as pd
import numpy as np

def calculate_intraday_reversal_5d(daily_pv_path='daily_pv.h5', output_path='result.h5'):
    df = pd.read_hdf(daily_pv_path, key='data')
    df = df[['$open', '$close']].copy()
    df = df.sort_index()
    df['intraday_ret'] = (df['$close'] - df['$open']) / df['$open']
    window = 5
    factor = -df.groupby(level='instrument')['intraday_ret'].transform(
        lambda s: s.rolling(window, min_periods=window).mean()
    )
    result = factor.to_frame(name='intraday_reversal_5d')
    result = result.dropna(subset=['intraday_reversal_5d'])
    result.to_hdf(output_path, key='data', mode='w')
    return result

if __name__ == '__main__':
    result = calculate_intraday_reversal_5d()
    print(result.head())
    print(result.shape)

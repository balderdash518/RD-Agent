"""run 8_csi500_r3 loop 5 (accepted)
factor: intraday_reversal_vol_norm_10d
description: [Intraday Price Dynamics Factor] Ten-day volatility-normalized intraday reversal. This factor captures the mean-reverting behavior of open-to-close returns, scaled by the volatility of intraday returns over the same window. The normalization aims to enhance the signal-to-noise ratio by downweighting periods of high intraday volatility, while the 10-day window provides a smoother signal than the 5-day version.
formulation: \text{IntradayRet}_t = \frac{Close_t}{Open_t} - 1. \quad \sigma^{IR}_t = \sqrt{\frac{1}{10} \sum_{i=1}^{10} \left( \text{IntradayRet}_{t-i+1} - \overline{\text{IntradayRet}} \right)^2}, \quad \overline{\text{IntradayRet}} = \frac{1}{10} \sum_{i=1}^{10} \text{IntradayRet}_{t-i+1}. \quad \text{factor}_t = -\frac{1}{10} \sum_{i=1}^{10} \frac{\text{IntradayRet}_{t-i+1}}{\sigma^{IR}_t + \epsilon}, \quad \epsilon = 1 \times 10^{-8}.
"""
import pandas as pd
import numpy as np

def calculate_intraday_reversal_vol_norm_10d(daily_pv_path='daily_pv.h5', output_path='result.h5'):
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
        # factor = - mean( ret_{t-i+1} / (std_t + eps) ) over i=1..10
        # This equals -(rolling mean of ret) / (rolling std + eps)
        factor = - roll_mean / (roll_std + eps)
        return factor

    factor_series = df.groupby(level='instrument', group_keys=False).apply(calc_factor)
    factor_series.name = 'intraday_reversal_vol_norm_10d'
    result = factor_series.to_frame()
    result = result.dropna(subset=['intraday_reversal_vol_norm_10d'])
    result.to_hdf(output_path, key='data', mode='w')
    return result

if __name__ == '__main__':
    result = calculate_intraday_reversal_vol_norm_10d()
    print(result.head())
    print(result.shape)

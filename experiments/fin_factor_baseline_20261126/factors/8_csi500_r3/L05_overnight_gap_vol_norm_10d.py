"""run 8_csi500_r3 loop 5 (accepted)
factor: overnight_gap_vol_norm_10d
description: [Intraday Price Dynamics Factor] Ten-day volatility-normalized overnight gap. This factor captures the persistent component of close-to-open price movements, scaled by the volatility of the overnight gap itself over the same window. The normalization aims to amplify the signal-to-noise ratio by reducing the influence of high-volatility periods, while the longer 10-day window smooths the signal relative to the previously successful 5-day version.
formulation: \text{Gap}_t = \frac{Open_t}{Close_{t-1}} - 1. \quad \sigma^{Gap}_t = \sqrt{\frac{1}{10} \sum_{i=1}^{10} \left( \text{Gap}_{t-i+1} - \overline{\text{Gap}} \right)^2}, \quad \overline{\text{Gap}} = \frac{1}{10} \sum_{i=1}^{10} \text{Gap}_{t-i+1}. \quad \text{factor}_t = \frac{1}{10} \sum_{i=1}^{10} \frac{\text{Gap}_{t-i+1}}{\sigma^{Gap}_t + \epsilon}, \quad \epsilon = 1 \times 10^{-8}.
"""
import pandas as pd
import numpy as np

def calculate_overnight_gap_vol_norm_10d(daily_pv_path='daily_pv.h5', output_path='result.h5'):
    df = pd.read_hdf(daily_pv_path, key='data')
    df = df[['$open', '$close']].copy()
    df = df.sort_index()
    df['prev_close'] = df.groupby(level='instrument')['$close'].shift(1)
    df['overnight_gap'] = df['$open'] / df['prev_close'] - 1

    window = 10
    eps = 1e-8

    def calc_factor(group):
        gap = group['overnight_gap']
        roll_std = gap.rolling(window, min_periods=window).std(ddof=0)
        normalized_gap = gap / (roll_std + eps)
        factor = normalized_gap.rolling(window, min_periods=window).mean()
        return factor

    factor_series = df.groupby(level='instrument', group_keys=False).apply(calc_factor)
    factor_series.name = 'overnight_gap_vol_norm_10d'
    result = factor_series.to_frame()
    result = result.dropna(subset=['overnight_gap_vol_norm_10d'])
    result.to_hdf(output_path, key='data', mode='w')
    return result

if __name__ == '__main__':
    result = calculate_overnight_gap_vol_norm_10d()
    print(result.head())
    print(result.shape)

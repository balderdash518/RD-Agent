"""run 8_csi500_r3 loop 25 (accepted)
factor: overnight_gap_asym_vol_norm_10d
description: [Intraday Price Dynamics Factor] Ten-day volatility-normalized overnight gap with asymmetric volatility normalization. The volatility used to normalize positive gaps is the standard deviation of positive gaps over the past 10 days, and the volatility for negative gaps is the standard deviation of negative gaps (in absolute value) over the past 10 days. This accounts for the empirically observed asymmetry in overnight return volatility and aims to enhance signal-to-noise ratio while preserving the directional signal of the proven 10-day volatility-normalized overnight gap factor.
formulation: \text{Gap}_t = \frac{Open_t}{Close_{t-1}} - 1. \quad \text{Gap}^{+}_t = \max(\text{Gap}_t, 0), \quad \text{Gap}^{-}_t = \max(-\text{Gap}_t, 0). \quad \sigma^{+}_{10,t} = \sqrt{\frac{1}{10} \sum_{i=1}^{10} \left( \text{Gap}^{+}_{t-i+1} - \overline{\text{Gap}^{+}} \right)^2}, \quad \overline{\text{Gap}^{+}} = \frac{1}{10} \sum_{i=1}^{10} \text{Gap}^{+}_{t-i+1}. \quad \sigma^{-}_{10,t} = \sqrt{\frac{1}{10} \sum_{i=1}^{10} \left( \text{Gap}^{-}_{t-i+1} - \overline{\text{Gap}^{-}} \right)^2}, \quad \overline{\text{Gap}^{-}} = \frac{1}{10} \sum_{i=1}^{10} \text{Gap}^{-}_{t-i+1}. \quad \text{factor}_t = \frac{1}{10} \sum_{i=1}^{10} \left( \frac{\text{Gap}^{+}_{t-i+1}}{\sigma^{+}_{10,t} + \epsilon} - \frac{\text{Gap}^{-}_{t-i+1}}{\sigma^{-}_{10,t} + \epsilon} \right), \quad \epsilon = 1 \times 10^{-8}.
"""
import pandas as pd
import numpy as np

def calculate_overnight_gap_asym_vol_norm_10d(daily_pv_path='daily_pv.h5', output_path='result.h5'):
    df = pd.read_hdf(daily_pv_path, key='data')
    df = df[['$open', '$close']].copy()
    df = df.sort_index()
    df['prev_close'] = df.groupby(level='instrument')['$close'].shift(1)
    df['overnight_gap'] = df['$open'] / df['prev_close'] - 1

    window = 10
    eps = 1e-8

    def calc_factor(group):
        gap = group['overnight_gap']
        pos_gap = gap.clip(lower=0)
        neg_gap = (-gap).clip(lower=0)

        roll_std_pos = pos_gap.rolling(window, min_periods=window).std(ddof=0)
        roll_std_neg = neg_gap.rolling(window, min_periods=window).std(ddof=0)

        roll_sum_pos = pos_gap.rolling(window, min_periods=window).sum()
        roll_sum_neg = neg_gap.rolling(window, min_periods=window).sum()

        term_pos = roll_sum_pos / (roll_std_pos + eps)
        term_neg = roll_sum_neg / (roll_std_neg + eps)

        factor = (term_pos - term_neg) / window
        return factor

    factor_series = df.groupby(level='instrument', group_keys=False).apply(calc_factor)
    factor_series.name = 'overnight_gap_asym_vol_norm_10d'
    result = factor_series.to_frame()
    result = result.dropna(subset=['overnight_gap_asym_vol_norm_10d'])
    result.to_hdf(output_path, key='data', mode='w')
    return result

if __name__ == '__main__':
    result = calculate_overnight_gap_asym_vol_norm_10d()
    print(result.head())
    print(result.shape)

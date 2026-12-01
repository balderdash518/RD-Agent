"""run 8_csi500_r3 loop 35 (accepted)
factor: overnight_gap_asym_abs_intraday_weighted_vol_norm_10d
description: [Intraday Price Dynamics Factor] Ten-day asymmetric volatility-normalized overnight gap weighted by the absolute intraday return. This factor builds on Trial 26's asymmetric overnight gap normalization but multiplies each daily gap component (positive or negative) by the absolute intraday return on the same day before averaging. The weighting emphasizes overnight gaps accompanied by large intraday price movements, capturing high-conviction signals while preserving the proven asymmetric volatility scaling.
formulation: \text{Gap}_t = \frac{Open_t}{Close_{t-1}} - 1, \quad \text{IntradayRet}_t = \frac{Close_t}{Open_t} - 1. \quad \text{Gap}^{+}_t = \max(\text{Gap}_t, 0), \quad \text{Gap}^{-}_t = \max(-\text{Gap}_t, 0). \quad \sigma^{+}_{10,t} = \sqrt{\frac{1}{10} \sum_{i=1}^{10} \left( \text{Gap}^{+}_{t-i+1} - \overline{\text{Gap}^{+}} \right)^2}, \quad \overline{\text{Gap}^{+}} = \frac{1}{10} \sum_{i=1}^{10} \text{Gap}^{+}_{t-i+1}. \quad \sigma^{-}_{10,t} = \sqrt{\frac{1}{10} \sum_{i=1}^{10} \left( \text{Gap}^{-}_{t-i+1} - \overline{\text{Gap}^{-}} \right)^2}, \quad \overline{\text{Gap}^{-}} = \frac{1}{10} \sum_{i=1}^{10} \text{Gap}^{-}_{t-i+1}. \quad \text{factor}_t = \frac{1}{10} \sum_{i=1}^{10} \left( \frac{\text{Gap}^{+}_{t-i+1}}{\sigma^{+}_{10,t} + \epsilon} - \frac{\text{Gap}^{-}_{t-i+1}}{\sigma^{-}_{10,t} + \epsilon} \right) \cdot \left| \text{IntradayRet}_{t-i+1} \right|, \quad \epsilon = 1 \times 10^{-8}.
"""
import pandas as pd
import numpy as np

def calculate_overnight_gap_asym_abs_intraday_weighted_vol_norm_10d(daily_pv_path='daily_pv.h5', output_path='result.h5'):
    df = pd.read_hdf(daily_pv_path, key='data')
    df = df[['$open', '$close']].copy()
    df = df.sort_index()
    df['prev_close'] = df.groupby(level='instrument')['$close'].shift(1)
    df['overnight_gap'] = df['$open'] / df['prev_close'] - 1
    df['intraday_ret'] = df['$close'] / df['$open'] - 1
    df['abs_intraday_ret'] = df['intraday_ret'].abs()

    window = 10
    eps = 1e-8

    def calc_factor(group):
        gap = group['overnight_gap']
        abs_intraday = group['abs_intraday_ret']
        pos_gap = gap.clip(lower=0)
        neg_gap = (-gap).clip(lower=0)

        roll_std_pos = pos_gap.rolling(window, min_periods=window).std(ddof=0)
        roll_std_neg = neg_gap.rolling(window, min_periods=window).std(ddof=0)

        weight = abs_intraday
        weighted_pos = pos_gap * weight
        weighted_neg = neg_gap * weight

        roll_sum_pos = weighted_pos.rolling(window, min_periods=window).sum()
        roll_sum_neg = weighted_neg.rolling(window, min_periods=window).sum()

        term_pos = roll_sum_pos / (roll_std_pos + eps)
        term_neg = roll_sum_neg / (roll_std_neg + eps)

        factor = (term_pos - term_neg) / window
        return factor

    factor_series = df.groupby(level='instrument', group_keys=False).apply(calc_factor)
    factor_series.name = 'overnight_gap_asym_abs_intraday_weighted_vol_norm_10d'
    result = factor_series.to_frame()
    result = result.dropna(subset=['overnight_gap_asym_abs_intraday_weighted_vol_norm_10d'])
    result.to_hdf(output_path, key='data', mode='w')
    return result

if __name__ == '__main__':
    result = calculate_overnight_gap_asym_abs_intraday_weighted_vol_norm_10d()
    print(result.head())
    print(result.shape)

"""run 8_csi500_r3 loop 35 (accepted)
factor: intraday_reversal_asym_abs_gap_weighted_vol_norm_10d
description: [Intraday Price Dynamics Factor] Ten-day asymmetric volatility-normalized intraday reversal weighted by the absolute overnight gap. This factor builds on Trial 26's asymmetric intraday reversal normalization but multiplies each daily intraday return component (positive or negative) by the absolute overnight gap on the same day before averaging. The weighting emphasizes intraday reversals that follow large overnight moves, capturing conditional mean reversion while preserving the proven asymmetric volatility scaling.
formulation: \text{IntradayRet}_t = \frac{Close_t}{Open_t} - 1, \quad \text{Gap}_t = \frac{Open_t}{Close_{t-1}} - 1. \quad \text{IR}^{+}_t = \max(\text{IntradayRet}_t, 0), \quad \text{IR}^{-}_t = \max(-\text{IntradayRet}_t, 0). \quad \sigma^{+}_{10,t} = \sqrt{\frac{1}{10} \sum_{i=1}^{10} \left( \text{IR}^{+}_{t-i+1} - \overline{\text{IR}^{+}} \right)^2}, \quad \overline{\text{IR}^{+}} = \frac{1}{10} \sum_{i=1}^{10} \text{IR}^{+}_{t-i+1}. \quad \sigma^{-}_{10,t} = \sqrt{\frac{1}{10} \sum_{i=1}^{10} \left( \text{IR}^{-}_{t-i+1} - \overline{\text{IR}^{-}} \right)^2}, \quad \overline{\text{IR}^{-}} = \frac{1}{10} \sum_{i=1}^{10} \text{IR}^{-}_{t-i+1}. \quad \text{factor}_t = -\frac{1}{10} \sum_{i=1}^{10} \left( \frac{\text{IR}^{+}_{t-i+1}}{\sigma^{+}_{10,t} + \epsilon} - \frac{\text{IR}^{-}_{t-i+1}}{\sigma^{-}_{10,t} + \epsilon} \right) \cdot \left| \text{Gap}_{t-i+1} \right|, \quad \epsilon = 1 \times 10^{-8}.
"""
import pandas as pd
import numpy as np

def calculate_intraday_reversal_asym_abs_gap_weighted_vol_norm_10d(daily_pv_path='daily_pv.h5', output_path='result.h5'):
    df = pd.read_hdf(daily_pv_path, key='data')
    df = df[['$open', '$close']].copy()
    df = df.sort_index()
    df['intraday_ret'] = df['$close'] / df['$open'] - 1
    df['gap'] = df['$open'] / df.groupby(level='instrument')['$close'].shift(1) - 1

    window = 10
    eps = 1e-8

    def calc_factor(group):
        ret = group['intraday_ret']
        ir_pos = np.maximum(ret, 0)
        ir_neg = np.maximum(-ret, 0)
        gap_abs = group['gap'].abs()

        mean_pos = ir_pos.rolling(window, min_periods=window).mean()
        mean_neg = ir_neg.rolling(window, min_periods=window).mean()
        std_pos = ir_pos.rolling(window, min_periods=window).std(ddof=0)
        std_neg = ir_neg.rolling(window, min_periods=window).std(ddof=0)

        weighted_pos = (ir_pos / (std_pos + eps)) * gap_abs
        weighted_neg = (ir_neg / (std_neg + eps)) * gap_abs

        factor = -(weighted_pos.rolling(window, min_periods=window).mean() -
                   weighted_neg.rolling(window, min_periods=window).mean())
        return factor

    factor_series = df.groupby(level='instrument', group_keys=False).apply(calc_factor)
    factor_series.name = 'intraday_reversal_asym_abs_gap_weighted_vol_norm_10d'
    result = factor_series.to_frame()
    result = result.dropna(subset=['intraday_reversal_asym_abs_gap_weighted_vol_norm_10d'])
    result.to_hdf(output_path, key='data', mode='w')
    return result

if __name__ == '__main__':
    result = calculate_intraday_reversal_asym_abs_gap_weighted_vol_norm_10d()
    print(result.head())
    print(result.shape)

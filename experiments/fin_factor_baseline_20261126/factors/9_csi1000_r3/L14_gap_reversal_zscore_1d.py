"""run 9_csi1000_r3 loop 14 (accepted)
factor: gap_reversal_zscore_1d
description: [Cross-Sectionally Normalized Reversal Factor] Overnight gap reversal, cross-sectionally z-scored each day. The raw signal is the negative log open-to-previous-close ratio; cross-sectional z-scoring removes market-wide gap regimes (e.g. index-wide overnight moves) and expresses each stock's relative overnight overreaction. Oriented so high values predict negative future returns (reversal). This is the simplest, fastest version of the proven gap reversal, with no volume amplification or additional filters.
formulation: f_{i,t} = \mathrm{zscore}_{j}\left( -\ln\frac{open_{i,t}}{close_{i,t-1}} \right) = \frac{-\ln(open_{i,t}/close_{i,t-1}) - \mu_t}{\sigma_t + \epsilon}, \quad \mu_t = \mathrm{mean}_{j}\left(-\ln\frac{open_{j,t}}{close_{j,t-1}}\right), \quad \sigma_t = \mathrm{std}_{j}\left(-\ln\frac{open_{j,t}}{close_{j,t-1}}\right)
"""
import pandas as pd
import numpy as np

def calculate_gap_reversal_zscore_1d(daily_pv_path='daily_pv.h5', output_path='result.h5'):
    df = pd.read_hdf(daily_pv_path, key='data')

    df = df[['$open', '$close']].copy()
    df = df.sort_index()

    close_t = df['$close']
    open_t = df['$open']
    close_prev = close_t.groupby(level='instrument').shift(1)

    gap = np.log(open_t / close_prev)
    gap = gap.replace([np.inf, -np.inf], np.nan)

    raw = -gap

    grouped = raw.groupby(level='datetime')
    mu = grouped.transform('mean')
    sigma = grouped.transform('std')

    eps = 1e-8
    factor = (raw - mu) / (sigma + eps)
    factor = factor.replace([np.inf, -np.inf], np.nan)

    result = pd.DataFrame({'gap_reversal_zscore_1d': factor})
    result = result.dropna(subset=['gap_reversal_zscore_1d'])
    result = result.astype({'gap_reversal_zscore_1d': 'float64'})

    result.to_hdf(output_path, key='data', mode='w')
    return result

if __name__ == '__main__':
    result = calculate_gap_reversal_zscore_1d()
    print(result)

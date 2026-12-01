"""run 9_csi1000_r3 loop 14 (accepted)
factor: multi_day_momentum_reversal_zscore_5d
description: [Cross-Sectionally Normalized Momentum Reversal Factor] Five-day momentum reversal, cross-sectionally z-scored each day. The raw signal is the negative five-day log return; cross-sectional z-scoring removes market-wide trends (e.g. broad 5-day rallies) and expresses each stock's relative multi-day overreaction. Oriented so high values predict negative future returns (reversal of multi-day momentum). A 5-day lookback keeps the signal short and fast, avoiding the noise of longer windows.
formulation: f_{i,t} = \mathrm{zscore}_{j}\left( -\ln\frac{close_{i,t}}{close_{i,t-5}} \right) = \frac{-\ln(close_{i,t}/close_{i,t-5}) - \mu_t}{\sigma_t + \epsilon}, \quad \mu_t = \mathrm{mean}_{j}\left(-\ln\frac{close_{j,t}}{close_{j,t-5}}\right), \quad \sigma_t = \mathrm{std}_{j}\left(-\ln\frac{close_{j,t}}{close_{j,t-5}}\right)
"""
import pandas as pd
import numpy as np

def calculate_multi_day_momentum_reversal_zscore_5d(df):
    """
    Calculate cross-sectionally normalized 5-day momentum reversal factor:
    f_{i,t} = zscore_j( -ln(close_{i,t}/close_{i,t-5}) )
    where zscore is cross-sectional z-score across instruments on day t.
    """
    df = df.sort_index()

    close_prices = df['$close']

    # 5-day log return: ln(close_t / close_{t-5})
    close_lag5 = close_prices.groupby(level='instrument').shift(5)
    ratio = close_prices / close_lag5
    ratio = ratio.replace([np.inf, -np.inf], np.nan)
    ratio = ratio.where((close_prices > 0) & (close_lag5 > 0), np.nan)
    log_ret_5d = np.log(ratio)

    # Negative signal for reversal
    raw_signal = -log_ret_5d

    # Cross-sectional z-score per day
    eps = 1e-8
    grouped = raw_signal.groupby(level='datetime')
    mu = grouped.transform('mean')
    sigma = grouped.transform('std')
    factor_values = (raw_signal - mu) / (sigma + eps)

    factor_values.name = 'multi_day_momentum_reversal_zscore_5d'
    return factor_values

if __name__ == '__main__':
    df = pd.read_hdf('daily_pv.h5', key='data')
    result = calculate_multi_day_momentum_reversal_zscore_5d(df)
    result_df = result.to_frame()
    result_df.to_hdf('result.h5', key='data', mode='w')
    print(result_df)

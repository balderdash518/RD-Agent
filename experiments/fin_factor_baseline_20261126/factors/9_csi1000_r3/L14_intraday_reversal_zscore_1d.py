"""run 9_csi1000_r3 loop 14 (accepted)
factor: intraday_reversal_zscore_1d
description: [Cross-Sectionally Normalized Reversal Factor] Intraday reversal, cross-sectionally z-scored each day. The raw signal is the negative log close-to-open ratio; cross-sectional z-scoring strips out market-wide intraday direction (e.g. broad rallies or selloffs) and isolates each stock's relative intraday overreaction. Oriented so high values predict negative future returns (reversal). This is the simplest, fastest version of the proven intraday reversal, without volume amplification.
formulation: f_{i,t} = \mathrm{zscore}_{j}\left( -\ln\frac{close_{i,t}}{open_{i,t}} \right) = \frac{-\ln(close_{i,t}/open_{i,t}) - \mu_t}{\sigma_t + \epsilon}, \quad \mu_t = \mathrm{mean}_{j}\left(-\ln\frac{close_{j,t}}{open_{j,t}}\right), \quad \sigma_t = \mathrm{std}_{j}\left(-\ln\frac{close_{j,t}}{open_{j,t}}\right)
"""
import pandas as pd
import numpy as np

def calculate_intraday_reversal_zscore_1d(df):
    """
    Calculate intraday reversal z-score factor:
    f = zscore(-ln(close/open)) across instruments each day
    """
    open_prices = df['$open']
    close_prices = df['$close']
    ratio = close_prices / open_prices
    ratio = ratio.replace([np.inf, -np.inf], np.nan)
    ratio = ratio.where((open_prices > 0) & (close_prices > 0), np.nan)
    raw = -np.log(ratio)

    raw_df = raw.to_frame(name='raw')
    # Group by datetime (level 0) for cross-sectional stats
    grouped = raw_df.groupby(level=0)['raw']
    mean_t = grouped.transform('mean')
    std_t = grouped.transform('std')
    eps = 1e-8
    factor_values = (raw_df['raw'] - mean_t) / (std_t + eps)
    factor_values.name = 'intraday_reversal_zscore_1d'
    return factor_values

if __name__ == '__main__':
    df = pd.read_hdf('daily_pv.h5', key='data')
    result = calculate_intraday_reversal_zscore_1d(df)
    result_df = result.to_frame()
    result_df.to_hdf('result.h5', key='data', mode='w')
    print(result_df)

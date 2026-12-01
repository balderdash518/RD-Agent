"""run 9_csi1000_r3 loop 14 (accepted)
factor: dividend_price_anchor_20d
description: [Value Anchor Factor] Slow dividend-price anchor using the provided $factor field, which encodes dividend/valuation adjustment information. The factor is the trailing 20-day average of the reciprocal of $factor, cross-sectionally z-scored each day. A higher value (lower $factor, i.e. cheaper on a dividend/valuation basis) is expected to predict positive future returns. The long 20-day smoothing produces a low-turnover, value-tilted signal that is economically distinct from short-horizon reversal and volume-based factors.
formulation: f_{i,t} = \mathrm{zscore}_{j}\left( \frac{1}{20}\sum_{k=0}^{19} \frac{1}{\$factor_{i,t-k}} \right) = \frac{\frac{1}{20}\sum_{k=0}^{19} \frac{1}{\$factor_{i,t-k}} - \mu_t}{\sigma_t + \epsilon}, \quad \mu_t = \mathrm{mean}_{j}\left(\frac{1}{20}\sum_{k=0}^{19} \frac{1}{\$factor_{j,t-k}}\right), \quad \sigma_t = \mathrm{std}_{j}\left(\frac{1}{20}\sum_{k=0}^{19} \frac{1}{\$factor_{j,t-k}}\right)
"""
import pandas as pd
import numpy as np

def calculate_dividend_price_anchor_20d(df):
    """
    Calculate 20-day dividend-price anchor factor.

    Step 1: Compute daily inverse factor = 1 / $factor.
    Step 2: Trailing 20-day average of inverse factor (min_periods=20).
    Step 3: Cross-sectional z-score each day: (x - mean) / (std + 1e-8).
    """
    df = df.sort_index()

    factor_vals = df['$factor'].astype(float)
    # Avoid division by zero: replace 0 with NaN
    inv_factor = 1.0 / factor_vals.replace(0.0, np.nan)
    inv_factor = inv_factor.replace([np.inf, -np.inf], np.nan)
    inv_factor.name = 'inv_factor'

    # Trailing 20-day average including day t, grouped by instrument
    avg_inv = inv_factor.groupby(level='instrument').transform(
        lambda s: s.rolling(window=20, min_periods=20).mean()
    )

    # Cross-sectional z-score per day
    def cs_zscore(x):
        mu = x.mean()
        sd = x.std(ddof=0)
        return (x - mu) / (sd + 1e-8)

    factor_values = avg_inv.groupby(level='datetime').transform(cs_zscore)
    factor_values = factor_values.replace([np.inf, -np.inf], np.nan)
    factor_values.name = 'dividend_price_anchor_20d'

    factor_values = factor_values.reindex(df.index)
    factor_values.name = 'dividend_price_anchor_20d'

    return factor_values


if __name__ == '__main__':
    df = pd.read_hdf('daily_pv.h5', key='data')
    result = calculate_dividend_price_anchor_20d(df)
    result_df = result.to_frame()
    result_df.to_hdf('result.h5', key='data', mode='w')
    print(result_df)

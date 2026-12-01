"""run 6_csi1000_r2 loop 8 (accepted)
factor: dollar_volume_adjusted_reversal_5d_20d
description: [Reversal Factor / Turnover-Conditioned Nonlinear Interaction] A 5-day close-to-close return divided by the 20-day average dollar volume. This ratio captures reversal signals conditioned on trading turnover: low-turnover stocks with recent price moves exhibit stronger reversal, while high-turnover stocks' moves are more likely to be information-driven and persistent. Dividing by dollar volume implements the nonlinear interaction suggested by the feedback, distinct from additive volume factors (Trial 4) and from the illiquidity-adjusted variant.
formulation: r^{5d}_t = \frac{\$close_t}{\$close_{t-5}} - 1, \quad ADV_{20,t} = \frac{1}{20} \sum_{i=0}^{19} \$close_{t-i} \cdot \$volume_{t-i}, \quad DVAR_t = \frac{r^{5d}_t}{ADV_{20,t} + \epsilon}
"""
import pandas as pd
import numpy as np

def calculate_dollar_volume_adjusted_reversal_5d_20d(daily_pv_path='daily_pv.h5', output_path='result.h5'):
    df = pd.read_hdf(daily_pv_path, key='data')
    close = df['$close']
    volume = df['$volume']
    # 5-day close-to-close return: close_t / close_{t-5} - 1
    ret_5d = close.groupby(level='instrument').pct_change(5)
    # 20-day average dollar volume: mean of close*volume over past 20 days
    dollar_volume = close * volume
    adv_20 = dollar_volume.groupby(level='instrument').rolling(window=20, min_periods=20).mean().reset_index(level=0, drop=True)
    # Align indices
    adv_20 = adv_20.reindex(ret_5d.index)
    # Dollar-volume-adjusted reversal factor
    epsilon = 1e-8
    factor = ret_5d / (adv_20 + epsilon)
    factor = factor.replace([np.inf, -np.inf], np.nan)
    factor.name = 'dollar_volume_adjusted_reversal_5d_20d'
    result = factor.to_frame()
    result = result.dropna()
    result.to_hdf(output_path, key='data', mode='w')
    return result

if __name__ == '__main__':
    result = calculate_dollar_volume_adjusted_reversal_5d_20d()
    print(result)
    print(result.info())

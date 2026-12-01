"""run 6_csi1000_r2 loop 8 (accepted)
factor: illiquidity_adjusted_reversal_5d_10d
description: [Reversal Factor / Liquidity-Conditioned Nonlinear Interaction] A 5-day close-to-close return divided by the 10-day Amihud illiquidity. This ratio isolates short-term reversal signals that are strongest in illiquid stocks: illiquid names with poor recent performance tend to revert more strongly, and dividing by illiquidity amplifies this effect. The nonlinear conditioning avoids the noise introduced by additive liquidity terms (Trial 8) and is orthogonal to the accepted gap/intraday/volume-gap family.
formulation: r^{5d}_t = \frac{\$close_t}{\$close_{t-5}} - 1, \quad ILLIQ_{10,t} = \frac{1}{10} \sum_{i=0}^{9} \frac{|r_{t-i}|}{\$close_{t-i} \cdot \$volume_{t-i}}, \quad IAR_{t} = \frac{r^{5d}_t}{ILLIQ_{10,t} + \epsilon}
"""
import pandas as pd
import numpy as np

def calculate_illiquidity_adjusted_reversal_5d_10d(daily_pv_path='daily_pv.h5', output_path='result.h5'):
    df = pd.read_hdf(daily_pv_path, key='data')
    close = df['$close']
    volume = df['$volume']
    # Group by instrument to perform time-series operations
    g = close.groupby(level='instrument')
    # 5-day close-to-close return: r5d_t = close_t / close_{t-5} - 1
    r5d = g.shift(0) / g.shift(5) - 1.0
    # Daily close-to-close return: r_t = close_t / close_{t-1} - 1
    r1 = g.shift(0) / g.shift(1) - 1.0
    # Amihud illiquidity term: |r_t| / (close_t * volume_t)
    amihud = r1.abs() / (close * volume)
    # 10-day rolling average of amihud illiquidity ending on day t
    amihud_10 = amihud.groupby(level='instrument').rolling(10, min_periods=10).mean().reset_index(level=0, drop=True)
    # Align indices back (rolling may reorder? we reset_index drop level 0 which is instrument)
    # Actually amihud_10 after rolling has same multiindex as amihud if we don't reset; better use groupby transform
    # Let's redo using transform to be safe
    amihud_10 = amihud.groupby(level='instrument').transform(lambda x: x.rolling(10, min_periods=10).mean())
    # Illiquidity-adjusted reversal factor
    eps = 1e-8
    factor = r5d / (amihud_10 + eps)
    factor = factor.replace([np.inf, -np.inf], np.nan)
    factor.name = 'illiquidity_adjusted_reversal_5d_10d'
    result = factor.to_frame()
    result = result.dropna()
    result.to_hdf(output_path, key='data', mode='w')
    return result

if __name__ == '__main__':
    result = calculate_illiquidity_adjusted_reversal_5d_10d()
    print(result)
    print(result.info())

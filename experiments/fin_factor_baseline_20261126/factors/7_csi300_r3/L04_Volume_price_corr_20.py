"""run 7_csi300_r3 loop 4 (accepted)
factor: Volume_price_corr_20
description: [Volume-Price Correlation Factor] Rolling 20-day Pearson correlation between daily simple returns and log volume changes. Captures whether price moves over the past month are accompanied by volume expansion (volume-confirmed trend) or contraction, a signed orthogonal volume signal with substantially less noise than the 5-day and 10-day variants.
formulation: \text{VolumePriceCorr20}_t = \text{Corr}\left(\{r_{t-19},\ldots,r_t\},\ \{\Delta v_{t-19},\ldots,\Delta v_t\}\right) \quad \text{where} \quad r_s = \frac{\$close_s}{\$close_{s-1}} - 1,\quad \Delta v_s = \ln(\$volume_s + 1) - \ln(\$volume_{s-1} + 1)
"""
import pandas as pd
import numpy as np

def calculate_Volume_price_corr_20(daily_pv_path='daily_pv.h5', output_path='result.h5'):
    """
    Calculate Volume_price_corr_20 factor:
    Rolling 20-day Pearson correlation between daily simple returns and log volume changes.
    """
    df = pd.read_hdf(daily_pv_path, key='data')
    close = df['$close']
    volume = df['$volume']

    # Compute simple daily returns: r_s = close_s / close_{s-1} - 1
    returns = close.groupby(level='instrument').pct_change()

    # Compute log volume change: Δv_s = ln(volume_s + 1) - ln(volume_{s-1} + 1)
    log_volume = np.log(volume + 1.0)
    log_volume_change = log_volume.groupby(level='instrument').diff()

    # Combine into a temporary DataFrame for rolling correlation
    temp = pd.DataFrame({
        'returns': returns,
        'log_volume_change': log_volume_change
    }, index=df.index)

    def rolling_corr(group):
        return group['returns'].rolling(window=20, min_periods=20).corr(group['log_volume_change'])

    factor = temp.groupby(level='instrument').apply(rolling_corr).droplevel(0)
    factor.name = 'Volume_price_corr_20'
    result = factor.to_frame()
    result.index.names = ['datetime', 'instrument']
    result.to_hdf(output_path, key='data', mode='w')
    return result

if __name__ == '__main__':
    calculate_Volume_price_corr_20()
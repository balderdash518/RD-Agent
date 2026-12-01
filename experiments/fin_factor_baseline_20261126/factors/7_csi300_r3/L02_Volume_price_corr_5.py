"""run 7_csi300_r3 loop 2 (accepted)
factor: Volume_price_corr_5
description: [Volume-Price Correlation Factor] Rolling 5-day Pearson correlation between daily simple returns and log volume changes. Captures whether recent price moves are accompanied by volume expansion (informed trading / volume-confirmed trend) or volume contraction, a signed orthogonal volume signal.
formulation: \text{VolumePriceCorr5}_t = \text{Corr}\left(\{r_{t-4},\ldots,r_t\},\ \{\Delta v_{t-4},\ldots,\Delta v_t\}\right) \quad \text{where} \quad r_s = \frac{\$close_s}{\$close_{s-1}} - 1,\quad \Delta v_s = \ln(\$volume_s + 1) - \ln(\$volume_{s-1} + 1)
"""
import pandas as pd
import numpy as np

def calculate_Volume_price_corr_5(daily_pv_path='daily_pv.h5', output_path='result.h5'):
    """
    Calculate Volume_price_corr_5 factor:
    Rolling 5-day Pearson correlation between daily simple returns and log volume changes.
    """
    df = pd.read_hdf(daily_pv_path, key='data')
    close = df['$close']
    volume = df['$volume']

    ret = close / close.groupby(level='instrument').shift(1) - 1
    log_vol = np.log(volume + 1)
    dlogv = log_vol - log_vol.groupby(level='instrument').shift(1)

    def _corr(g):
        return g['ret'].rolling(window=5, min_periods=5).corr(g['dlogv'])

    tmp = pd.DataFrame({'ret': ret, 'dlogv': dlogv})
    factor = tmp.groupby(level='instrument', group_keys=False).apply(_corr)
    factor.name = 'Volume_price_corr_5'

    result = factor.to_frame()
    result.index.names = ['datetime', 'instrument']
    result = result.dropna()
    result.to_hdf(output_path, key='data', mode='w')
    return result

if __name__ == '__main__':
    calculate_Volume_price_corr_5()

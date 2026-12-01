"""run 6_csi1000_r2 loop 5 (accepted)
factor: intraday_ret_autocorr_5d
description: [Autocorrelation Factor / Intraday Persistence] Static 5-day autocorrelation (lag-1) of daily intraday returns, measuring whether intraday moves tend to persist (positive autocorrelation) or reverse (negative autocorrelation) over the recent 5-day window. This is economically distinct from level and volatility factors and captures the persistence vs. reversal of intraday price behavior that the 1-day intraday return cannot.
formulation: r^{intra}_t = \frac{\$close_t}{\$open_t} - 1, \quad \rho_t = \frac{\sum_{i=0}^{3} (r^{intra}_{t-i} - \bar{r}) (r^{intra}_{t-i-1} - \bar{r})}{\sum_{i=0}^{4} (r^{intra}_{t-i} - \bar{r})^2}, \quad \bar{r} = \frac{1}{5}\sum_{i=0}^{4} r^{intra}_{t-i}
"""
import pandas as pd
import numpy as np

def calculate_intraday_ret_autocorr_5d(daily_pv_path='daily_pv.h5', output_path='result.h5'):
    df = pd.read_hdf(daily_pv_path, key='data')
    close = df['$close']
    open_ = df['$open']
    intraday_ret = close / open_ - 1.0
    intraday_ret = intraday_ret.replace([np.inf, -np.inf], np.nan)

    def autocorr_lag1(x):
        if np.isnan(x).any():
            return np.nan
        mean = np.mean(x)
        numerator = np.sum((x[:-1] - mean) * (x[1:] - mean))
        denominator = np.sum((x - mean) ** 2)
        if denominator == 0:
            return np.nan
        return numerator / denominator

    factor = intraday_ret.groupby(level='instrument').transform(
        lambda x: x.rolling(window=5, min_periods=5).apply(autocorr_lag1, raw=True)
    )
    factor = factor.replace([np.inf, -np.inf], np.nan)
    factor.name = 'intraday_ret_autocorr_5d'
    result = factor.to_frame()
    result.to_hdf(output_path, key='data', mode='w')
    return result

if __name__ == '__main__':
    result = calculate_intraday_ret_autocorr_5d()
    print(result)
    print(result.info())

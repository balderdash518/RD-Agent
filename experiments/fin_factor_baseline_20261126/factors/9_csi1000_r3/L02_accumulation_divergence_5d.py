"""run 9_csi1000_r3 loop 2 (accepted)
factor: accumulation_divergence_5d
description: [Signed Volume-Price Divergence Factor] Accumulation component: captures days when price rises but volume falls (price up & volume down), interpreted as accumulation by informed traders. The factor is positive when price rises while volume falls, and is oriented so that high values predict negative future returns. Sum over the 5-day window of the signed log price change times the signed log volume change, restricted to the price-up & volume-down quadrant.
formulation: acc_t = \sum_{i=0}^{4} \ln\left(\frac{close_{t-i}}{close_{t-i-1}}\right) \cdot \left(-\ln\left(\frac{V_{t-i}}{\bar{V}_{t-i-6:t-i-1}}\right)\right) \cdot \mathbb{1}\left\{\ln\frac{close_{t-i}}{close_{t-i-1}} > 0, \ln\frac{V_{t-i}}{\bar{V}_{t-i-6:t-i-1}} < 0\right\}
"""
import pandas as pd
import numpy as np

def calculate_accumulation_divergence_5d(daily_pv_path='daily_pv.h5', output_path='result.h5'):
    df = pd.read_hdf(daily_pv_path, key='data')

    df = df[['$close', '$volume']].copy()
    df = df.sort_index()

    grouped_close = df['$close'].groupby(level='instrument')
    grouped_volume = df['$volume'].groupby(level='instrument')

    # Log price change: ln(close_t / close_{t-1})
    log_ret = np.log(df['$close'] / grouped_close.shift(1))

    # Mean volume over the 6 days before day t: t-6 to t-1
    mean_vol_prev6 = grouped_volume.transform(lambda x: x.rolling(window=6, min_periods=6).mean().shift(1))

    # Log volume ratio: ln(V_t / mean_vol_prev6)
    log_vol_ratio = np.log(df['$volume'] / mean_vol_prev6)

    # Indicator for price-up & volume-down quadrant
    indicator = ((log_ret > 0) & (log_vol_ratio < 0)).astype(float)

    # Term: log_ret * (-log_vol_ratio) in the quadrant, else 0
    term = log_ret * (-log_vol_ratio) * indicator
    term = term.replace([np.inf, -np.inf], np.nan)

    # Sum over 5-day window (t-4 to t)
    factor = term.groupby(level='instrument').transform(
        lambda x: x.rolling(window=5, min_periods=5).sum()
    )

    result = pd.DataFrame({'accumulation_divergence_5d': factor})
    result = result.dropna(subset=['accumulation_divergence_5d'])
    result = result.astype({'accumulation_divergence_5d': 'float64'})
    result = result.reorder_levels(['datetime', 'instrument']).sort_index()

    result.to_hdf(output_path, key='data', mode='w')
    return result

if __name__ == '__main__':
    result = calculate_accumulation_divergence_5d()
    print(result.info())
    print(result.head())

"""run 9_csi1000_r3 loop 2 (accepted)
factor: distribution_divergence_5d
description: [Signed Volume-Price Divergence Factor] Distribution component: captures days when price falls but volume rises (price down & volume up), interpreted as distribution by informed traders. The factor is positive when price falls while volume rises, and is oriented so that high values predict negative future returns. Sum over the 5-day window of the signed log price change times the signed log volume change, restricted to the price-down & volume-up quadrant.
formulation: dist_t = \sum_{i=0}^{4} \left(-\ln\left(\frac{close_{t-i}}{close_{t-i-1}}\right)\right) \cdot \ln\left(\frac{V_{t-i}}{\bar{V}_{t-i-6:t-i-1}}\right) \cdot \mathbb{1}\left\{\ln\frac{close_{t-i}}{close_{t-i-1}} < 0, \ln\frac{V_{t-i}}{\bar{V}_{t-i-6:t-i-1}} > 0\right\}
"""
import pandas as pd
import numpy as np

def calculate_distribution_divergence_5d(daily_pv_path='daily_pv.h5', output_path='result.h5'):
    df = pd.read_hdf(daily_pv_path, key='data')

    df = df[['$close', '$volume']].copy()
    df = df.sort_index()

    grouped_close = df['$close'].groupby(level='instrument')
    grouped_volume = df['$volume'].groupby(level='instrument')

    # Daily log price change: ln(close_{t-i} / close_{t-i-1})
    log_close = np.log(df['$close'])
    log_ret = log_close - log_close.groupby(level='instrument').shift(1)

    # Volume mean over prior 6 days (t-i-6 to t-i-1) - rolling 6, shifted by 1
    mean_vol_prior6 = grouped_volume.transform(
        lambda x: x.rolling(window=6, min_periods=6).mean().shift(1)
    )
    # Volume ratio log: ln(V_{t-i} / mean(V_{t-i-6:t-i-1}))
    log_vol_ratio = np.log(df['$volume'] / mean_vol_prior6)

    # Indicator: price down AND volume up
    indicator = ((log_ret < 0) & (log_vol_ratio > 0)).astype(float)

    # Signed component per day: (-log_ret) * log_vol_ratio * indicator
    # For price-down: -log_ret > 0, for volume-up: log_vol_ratio > 0
    daily_component = (-log_ret) * log_vol_ratio * indicator

    # Sum over 5-day window (i=0..4 -> current day plus 4 previous days)
    factor = daily_component.groupby(level='instrument').transform(
        lambda x: x.rolling(window=5, min_periods=5).sum()
    )

    factor = factor.replace([np.inf, -np.inf], np.nan)

    result = pd.DataFrame({'distribution_divergence_5d': factor})
    result = result.dropna(subset=['distribution_divergence_5d'])
    result = result.astype({'distribution_divergence_5d': 'float64'})
    result = result.reorder_levels(['datetime', 'instrument']).sort_index()

    result.to_hdf(output_path, key='data', mode='w')
    return result

if __name__ == '__main__':
    result = calculate_distribution_divergence_5d()
    print(result.info())
    print(result.head())

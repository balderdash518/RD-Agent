"""run 9_csi1000_r3 loop 1 (accepted)
factor: signed_vp_divergence_5d
description: [Signed Volume-Price Divergence Factor] Signed divergence between 5-day price change and 5-day volume change, capturing the direction of informed trading (accumulation vs. distribution). Positive when price and volume move in the same direction (confirmation), negative when they diverge (suspected manipulation/liquidity shock). The factor is oriented so that high values predict negative future returns.
formulation: f_t = -\text{sign}\left(\ln\frac{close_t}{close_{t-5}}\right) \cdot \text{sign}\left(\ln\frac{\bar{V}_{t-4:t}}{\bar{V}_{t-9:t-5}}\right) \cdot \left| \ln\frac{close_t}{close_{t-5}} - \ln\frac{\bar{V}_{t-4:t}}{\bar{V}_{t-9:t-5}} \right|
"""
import pandas as pd
import numpy as np

def calculate_signed_vp_divergence_5d(daily_pv_path='daily_pv.h5', output_path='result.h5'):
    df = pd.read_hdf(daily_pv_path, key='data')

    df = df[['$close', '$volume']].copy()
    df = df.sort_index()

    grouped_close = df['$close'].groupby(level='instrument')
    grouped_volume = df['$volume'].groupby(level='instrument')

    # 5-day price return: ln(close_t / close_{t-5})
    close_ret = np.log(df['$close'] / grouped_close.shift(5))

    # Mean volume over last 5 days (t-4 to t)
    mean_vol_last5 = grouped_volume.transform(lambda x: x.rolling(window=5, min_periods=5).mean())

    # Mean volume over prior 5 days (t-9 to t-5)
    mean_vol_prior5 = grouped_volume.transform(lambda x: x.rolling(window=5, min_periods=5).mean().shift(5))

    # Volume growth: ln(mean_vol_last5 / mean_vol_prior5)
    vol_growth = np.log(mean_vol_last5 / mean_vol_prior5)

    # Signs
    sign_close = np.sign(close_ret)
    sign_vol = np.sign(vol_growth)

    # Absolute divergence
    abs_div = np.abs(close_ret - vol_growth)

    # Factor: negative of product of signs and abs divergence
    factor = -sign_close * sign_vol * abs_div
    factor = factor.replace([np.inf, -np.inf], np.nan)

    result = pd.DataFrame({'signed_vp_divergence_5d': factor})
    result = result.dropna(subset=['signed_vp_divergence_5d'])
    result = result.astype({'signed_vp_divergence_5d': 'float64'})
    result = result.reorder_levels(['datetime', 'instrument']).sort_index()

    result.to_hdf(output_path, key='data', mode='w')
    return result

if __name__ == '__main__':
    result = calculate_signed_vp_divergence_5d()
    print(result.info())
    print(result.head())

"""run 7_csi300_r3 loop 3 (accepted)
factor: OBV_slope_10
description: [On-Balance Volume Trend Factor] 10-day slope (OLS time-trend coefficient) of the On-Balance Volume series normalized by the 10-day average volume. Captures the direction and strength of persistent volume-supported accumulation/distribution over a two-week horizon.
formulation: \text{OBVSlope10}_t = \frac{\beta_t}{\frac{1}{10}\sum_{i=0}^{9} \$volume_{t-i} + 10^{-6}} \quad \text{where} \quad \text{OBV}_s = \text{OBV}_{s-1} + \$volume_s \cdot \mathbb{1}\left[\$close_s > \$close_{s-1}\right] - \$volume_s \cdot \mathbb{1}\left[\$close_s < \$close_{s-1}\right],\quad \beta_t = \frac{\sum_{i=0}^{9}(k_i - \bar{k})(\text{OBV}_{t-i} - \overline{\text{OBV}}_{t,10})}{\sum_{i=0}^{9}(k_i - \bar{k})^2},\ k_i = i
"""
import pandas as pd
import numpy as np

def calculate_OBV_slope_10(df):
    """
    Calculate OBV_slope_10 factor: 10-day OLS slope of On-Balance Volume
    normalized by the 10-day average volume.
    """
    df = df.sort_index()

    close = df['$close']
    volume = df['$volume']

    # Per-instrument close diff sign for OBV increment
    # sign: +1 if close > prev close, -1 if close < prev close, 0 otherwise (including first)
    prev_close = close.groupby(level='instrument').shift(1)
    sign = np.sign(close - prev_close)
    sign = sign.fillna(0.0)

    obv_inc = volume * sign
    # Cumulative OBV per instrument (recursively accumulated over instrument history)
    obv = obv_inc.groupby(level='instrument').cumsum()

    # Build dataframe for grouped rolling
    tmp = pd.DataFrame({
        'obv': obv,
        'volume': volume
    }, index=df.index)

    window = 10
    # OLS slope against k = 0..9, with k_i aligned so that i=0 is the oldest in window
    # Rolling window: last 10 values ending at t. We'll compute using numpy within rolling.
    k = np.arange(window, dtype=float)
    k_mean = k.mean()
    k_dev = k - k_mean
    denom = np.sum(k_dev ** 2)

    def ols_slope(arr):
        # arr has length window, ordered oldest -> newest corresponding to k=0..9
        y_mean = arr.mean()
        return np.sum(k_dev * (arr - y_mean)) / denom

    slope = tmp.groupby(level='instrument')['obv'].transform(
        lambda s: s.rolling(window, min_periods=window).apply(ols_slope, raw=True)
    )

    avg_vol = tmp.groupby(level='instrument')['volume'].transform(
        lambda s: s.rolling(window, min_periods=window).mean()
    )

    factor = slope / (avg_vol + 1e-6)

    result = factor.to_frame(name='OBV_slope_10')
    result = result.replace([np.inf, -np.inf], np.nan)
    return result

if __name__ == '__main__':
    df = pd.read_hdf('daily_pv.h5', key='data')
    result = calculate_OBV_slope_10(df)
    result.to_hdf('result.h5', key='data', mode='w')
    print(result)

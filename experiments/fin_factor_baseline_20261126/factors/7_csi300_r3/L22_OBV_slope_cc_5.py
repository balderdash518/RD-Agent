"""run 7_csi300_r3 loop 22 (accepted)
factor: OBV_slope_cc_5
description: [On-Balance Volume Trend Factor] 5-day OLS slope of a close-to-close On-Balance Volume series (incremented by +volume when the close-to-close return is positive, -volume when negative) normalized by the 5-day average volume. Captures short-term persistent volume-supported accumulation/distribution using close-to-close returns.
formulation: \text{OBVSlopeCC5}_t = \frac{\beta_t}{\frac{1}{5}\sum_{i=0}^{4} \$volume_{t-i} + 10^{-6}} \quad \text{where} \quad \text{OBV}_s = \text{OBV}_{s-1} + \$volume_s \cdot \mathbb{1}\left[\$close_s > \$close_{s-1}\right] - \$volume_s \cdot \mathbb{1}\left[\$close_s < \$close_{s-1}\right],\quad \beta_t = \frac{\sum_{i=0}^{4}(k_i - \bar{k})(\text{OBV}_{t-i} - \overline{\text{OBV}}_{t,5})}{\sum_{i=0}^{4}(k_i - \bar{k})^2},\ k_i = i
"""
import pandas as pd
import numpy as np

def calculate_OBV_slope_cc_5(df):
    """
    Calculate OBV_slope_cc_5 factor: 5-day OLS slope of close-to-close On-Balance Volume
    normalized by the 5-day average volume.
    """
    df = df.sort_index()

    close = df['$close']
    volume = df['$volume']

    # Close-to-close sign for OBV increment
    prev_close = close.groupby(level='instrument').shift(1)
    sign = np.sign(close - prev_close)
    sign = sign.fillna(0.0)

    obv_inc = volume * sign
    # Cumulative OBV per instrument
    obv = obv_inc.groupby(level='instrument').cumsum()

    tmp = pd.DataFrame({
        'obv': obv,
        'volume': volume
    }, index=df.index)

    window = 5
    k = np.arange(window, dtype=float)
    k_mean = k.mean()
    k_dev = k - k_mean
    denom = np.sum(k_dev ** 2)

    def ols_slope(arr):
        y_mean = arr.mean()
        return np.sum(k_dev * (arr - y_mean)) / denom

    slope = tmp.groupby(level='instrument')['obv'].transform(
        lambda s: s.rolling(window, min_periods=window).apply(ols_slope, raw=True)
    )

    avg_vol = tmp.groupby(level='instrument')['volume'].transform(
        lambda s: s.rolling(window, min_periods=window).mean()
    )

    factor = slope / (avg_vol + 1e-6)

    result = factor.to_frame(name='OBV_slope_cc_5')
    result = result.replace([np.inf, -np.inf], np.nan)
    return result

if __name__ == '__main__':
    df = pd.read_hdf('daily_pv.h5', key='data')
    result = calculate_OBV_slope_cc_5(df)
    result.to_hdf('result.h5', key='data', mode='w')
    print(result)
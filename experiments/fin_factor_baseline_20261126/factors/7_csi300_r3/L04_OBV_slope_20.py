"""run 7_csi300_r3 loop 4 (accepted)
factor: OBV_slope_20
description: [On-Balance Volume Trend Factor] 20-day slope (OLS time-trend coefficient) of the On-Balance Volume series normalized by the 20-day average volume. Captures the direction and strength of persistent institutional-level volume-supported accumulation/distribution over a one-month horizon.
formulation: \text{OBVSlope20}_t = \frac{\beta_t}{\frac{1}{20}\sum_{i=0}^{19} \$volume_{t-i} + 10^{-6}} \quad \text{where} \quad \text{OBV}_s = \text{OBV}_{s-1} + \$volume_s \cdot \mathbb{1}\left[\$close_s > \$close_{s-1}\right] - \$volume_s \cdot \mathbb{1}\left[\$close_s < \$close_{s-1}\right],\quad \beta_t = \frac{\sum_{i=0}^{19}(k_i - \bar{k})(\text{OBV}_{t-i} - \overline{\text{OBV}}_{t,20})}{\sum_{i=0}^{19}(k_i - \bar{k})^2},\ k_i = i
"""
import pandas as pd
import numpy as np

def calculate_OBV_slope_20(df):
    """
    Calculate OBV_slope_20 factor: 20-day OLS slope of On-Balance Volume
    normalized by the 20-day average volume.
    """
    df = df.sort_index()

    close = df['$close']
    volume = df['$volume']

    prev_close = close.groupby(level='instrument').shift(1)
    sign = np.sign(close - prev_close)
    sign = sign.fillna(0.0)

    obv_inc = volume * sign
    obv = obv_inc.groupby(level='instrument').cumsum()

    tmp = pd.DataFrame({
        'obv': obv,
        'volume': volume
    }, index=df.index)

    window = 20
    # Formulation: k_i = i pairs with OBV_{t-i}, so k=0 is most recent, k=19 is oldest.
    # Rolling window with raw=True passes arr oldest->newest. To match formulation,
    # reverse k so that arr[0] (oldest) gets k=19 and arr[-1] (newest) gets k=0.
    k = np.arange(window - 1, -1, -1, dtype=float)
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

    result = factor.to_frame(name='OBV_slope_20')
    result = result.replace([np.inf, -np.inf], np.nan)
    return result

if __name__ == '__main__':
    df = pd.read_hdf('daily_pv.h5', key='data')
    result = calculate_OBV_slope_20(df)
    result.to_hdf('result.h5', key='data', mode='w')
    print(result)

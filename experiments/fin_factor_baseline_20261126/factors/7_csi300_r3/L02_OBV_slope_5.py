"""run 7_csi300_r3 loop 2 (accepted)
factor: OBV_slope_5
description: [On-Balance Volume Trend Factor] 5-day slope (OLS time-trend coefficient) of the On-Balance Volume series normalized by the 5-day average volume. Captures the direction and strength of persistent volume-supported accumulation/distribution.
formulation: \text{OBVSlope5}_t = \frac{\beta_t}{\frac{1}{5}\sum_{i=0}^{4} \$volume_{t-i} + 10^{-6}} \quad \text{where} \quad \text{OBV}_s = \text{OBV}_{s-1} + \$volume_s \cdot \mathbb{1}\left[\$close_s > \$close_{s-1}\right] - \$volume_s \cdot \mathbb{1}\left[\$close_s < \$close_{s-1}\right],\quad \beta_t = \frac{\sum_{i=0}^{4}(k_i - \bar{k})(\text{OBV}_{t-i} - \overline{\text{OBV}}_{t,5})}{\sum_{i=0}^{4}(k_i - \bar{k})^2},\ k_i = i
"""
import pandas as pd
import numpy as np

def calculate_OBV_slope_5(df):
    """
    Calculate OBV slope 5 factor: 5-day OLS slope of OBV normalized by 5-day average volume.
    """
    df = df.sort_index()

    close = df['$close']
    volume = df['$volume']

    # Price change direction per instrument
    prev_close = df.groupby(level='instrument')['$close'].shift(1)
    direction = np.sign(close - prev_close)
    direction = direction.fillna(0.0)

    # OBV increment per day
    obv_inc = direction * volume

    # Cumulative OBV per instrument (skip first day's NaN prev close handled by direction=0)
    obv = obv_inc.groupby(level='instrument').cumsum()

    # 5-day OLS slope of OBV against k = 0..4 within window ending at t
    window = 5
    k = np.arange(window, dtype=float)
    k_mean = k.mean()
    denom = ((k - k_mean) ** 2).sum()  # = 10.0

    def rolling_slope(x):
        # x is array of length window ordered oldest->newest (k=0..4)
        x_mean = x.mean()
        return np.sum((k - k_mean) * (x - x_mean)) / denom

    # Use groupby+rolling to compute slope per instrument
    obv_series = obv
    # Build a DataFrame to group by instrument
    tmp = pd.DataFrame({'obv': obv_series})
    slopes = (
        tmp.groupby(level='instrument')['obv']
           .rolling(window, min_periods=window)
           .apply(rolling_slope, raw=True)
           .reset_index(level=0, drop=True)
    )

    # 5-day average volume
    avg_vol = (
        pd.DataFrame({'v': volume})
          .groupby(level='instrument')['v']
          .rolling(window, min_periods=window)
          .mean()
          .reset_index(level=0, drop=True)
    )

    factor = slopes / (avg_vol + 1e-6)

    result = factor.to_frame(name='OBV_slope_5')
    result = result.replace([np.inf, -np.inf], np.nan)
    return result

if __name__ == '__main__':
    df = pd.read_hdf('daily_pv.h5', key='data')
    result = calculate_OBV_slope_5(df)
    result.to_hdf('result.h5', key='data', mode='w')
    print(result)

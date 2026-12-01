"""run 7_csi300_r3 loop 22 (accepted)
factor: unknown
"""
import pandas as pd
import numpy as np

def calculate_OBV_slope_cc_20(df):
    """
    Calculate OBV_slope_cc_20 factor: 20-day OLS slope of a close-to-close
    On-Balance Volume series normalized by the 20-day average volume.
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

    result = factor.to_frame(name='OBV_slope_cc_20')
    result = result.replace([np.inf, -np.inf], np.nan)
    return result

if __name__ == '__main__':
    df = pd.read_hdf('daily_pv.h5', key='data')
    result = calculate_OBV_slope_cc_20(df)
    result.to_hdf('result.h5', key='data', mode='w')
    print(result)
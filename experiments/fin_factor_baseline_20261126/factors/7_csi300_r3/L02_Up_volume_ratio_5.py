"""run 7_csi300_r3 loop 2 (accepted)
factor: Up_volume_ratio_5
description: [Volume-Price Trend Factor] Up-volume ratio: the 5-day sum of volume on up-closing days divided by the 5-day sum of total volume. Measures the fraction of recent trading activity that is buying (up-volume), a proxy for persistent accumulation and volume-supported supply/demand imbalance.
formulation: \text{UpVolumeRatio5}_t = \frac{\sum_{i=0}^{4} \$volume_{t-i} \cdot \mathbb{1}\left[\$close_{t-i} > \$close_{t-i-1}\right]}{\sum_{i=0}^{4} \$volume_{t-i} + 10^{-6}}
"""
import pandas as pd
import numpy as np

def calculate_Up_volume_ratio_5(df):
    """
    Calculate Up-volume ratio 5: sum of volume on up-close days over 5 days
    divided by sum of total volume over 5 days.
    """
    # Ensure sorted by datetime and instrument
    df = df.sort_index()

    # Previous close per instrument (shift by 1 within each instrument)
    prev_close = df.groupby(level='instrument')['$close'].shift(1)

    # Indicator for up-close day: close > previous close
    up_indicator = (df['$close'] > prev_close).astype(float)
    # If prev_close is NaN, indicator is False (0)

    # Volume on up days
    up_volume = df['$volume'] * up_indicator

    # 5-day rolling sums within each instrument
    rolling_up_vol = up_volume.groupby(level='instrument').rolling(window=5, min_periods=5).sum()
    rolling_total_vol = df['$volume'].groupby(level='instrument').rolling(window=5, min_periods=5).sum()

    # Align indices: rolling results have (instrument, datetime) multiindex order
    # Reorder to match original df index (datetime, instrument)
    rolling_up_vol = rolling_up_vol.reset_index(level=0, drop=True).reorder_levels(['datetime', 'instrument']).sort_index()
    rolling_total_vol = rolling_total_vol.reset_index(level=0, drop=True).reorder_levels(['datetime', 'instrument']).sort_index()

    factor = rolling_up_vol / (rolling_total_vol + 1e-6)

    result = factor.to_frame(name='Up_volume_ratio_5')
    result = result.replace([np.inf, -np.inf], np.nan)
    return result

if __name__ == '__main__':
    df = pd.read_hdf('daily_pv.h5', key='data')
    result = calculate_Up_volume_ratio_5(df)
    result.to_hdf('result.h5', key='data', mode='w')
    print(result)

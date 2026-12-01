"""run 7_csi300_r3 loop 22 (accepted)
factor: Up_volume_ratio_cc_10
description: [Volume-Price Trend Factor] Close-to-close up-volume ratio over a 10-day window: the sum of volume on days where the close is above the previous close, divided by the total volume over the same 10 days. Extends the 5-day variant to capture slower institutional accumulation with the same close-to-close definition.
formulation: \text{UpVolumeRatioCC10}_t = \frac{\sum_{i=0}^{9} \$volume_{t-i} \cdot \mathbb{1}\left[\$close_{t-i} > \$close_{t-i-1}\right]}{\sum_{i=0}^{9} \$volume_{t-i} + 10^{-6}}
"""
import pandas as pd
import numpy as np

def calculate_Up_volume_ratio_cc_10(daily_pv_path='daily_pv.h5', output_path='result.h5'):
    """
    Calculate Up_volume_ratio_cc_10 factor:
    sum of volume on days where close > previous close over 10-day window / sum of total volume over 10-day window
    """
    df = pd.read_hdf(daily_pv_path, key='data')
    close = df['$close']
    volume = df['$volume']
    
    # Previous close per instrument
    prev_close = close.groupby(level='instrument').shift(1)
    
    # Up-close indicator with NaN propagation for missing close or prev_close
    up_condition = close > prev_close
    up_indicator = up_condition.astype(float)
    up_indicator[close.isna() | prev_close.isna()] = np.nan
    
    # Volume on up-close days
    up_volume = volume * up_indicator
    
    # Group by instrument for rolling sums
    grouped_up_volume = up_volume.groupby(level='instrument')
    grouped_volume = volume.groupby(level='instrument')
    
    # 10-day rolling sum with min_periods=10
    sum_up_volume = grouped_up_volume.rolling(window=10, min_periods=10).sum().reset_index(level=0, drop=True)
    sum_volume = grouped_volume.rolling(window=10, min_periods=10).sum().reset_index(level=0, drop=True)
    
    factor = sum_up_volume / (sum_volume + 1e-6)
    factor.name = 'Up_volume_ratio_cc_10'
    result = factor.to_frame()
    result.index.names = ['datetime', 'instrument']
    result.to_hdf(output_path, key='data', mode='w')
    return result

if __name__ == '__main__':
    calculate_Up_volume_ratio_cc_10()
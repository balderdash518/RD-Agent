"""run 7_csi300_r3 loop 3 (accepted)
factor: Up_volume_ratio_10
description: [Volume-Price Trend Factor] Up-volume ratio over a 10-day window: the 10-day sum of volume on up-closing days divided by the 10-day sum of total volume. Extends the proven 5-day construction to a longer window to capture slower institutional accumulation and persistent buying pressure.
formulation: \text{UpVolumeRatio10}_t = \frac{\sum_{i=0}^{9} \$volume_{t-i} \cdot \mathbb{1}\left[\$close_{t-i} > \$close_{t-i-1}\right]}{\sum_{i=0}^{9} \$volume_{t-i} + 10^{-6}}
"""
import pandas as pd
import numpy as np

def calculate_Up_volume_ratio_10(daily_pv_path='daily_pv.h5', output_path='result.h5'):
    """
    Calculate Up_volume_ratio_10 factor:
    sum of volume on up-close days over 10-day window / sum of total volume over 10-day window
    """
    df = pd.read_hdf(daily_pv_path, key='data')
    close = df['$close']
    volume = df['$volume']
    
    # Determine up-close days: close_t > close_{t-1}
    up_day = (close > close.groupby(level='instrument').shift(1)).astype(float)
    # Volume on up-close days
    up_volume = volume * up_day
    
    # Group by instrument for rolling sums
    grouped_up_volume = up_volume.groupby(level='instrument')
    grouped_volume = volume.groupby(level='instrument')
    
    # 10-day rolling sum (window=10)
    sum_up_volume = grouped_up_volume.rolling(window=10, min_periods=1).sum().reset_index(level=0, drop=True)
    sum_volume = grouped_volume.rolling(window=10, min_periods=1).sum().reset_index(level=0, drop=True)
    
    factor = sum_up_volume / (sum_volume + 1e-6)
    factor.name = 'Up_volume_ratio_10'
    result = factor.to_frame()
    result.index.names = ['datetime', 'instrument']
    result.to_hdf(output_path, key='data', mode='w')
    return result

if __name__ == '__main__':
    calculate_Up_volume_ratio_10()
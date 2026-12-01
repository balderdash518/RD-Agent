"""run 7_csi300_r3 loop 22 (accepted)
factor: Up_volume_ratio_cc_5
description: [Volume-Price Trend Factor] Close-to-close up-volume ratio over a 5-day window: the sum of volume on days where the close is above the previous close, divided by the total volume over the same 5 days. Aligns the volume-confirmation definition with the close-to-close return used in the SOTA base features.
formulation: \text{UpVolumeRatioCC5}_t = \frac{\sum_{i=0}^{4} \$volume_{t-i} \cdot \mathbb{1}\left[\$close_{t-i} > \$close_{t-i-1}\right]}{\sum_{i=0}^{4} \$volume_{t-i} + 10^{-6}}
"""
import pandas as pd
import numpy as np

def calculate_Up_volume_ratio_cc_5(daily_pv_path='daily_pv.h5', output_path='result.h5'):
    """
    Calculate Up_volume_ratio_cc_5 factor:
    sum of volume on up-close (close-to-close) days over 5-day window / sum of total volume over 5-day window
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
    
    # 5-day rolling sum (window=5)
    sum_up_volume = grouped_up_volume.rolling(window=5, min_periods=1).sum().reset_index(level=0, drop=True)
    sum_volume = grouped_volume.rolling(window=5, min_periods=1).sum().reset_index(level=0, drop=True)
    
    factor = sum_up_volume / (sum_volume + 1e-6)
    factor.name = 'Up_volume_ratio_cc_5'
    result = factor.to_frame()
    result.index.names = ['datetime', 'instrument']
    result.to_hdf(output_path, key='data', mode='w')
    return result

if __name__ == '__main__':
    calculate_Up_volume_ratio_cc_5()
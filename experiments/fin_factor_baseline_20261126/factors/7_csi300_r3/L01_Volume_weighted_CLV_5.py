"""run 7_csi300_r3 loop 1 (accepted)
factor: Volume_weighted_CLV_5
description: [Volume-Weighted Price Structure Factor] 5-day rolling sum of volume-weighted close location value divided by the 5-day rolling sum of volume, capturing persistent volume-supported buying pressure.
formulation: \text{VolumeWeightedCLV5}_t = \frac{\sum_{i=0}^{4} \$volume_{t-i} \cdot \text{CLV}_{t-i}}{\sum_{i=0}^{4} \$volume_{t-i} + 10^{-6}} \quad \text{where} \quad \text{CLV}_{t} = \frac{\$close_t - \$low_t}{\$high_t - \$low_t + 10^{-12}}
"""
import pandas as pd
import numpy as np

def calculate_Volume_weighted_CLV_5(daily_pv_path='daily_pv.h5', output_path='result.h5'):
    """
    Calculate Volume_weighted_CLV_5 factor:
    5-day rolling sum of volume * CLV divided by 5-day rolling sum of volume.
    CLV = (close - low) / (high - low + 1e-12)
    """
    df = pd.read_hdf(daily_pv_path, key='data')
    close = df['$close']
    low = df['$low']
    high = df['$high']
    volume = df['$volume']
    clv = (close - low) / (high - low + 1e-12)
    numerator = (volume * clv).rolling(window=5).sum()
    denominator = volume.rolling(window=5).sum() + 1e-6
    factor = numerator / denominator
    factor.name = 'Volume_weighted_CLV_5'
    result = factor.to_frame()
    result.index.names = ['datetime', 'instrument']
    result.to_hdf(output_path, key='data', mode='w')
    return result

if __name__ == '__main__':
    calculate_Volume_weighted_CLV_5()
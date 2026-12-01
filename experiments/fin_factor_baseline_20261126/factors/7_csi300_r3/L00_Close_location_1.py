"""run 7_csi300_r3 loop 0 (accepted)
factor: Close_location_1
description: [Price Structure Factor] Close location value measuring where the close sits within the day's high-low range, capturing intraday buying/selling pressure.
formulation: \text{CloseLocation}_t = \frac{\$close_t - \$low_t}{\$high_t - \$low_t + 10^{-12}}
"""
import pandas as pd
import numpy as np

def calculate_Close_location_1(daily_pv_path='daily_pv.h5', output_path='result.h5'):
    """
    Calculate Close_location_1 factor:
    (close - low) / (high - low + 1e-12)
    """
    df = pd.read_hdf(daily_pv_path, key='data')
    close = df['$close']
    low = df['$low']
    high = df['$high']
    factor = (close - low) / (high - low + 1e-12)
    factor.name = 'Close_location_1'
    result = factor.to_frame()
    result.index.names = ['datetime', 'instrument']
    result.to_hdf(output_path, key='data', mode='w')
    return result

if __name__ == '__main__':
    calculate_Close_location_1()

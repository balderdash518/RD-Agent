"""run 7_csi300_r3 loop 0 (accepted)
factor: unknown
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

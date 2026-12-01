"""run 6_csi1000_r2 loop 0 (accepted)
factor: unknown
"""
import pandas as pd
import numpy as np


def calculate_vwap_deviation_5d():
    df = pd.read_hdf('daily_pv.h5', key='data')
    df = df.copy()

    close = df['$close']
    volume = df['$volume']

    # Compute rolling sums per instrument over 5-day window
    pv = close * volume

    df['_pv'] = pv

    # Group by instrument to compute rolling sums
    grouped = df.groupby(level='instrument')

    rolling_pv = grouped['_pv'].rolling(window=5, min_periods=5).sum()
    rolling_vol = grouped['$volume'].rolling(window=5, min_periods=5).sum()

    # Align back to original index
    rolling_pv = rolling_pv.reset_index(level=0, drop=True).sort_index()
    rolling_vol = rolling_vol.reset_index(level=0, drop=True).sort_index()

    vwap_5 = rolling_pv / rolling_vol
    vwap_5 = vwap_5.replace([np.inf, -np.inf], np.nan)

    dev = (close - vwap_5) / vwap_5

    result = pd.DataFrame({'vwap_deviation_5d': dev})
    result.index.names = ['datetime', 'instrument']

    result.to_hdf('result.h5', key='data', mode='w')
    print(result)
    return result


if __name__ == '__main__':
    calculate_vwap_deviation_5d()

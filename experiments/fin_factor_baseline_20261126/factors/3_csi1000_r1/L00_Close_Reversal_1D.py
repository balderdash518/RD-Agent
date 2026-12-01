"""run 3_csi1000_r1 loop 0 (accepted)
factor: Close_Reversal_1D
description: [Intraday Microstructure Reversal Factor] Direct close-to-close reversal signal measuring the most recent 1-day price change. This complements the overnight-gap and intraday-return components by capturing the full close-to-close reversal.
formulation: REV_{t} = \frac{Close_{t-1}}{Close_{t}} - 1
"""
import pandas as pd
import numpy as np

def calculate_Close_Reversal_1D():
    df = pd.read_hdf('daily_pv.h5', key='data')
    df = df.reset_index()
    df = df.sort_values(['instrument', 'datetime'])

    close = df['$close']
    prev_close = df.groupby('instrument')['$close'].shift(1)

    rev = prev_close / close - 1.0

    result = pd.DataFrame({
        'Close_Reversal_1D': rev.values
    }, index=pd.MultiIndex.from_arrays([df['datetime'].values, df['instrument'].values], names=['datetime', 'instrument']))

    result = result.dropna()
    result.to_hdf('result.h5', key='data')
    print(result)

if __name__ == '__main__':
    calculate_Close_Reversal_1D()
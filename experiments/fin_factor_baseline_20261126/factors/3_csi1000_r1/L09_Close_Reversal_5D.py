"""run 3_csi1000_r1 loop 9 (accepted)
factor: Close_Reversal_5D
description: [Price Reversal Factor] 5-day close-to-close reversal signal capturing short-to-medium-term overreaction. This factor measures the cumulative return over the past 5 trading days (from Close_{t-5} to Close_t) and is negated to align with the reversal hypothesis. It is distinct from the existing 1-day, 2-day, 3-day, and 10-day reversal factors and provides a clean, low-turnover signal at the 5-day horizon.
formulation: CR_{5D,t} = -\left(\frac{Close_{t}}{Close_{t-5}} - 1\right)
"""
import pandas as pd
import numpy as np

def calculate_Close_Reversal_5D():
    df = pd.read_hdf('daily_pv.h5', key='data')
    df = df.reset_index()
    df = df.sort_values(['instrument', 'datetime'])

    close = df['$close']
    close_lag5 = df.groupby('instrument')['$close'].shift(5)

    rev = -(close / close_lag5 - 1.0)

    result = pd.DataFrame({
        'Close_Reversal_5D': rev.values
    }, index=pd.MultiIndex.from_arrays([df['datetime'].values, df['instrument'].values], names=['datetime', 'instrument']))

    result = result.dropna()
    result.to_hdf('result.h5', key='data')
    print(result)

if __name__ == '__main__':
    calculate_Close_Reversal_5D()
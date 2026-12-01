"""run 3_csi1000_r1 loop 8 (accepted)
factor: Close_Reversal_2D
description: [Price Reversal Factor] 2-day close-to-close reversal signal capturing very short-term overreaction. This factor measures the previous 2-day cumulative return and is negated to align with the reversal hypothesis (past winners underperform). It is distinct from the existing 1-day close reversal and complements it at the 2-day horizon.
formulation: CR_{2D,t} = -\left(\frac{Close_{t-1}}{Close_{t-3}} - 1\right)
"""
import pandas as pd
import numpy as np

def calculate_Close_Reversal_2D():
    df = pd.read_hdf('daily_pv.h5', key='data')
    df = df.reset_index()
    df = df.sort_values(['instrument', 'datetime'])

    close = df['$close']
    close_t1 = df.groupby('instrument')['$close'].shift(1)
    close_t3 = df.groupby('instrument')['$close'].shift(3)

    rev = -(close_t1 / close_t3 - 1.0)

    result = pd.DataFrame({
        'Close_Reversal_2D': rev.values
    }, index=pd.MultiIndex.from_arrays([df['datetime'].values, df['instrument'].values], names=['datetime', 'instrument']))

    result = result.dropna()
    result.to_hdf('result.h5', key='data')
    print(result)

if __name__ == '__main__':
    calculate_Close_Reversal_2D()
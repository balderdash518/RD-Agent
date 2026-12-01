"""run 3_csi1000_r1 loop 9 (accepted)
factor: Close_Reversal_1D_Lag1
description: [Price Reversal Factor] 1-day close-to-close reversal signal using the return from t-2 to t-1 (i.e., the most recent completed daily return), negated to align with the reversal hypothesis. This is distinct from the existing Close_Reversal_1D, which uses the contemporaneous return at t; the lagged version avoids any same-day look-ahead ambiguity and provides a clean, low-turnover short-term reversal signal.
formulation: CR^{lag1}_{1D,t} = -\left(\frac{Close_{t-1}}{Close_{t-2}} - 1\right)
"""
import pandas as pd
import numpy as np

def calculate_Close_Reversal_1D_Lag1():
    df = pd.read_hdf('daily_pv.h5', key='data')
    df = df.reset_index()
    df = df.sort_values(['instrument', 'datetime'])

    close = df['$close']
    close_t1 = df.groupby('instrument')['$close'].shift(1)
    close_t2 = df.groupby('instrument')['$close'].shift(2)

    ret = close_t1 / close_t2 - 1.0
    rev = -ret

    result = pd.DataFrame({
        'Close_Reversal_1D_Lag1': rev.values
    }, index=pd.MultiIndex.from_arrays([df['datetime'].values, df['instrument'].values], names=['datetime', 'instrument']))

    result = result.dropna()
    result.to_hdf('result.h5', key='data')
    print(result)

if __name__ == '__main__':
    calculate_Close_Reversal_1D_Lag1()

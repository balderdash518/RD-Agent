"""run 3_csi1000_r1 loop 8 (accepted)
factor: unknown
"""
import pandas as pd
import numpy as np

def calculate_Momentum_Reversal_10D():
    df = pd.read_hdf('daily_pv.h5', key='data')
    df = df.reset_index()
    df = df.sort_values(['instrument', 'datetime'])

    # Compute ratio Close_{t-1} / Close_{t-10}
    # Shift close by 1 to get Close_{t-1}
    df['close_prev'] = df.groupby('instrument')['$close'].shift(1)
    # Shift close by 10 to get Close_{t-10}
    df['close_10ago'] = df.groupby('instrument')['$close'].shift(10)

    # Momentum return: (Close_{t-1} / Close_{t-10}) - 1
    df['mom_ret_10'] = df['close_prev'] / df['close_10ago'] - 1

    # Negate to get reversal factor
    factor = -df['mom_ret_10']

    result = pd.DataFrame({
        'Momentum_Reversal_10D': factor.values
    }, index=pd.MultiIndex.from_arrays([df['datetime'].values, df['instrument'].values], names=['datetime', 'instrument']))

    result = result.dropna()
    result.to_hdf('result.h5', key='data')
    print(result)

if __name__ == '__main__':
    calculate_Momentum_Reversal_10D()

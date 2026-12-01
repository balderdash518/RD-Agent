"""run 7_csi300_r3 loop 0 (accepted)
factor: Overnight_gap_1
description: [Price Structure Factor] Overnight gap measuring the return from the prior day's close to today's open, capturing overnight information flow and sentiment shifts.
formulation: \text{OvernightGap}_t = \frac{\$open_t}{\$close_{t-1}} - 1
"""
import pandas as pd
import numpy as np


def calculate_Overnight_gap_1(data_path='daily_pv.h5', output_path='result.h5'):
    df = pd.read_hdf(data_path, key='data')
    df = df[['$open', '$close']].copy()
    df = df.sort_index()

    close_prev = df['$close'].groupby(level='instrument').shift(1)
    gap = df['$open'] / close_prev - 1.0

    result = gap.to_frame(name='Overnight_gap_1')
    result = result.dropna()
    result = result.astype('float64')
    result.to_hdf(output_path, key='data', mode='w')
    return result


if __name__ == '__main__':
    result = calculate_Overnight_gap_1()
    print(result)
    print(result.info())

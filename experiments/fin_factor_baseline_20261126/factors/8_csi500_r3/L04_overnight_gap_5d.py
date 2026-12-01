"""run 8_csi500_r3 loop 4 (accepted)
factor: overnight_gap_5d
description: [Intraday Price Dynamics Factor] Five-day average overnight gap, capturing the persistent component of close-to-open price movements. The overnight gap is defined as the return from the previous close to the current open, and the factor averages this gap over the past 5 trading days. This factor is designed to capture information flow and investor sentiment that occurs outside regular trading hours, which may be less exploited and provide a distinct signal for predicting short-term returns.
formulation: \text{Gap}_t = \frac{Open_t}{Close_{t-1}} - 1. \quad \text{factor}_t = \frac{1}{5} \sum_{i=1}^{5} \text{Gap}_{t-i+1}.
"""
import pandas as pd
import numpy as np

def calculate_overnight_gap_5d():
    df = pd.read_hdf('daily_pv.h5', key='data')
    df = df.reset_index()
    df = df.sort_values(['instrument', 'datetime'])
    df['prev_close'] = df.groupby('instrument')['$close'].shift(1)
    df['overnight_gap'] = (df['$open'] / df['prev_close']) - 1
    df['overnight_gap_5d'] = df.groupby('instrument')['overnight_gap'].transform(
        lambda x: x.rolling(window=5, min_periods=5).mean()
    )
    result = df[['datetime', 'instrument', 'overnight_gap_5d']].dropna()
    result = result.set_index(['datetime', 'instrument'])
    result = result.rename(columns={'overnight_gap_5d': 'overnight_gap_5d'})
    result.to_hdf('result.h5', key='data')
    print(result)

if __name__ == '__main__':
    calculate_overnight_gap_5d()
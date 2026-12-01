"""run 4_csi300_r2 loop 0 (accepted)
factor: IntradayRangePosition_5D
description: [Intraday Positioning Factor] Average close location within the daily high-low range over the past 5 days. Values near 1 indicate consistent closing near the high (intraday strength), while near 0 indicate closing near the low (intraday weakness).
formulation: \text{IRP}_{t} = \frac{1}{5} \sum_{i=0}^{4} \frac{$close_{t-i} - $low_{t-i}}{$high_{t-i} - $low_{t-i} + \epsilon}
"""
import pandas as pd
import numpy as np


def calculate_IntradayRangePosition_5D(daily_pv_path='daily_pv.h5', output_path='result.h5'):
    df = pd.read_hdf(daily_pv_path, key='data')

    close = df['$close']
    high = df['$high']
    low = df['$low']

    eps = 1e-8
    intraday_pos = (close - low) / (high - low + eps)

    # Group by instrument to compute rolling mean over past 5 days
    factor = intraday_pos.groupby(level='instrument').transform(
        lambda s: s.rolling(window=5, min_periods=5).mean()
    )

    result = factor.to_frame(name='IntradayRangePosition_5D')
    result = result.dropna()

    result.to_hdf(output_path, key='data', mode='w')
    return result


if __name__ == '__main__':
    result = calculate_IntradayRangePosition_5D()
    print(result)

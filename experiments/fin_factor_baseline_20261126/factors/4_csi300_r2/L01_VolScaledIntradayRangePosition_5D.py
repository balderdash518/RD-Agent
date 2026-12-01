"""run 4_csi300_r2 loop 1 (accepted)
factor: VolScaledIntradayRangePosition_5D
description: [Intraday Positioning Factor] Volatility-scaled version of the 5-day intraday range positioning signal. The average close location within the daily high-low range over the past 5 days is divided by the 20-day realized volatility of daily returns, conditioning the signal on market stress. High values indicate strong intraday strength in a calm regime, while low values indicate weakness or high volatility.
formulation: \text{VSIRP}_{t} = \frac{\frac{1}{5} \sum_{i=0}^{4} \frac{$close_{t-i} - $low_{t-i}}{$high_{t-i} - $low_{t-i} + \epsilon}}{\sigma_{20}(r)_{t} + \epsilon}
"""
import pandas as pd
import numpy as np

def calculate_VolScaledIntradayRangePosition_5D(daily_pv_path='daily_pv.h5', output_path='result.h5'):
    df = pd.read_hdf(daily_pv_path, key='data')

    close = df['$close']
    high = df['$high']
    low = df['$low']

    eps = 1e-8
    # Intraday positioning: (close - low) / (high - low + eps)
    intraday_pos = (close - low) / (high - low + eps)

    # 5-day rolling mean of intraday positioning
    pos_5d = intraday_pos.groupby(level='instrument').transform(
        lambda s: s.rolling(window=5, min_periods=5).mean()
    )

    # Daily returns: close_t / close_{t-1} - 1
    ret = close.groupby(level='instrument').transform(lambda s: s.pct_change(1))

    # 20-day rolling standard deviation of daily returns
    vol_20d = ret.groupby(level='instrument').transform(
        lambda s: s.rolling(window=20, min_periods=20).std()
    )

    # Volatility-scaled intraday range positioning
    factor = pos_5d / (vol_20d + eps)

    result = factor.to_frame(name='VolScaledIntradayRangePosition_5D')
    result = result.dropna()

    result.to_hdf(output_path, key='data', mode='w')
    return result

if __name__ == '__main__':
    result = calculate_VolScaledIntradayRangePosition_5D()
    print(result)
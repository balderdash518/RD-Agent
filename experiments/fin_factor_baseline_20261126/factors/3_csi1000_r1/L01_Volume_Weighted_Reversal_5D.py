"""run 3_csi1000_r1 loop 1 (accepted)
factor: Volume_Weighted_Reversal_5D
description: [Volume-Price Reversal Factor] Volume-weighted reversal over the past 5 trading days, where negative daily returns are weighted by a volume shock (volume relative to its 20-day moving average). This captures the idea that high-volume down days signal sentiment extremes that subsequently reverse.
formulation: VWR_{5D,t} = -\sum_{i=0}^{4} R_{t-i} \cdot \frac{Volume_{t-i}}{\overline{Volume}_{20,t-i}}
"""
import pandas as pd
import numpy as np

def calculate_Volume_Weighted_Reversal_5D():
    df = pd.read_hdf('daily_pv.h5', key='data')
    df = df.reset_index()
    df = df.sort_values(['instrument', 'datetime'])

    # Daily returns: R_t = Close_t / Close_{t-1} - 1
    close = df['$close']
    prev_close = df.groupby('instrument')['$close'].shift(1)
    ret = close / prev_close - 1.0

    # 20-day simple moving average of volume ending at each day
    vol = df['$volume']
    vol_ma20 = df.groupby('instrument')['$volume'].transform(lambda x: x.rolling(window=20, min_periods=20).mean())

    # Volume shock = Volume_t / MA20(Volume)_t
    vol_shock = vol / vol_ma20

    # Weighted return contribution: R_t * vol_shock_t
    weighted_ret = ret * vol_shock

    # Sum over the last 5 trading days (t, t-1, ..., t-4), then negate
    # rolling sum of weighted_ret over 5 days, shifted by 0 so that it includes current day
    # We want -sum_{i=0}^{4} weighted_ret_{t-i}
    # rolling(window=5) gives sum of current and 4 previous if we use the current row
    # So we can compute rolling sum directly on weighted_ret.
    weighted_ret_series = pd.Series(weighted_ret.values, index=df.index)
    roll_sum = weighted_ret_series.groupby(df['instrument']).rolling(window=5, min_periods=5).sum()
    # The result of groupby rolling has a MultiIndex (instrument, original_index); reset to align
    roll_sum = roll_sum.reset_index(level=0, drop=True)
    roll_sum = roll_sum.sort_index()
    vwr = -roll_sum

    result = pd.DataFrame({
        'Volume_Weighted_Reversal_5D': vwr.values
    }, index=pd.MultiIndex.from_arrays([df['datetime'].values, df['instrument'].values], names=['datetime', 'instrument']))

    result = result.dropna()
    result.to_hdf('result.h5', key='data')
    print(result)

if __name__ == '__main__':
    calculate_Volume_Weighted_Reversal_5D()
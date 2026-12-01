"""run 7_csi300_r3 loop 1 (accepted)
factor: Intraday_range_vol_norm_5
description: [Volatility-Normalized Price Structure Factor] Intraday range on day t divided by the 5-day rolling average of intraday ranges, normalizing realized intraday volatility by its recent level.
formulation: \text{IntradayRangeVolNorm5}_t = \frac{\text{IntradayRange}_t}{\overline{\text{IntradayRange}}_{t,5} + 10^{-6}} \quad \text{where} \quad \text{IntradayRange}_t = \frac{\$high_t - \$low_t}{\$close_{t-1}} \quad \text{and} \quad \overline{\text{IntradayRange}}_{t,5} = \frac{1}{5}\sum_{i=0}^{4}\text{IntradayRange}_{t-i}
"""
import pandas as pd
import numpy as np

def calculate_Intraday_range_vol_norm_5(df):
    """
    Calculate Intraday range volatility normalized by 5-day rolling average.
    """
    # Ensure sorted by datetime and instrument
    df = df.sort_index()

    # Previous close per instrument (shift by 1 within each instrument)
    prev_close = df.groupby(level='instrument')['$close'].shift(1)

    # Intraday range: (high_t - low_t) / close_{t-1}
    intraday_range = (df['$high'] - df['$low']) / prev_close

    # 5-day rolling average of intraday range per instrument
    rolling_avg = intraday_range.groupby(level='instrument').rolling(window=5, min_periods=5).mean()
    # The result of groupby rolling has MultiIndex (instrument, datetime, instrument?) - need to reset properly
    # Better: use transform to align with original index
    rolling_avg = intraday_range.groupby(level='instrument').transform(lambda x: x.rolling(window=5, min_periods=5).mean())

    # Factor: intraday range / (5-day rolling average + 1e-6)
    factor = intraday_range / (rolling_avg + 1e-6)

    result = factor.to_frame(name='Intraday_range_vol_norm_5')
    result = result.replace([np.inf, -np.inf], np.nan)
    return result

if __name__ == '__main__':
    df = pd.read_hdf('daily_pv.h5', key='data')
    result = calculate_Intraday_range_vol_norm_5(df)
    result.to_hdf('result.h5', key='data', mode='w')
    print(result)

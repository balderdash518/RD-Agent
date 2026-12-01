"""run 5_csi500_r2 loop 13 (accepted)
factor: intraday_return_volatility_5d
description: [Volatility/Risk Factor] 5-day average intraday return volatility, measured as the population standard deviation of daily intraday returns (Close/Open - 1) over the past 5 trading days. Captures the risk asymmetry between intraday and overnight components; a higher value indicates more erratic intraday price movement, which may signal uncertainty or speculative pressure distinct from close-to-close and range-based volatility measures.
formulation: r^{intra}_{t} = \frac{Close_{t}}{Open_{t}} - 1, \quad IRV_{5,t} = \sqrt{\frac{1}{5}\sum_{i=1}^{5}\left(r^{intra}_{t-i} - \bar{r}^{intra}_{5,t}\right)^2}, \quad \bar{r}^{intra}_{5,t} = \frac{1}{5}\sum_{i=1}^{5}r^{intra}_{t-i}
"""
import pandas as pd
import numpy as np

def calculate_intraday_return_volatility_5d(daily_pv_path='daily_pv.h5', output_path='result.h5'):
    df = pd.read_hdf(daily_pv_path, key='data')
    df = df.sort_index()

    open_ = df['$open']
    close_ = df['$close']

    # Intraday return on day t: Close_t / Open_t - 1
    intraday_return = close_ / open_ - 1.0

    # 5-day rolling population standard deviation of intraday returns, using days t-1..t-5 (shift by 1 then roll window 5)
    ret_shifted = intraday_return.groupby(level='instrument').shift(1)
    factor = ret_shifted.groupby(level='instrument').rolling(window=5, min_periods=5).std(ddof=0)
    factor = factor.reset_index(level=0, drop=True)

    result = factor.to_frame(name='intraday_return_volatility_5d')
    result = result.dropna()
    result = result.sort_index()

    result.to_hdf(output_path, key='data', mode='w')
    print(result)
    return result

if __name__ == '__main__':
    calculate_intraday_return_volatility_5d()

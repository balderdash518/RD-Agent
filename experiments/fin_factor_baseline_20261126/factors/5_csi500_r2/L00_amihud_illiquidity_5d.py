"""run 5_csi500_r2 loop 0 (accepted)
factor: amihud_illiquidity_5d
description: [Liquidity Factor] Amihud-style illiquidity proxy computed as the 5-day average of absolute daily returns divided by dollar volume. Captures price impact per unit of trading activity, a distinct liquidity-risk dimension.
formulation: ILLIQ_t = \frac{1}{5}\sum_{i=1}^{5}\frac{|r_{t-i}|}{Volume_{t-i}\cdot Close_{t-i}} \quad,\quad r_{t-i} = \frac{Close_{t-i}}{Close_{t-i-1}} - 1
"""
import pandas as pd
import numpy as np

def calculate_amihud_illiquidity_5d(daily_pv_path, output_path):
    df = pd.read_hdf(daily_pv_path, key="data")
    df = df[['$close', '$volume']].copy()
    df = df.sort_index()

    close = df['$close']
    volume = df['$volume']

    # daily return: Close_t / Close_{t-1} - 1, per instrument
    prev_close = close.groupby(level='instrument').shift(1)
    daily_ret = close / prev_close - 1.0

    # illiquidity per day
    abs_ret = daily_ret.abs()
    dollar_volume = volume * close
    illiq = abs_ret / dollar_volume

    # 5-day average of illiq where the formula uses r_{t-i} for i=1..5, i.e. illiq at days t-1..t-5
    # Equivalently, rolling mean of illiq over 5 days shifted by 1 (lagged)
    illiq_shifted = illiq.groupby(level='instrument').shift(1)
    factor = illiq_shifted.groupby(level='instrument').rolling(window=5, min_periods=5).mean()
    factor = factor.reset_index(level=0, drop=True)
    factor.name = 'amihud_illiquidity_5d'

    result = factor.to_frame()
    result.to_hdf(output_path, key='data')
    return result

if __name__ == "__main__":
    result = calculate_amihud_illiquidity_5d("daily_pv.h5", "result.h5")
    print(result)

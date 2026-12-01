"""run 2_csi500_r1 loop 15 (accepted)
factor: VWAP_Ratio_10D
description: [Volume-Confirmed Price Pressure Factor] 10-day volume-weighted average price (VWAP) ratio: close_t / VWAP_{10,t} - 1, where VWAP uses close and volume over the 10-day window. Measures whether the current close is above or below the volume-weighted price level, capturing volume-confirmed price pressure; distinct from the 5-day VWAP deviation previously tested and from signed return factors.
formulation: \text{VWAPRatio}_{10,t} = \frac{close_t}{\text{VWAP}_{10,t}} - 1, \quad \text{VWAP}_{10,t} = \frac{\sum_{i=1}^{10} close_{t-i+1} \cdot volume_{t-i+1}}{\sum_{i=1}^{10} volume_{t-i+1} + \epsilon}
"""
import pandas as pd
import numpy as np

def calculate_VWAP_Ratio_10D():
    df = pd.read_hdf("daily_pv.h5", key="data")
    df = df[['$close', '$volume']].copy()
    df = df.sort_index()

    close_s = df['$close']
    volume_s = df['$volume']

    # Compute rolling VWAP over 10 days per instrument
    pv = close_s * volume_s

    grouped_pv = pv.groupby(level='instrument')
    grouped_vol = volume_s.groupby(level='instrument')

    roll_pv_sum = grouped_pv.rolling(10, min_periods=10).sum()
    roll_vol_sum = grouped_vol.rolling(10, min_periods=10).sum()

    roll_pv_sum.index = roll_pv_sum.index.droplevel(0)
    roll_vol_sum.index = roll_vol_sum.index.droplevel(0)

    roll_pv_sum = roll_pv_sum.reindex(df.index)
    roll_vol_sum = roll_vol_sum.reindex(df.index)

    eps = 1e-6
    vwap_10 = roll_pv_sum / (roll_vol_sum + eps)

    factor = close_s / vwap_10 - 1.0

    result = factor.to_frame('VWAP_Ratio_10D')
    result = result.dropna()

    result.to_hdf('result.h5', key='data', mode='w')

    return result

if __name__ == '__main__':
    result = calculate_VWAP_Ratio_10D()
    print(result)

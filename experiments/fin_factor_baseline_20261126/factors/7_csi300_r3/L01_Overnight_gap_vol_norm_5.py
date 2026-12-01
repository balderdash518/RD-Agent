"""run 7_csi300_r3 loop 1 (accepted)
factor: Overnight_gap_vol_norm_5
description: [Volatility-Normalized Price Structure Factor] Overnight gap on day t divided by the 5-day rolling standard deviation of overnight gaps, stabilizing the cross-sectional distribution of overnight information shocks.
formulation: \text{OvernightGapVolNorm5}_t = \frac{\text{OvernightGap}_t}{\sigma_5(\text{OvernightGap})_t + 10^{-6}} \quad \text{where} \quad \text{OvernightGap}_t = \frac{\$open_t}{\$close_{t-1}} - 1 \quad \text{and} \quad \sigma_5(\text{OvernightGap})_t = \sqrt{\frac{1}{5}\sum_{i=0}^{4}\left(\text{OvernightGap}_{t-i} - \overline{\text{OvernightGap}}_{t,5}\right)^2}
"""
import pandas as pd
import numpy as np

def calculate_Overnight_gap_vol_norm_5(data_path='daily_pv.h5', output_path='result.h5'):
    df = pd.read_hdf(data_path, key='data')
    df = df[['$open', '$close']].copy()
    df = df.sort_index()

    close_prev = df['$close'].groupby(level='instrument').shift(1)
    gap = df['$open'] / close_prev - 1.0

    grouped = gap.groupby(level='instrument')
    roll_std = grouped.transform(lambda s: s.rolling(window=5, min_periods=5).std())

    factor = gap / (roll_std + 1e-6)

    result = factor.to_frame(name='Overnight_gap_vol_norm_5')
    result = result.dropna()
    result = result.astype('float64')
    result.to_hdf(output_path, key='data', mode='w')
    return result

if __name__ == '__main__':
    result = calculate_Overnight_gap_vol_norm_5()
    print(result)
    print(result.info())

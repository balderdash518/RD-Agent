"""run 1_csi300_r1 loop 3 (accepted)
factor: ID_PR20_Z
description: [Reversal Factor] 20-day average intraday return (close-to-open), normalized by its own 60-day rolling standard deviation. Isolates the intraday component of price moves, which tends to mean-revert. Time-series normalization preserves magnitude information and cross-sectional dispersion, unlike cross-sectional rank.
formulation: ID_{t} = \frac{\$close_{t}}{\$open_{t}} - 1; \quad ID\_PR20_{t} = \frac{1}{20} \sum_{i=0}^{19} ID_{t-i}; \quad ID\_PR20\_Z_{t} = \frac{ID\_PR20_{t}}{\sigma_{60}(ID\_PR20)_{t} + 10^{-12}}
"""
import pandas as pd
import numpy as np

def calculate_ID_PR20_Z(daily_pv_path="daily_pv.h5"):
    # Load data
    df = pd.read_hdf(daily_pv_path, key="data")
    df = df.sort_index()

    open_px = df['$open']
    close_px = df['$close']

    # Intraday return: close / open - 1
    id_ret = close_px / open_px - 1.0

    # 20-day rolling mean of intraday return per instrument
    id_pr20 = id_ret.groupby(level='instrument').transform(
        lambda s: s.rolling(window=20, min_periods=20).mean()
    )

    # 60-day rolling std of id_pr20 per instrument
    sigma60 = id_pr20.groupby(level='instrument').transform(
        lambda s: s.rolling(window=60, min_periods=60).std()
    )

    # Normalized factor
    factor = id_pr20 / (sigma60 + 1e-12)

    result = factor.to_frame(name='ID_PR20_Z')
    result = result.dropna()

    result.to_hdf("result.h5", key="data", mode="w")
    return result

if __name__ == "__main__":
    result = calculate_ID_PR20_Z()
    print(result)
    print('\nData type:', type(result))
    print('Shape:', result.shape)
    print('Columns:', result.columns.tolist())

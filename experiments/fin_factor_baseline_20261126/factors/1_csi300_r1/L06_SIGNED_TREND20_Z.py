"""run 1_csi300_r1 loop 6 (accepted)
factor: SIGNED_TREND20_Z
description: [Momentum / Trend Factor] Sign-aware, time-series z-scored 20-day trend factor. Measures the risk-adjusted mean daily close-to-close return over the last 20 trading days (a Sharpe-like trend signal), preserving direction (positive = up-trend, negative = down-trend) and normalized by its own 60-day rolling standard deviation to preserve magnitude information and cross-sectional dispersion.
formulation: r_t = \frac{\$close_t}{\text{Ref}(\$close,1)_t} - 1; \quad \text{TREND20}_t = \frac{\frac{1}{20}\sum_{i=0}^{19} r_{t-i}}{\text{Std}(r,20)_t + 10^{-12}}; \quad \text{SIGNED\_TREND20\_Z}_t = \frac{\text{TREND20}_t}{\sigma_{60}(\text{TREND20})_t + 10^{-12}}
"""
import pandas as pd
import numpy as np

def calculate_SIGNED_TREND20_Z(daily_pv_path="daily_pv.h5"):
    # Load data
    df = pd.read_hdf(daily_pv_path, key="data")
    df = df.sort_index()

    close_px = df['$close']

    # Daily close-to-close return
    prev_close = close_px.groupby(level='instrument').shift(1)
    ret = close_px / prev_close - 1.0

    # Group by instrument
    ret_grouped = ret.groupby(level='instrument')

    # 20-day mean and std of returns
    mean_r20 = ret_grouped.transform(lambda s: s.rolling(window=20, min_periods=20).mean())
    std_r20 = ret_grouped.transform(lambda s: s.rolling(window=20, min_periods=20).std())

    # TREND20
    trend20 = mean_r20 / (std_r20 + 1e-12)

    # 60-day rolling std of TREND20 (re-group since transform keeps index)
    trend20_grouped = trend20.groupby(level='instrument')
    sigma_60 = trend20_grouped.transform(lambda s: s.rolling(window=60, min_periods=60).std())

    # Final factor
    factor = trend20 / (sigma_60 + 1e-12)

    result = factor.to_frame(name='SIGNED_TREND20_Z')
    result = result.dropna()

    result.to_hdf("result.h5", key="data", mode="w")
    return result

if __name__ == "__main__":
    result = calculate_SIGNED_TREND20_Z()
    print(result)
    print('\nData type:', type(result))
    print('Shape:', result.shape)
    print('Columns:', result.columns.tolist())

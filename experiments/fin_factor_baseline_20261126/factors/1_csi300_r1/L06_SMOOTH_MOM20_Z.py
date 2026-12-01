"""run 1_csi300_r1 loop 6 (accepted)
factor: SMOOTH_MOM20_Z
description: [Momentum / Smoothness Factor] Sign-aware, time-series z-scored 20-day smooth momentum factor. Multiplies the signed 20-day mean daily return by the ratio of mean absolute return to return volatility, producing a signal that is large and positive for smooth up-trends, large and negative for noisy down-trends, and small when the path is choppy relative to its net direction. Normalized by its own 60-day rolling standard deviation to preserve magnitude and cross-sectional dispersion.
formulation: r_t = \frac{\$close_t}{\text{Ref}(\$close,1)_t} - 1; \quad \text{SMOOTH\_MOM20}_t = \left( \frac{1}{20}\sum_{i=0}^{19} r_{t-i} \right) \cdot \frac{\frac{1}{20}\sum_{i=0}^{19}|r_{t-i}|}{\text{Std}(r,20)_t + 10^{-12}}; \quad \text{SMOOTH\_MOM20\_Z}_t = \frac{\text{SMOOTH\_MOM20}_t}{\sigma_{60}(\text{SMOOTH\_MOM20})_t + 10^{-12}}
"""
import pandas as pd
import numpy as np

def calculate_SMOOTH_MOM20_Z(daily_pv_path="daily_pv.h5"):
    df = pd.read_hdf(daily_pv_path, key="data")
    df = df.sort_index()

    close_px = df['$close']

    # Daily close-to-close return per instrument
    prev_close = close_px.groupby(level='instrument').shift(1)
    r = close_px / prev_close - 1.0

    def per_instrument(s):
        # 20-day mean return
        mean_r = s.rolling(window=20, min_periods=20).mean()
        # 20-day mean absolute return
        mean_abs_r = s.abs().rolling(window=20, min_periods=20).mean()
        # 20-day rolling std (sample std, ddof=1)
        std_r = s.rolling(window=20, min_periods=20).std()
        # smooth momentum
        smooth_mom20 = mean_r * (mean_abs_r / (std_r + 1e-12))
        # 60-day rolling std of smooth momentum
        sigma60 = smooth_mom20.rolling(window=60, min_periods=60).std()
        # z-score
        z = smooth_mom20 / (sigma60 + 1e-12)
        return z

    factor = r.groupby(level='instrument').transform(per_instrument)

    result = factor.to_frame(name='SMOOTH_MOM20_Z')
    result = result.dropna()

    result.to_hdf("result.h5", key="data", mode="w")
    return result


if __name__ == "__main__":
    result = calculate_SMOOTH_MOM20_Z()
    print(result)
    print('\nData type:', type(result))
    print('Shape:', result.shape)
    print('Columns:', result.columns.tolist())

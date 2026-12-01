"""run 1_csi300_r1 loop 3 (accepted)
factor: ON_PR20_Z
description: [Reversal Factor] 20-day average overnight return (previous close-to-open), normalized by its own 60-day rolling standard deviation. Isolates the overnight gap component, which captures transitory overreaction to news. Time-series normalization preserves magnitude information and cross-sectional dispersion, unlike cross-sectional rank.
formulation: ON_{t} = \frac{\$open_{t}}{\text{Ref}(\$close, 1)_{t}} - 1; \quad ON\_PR20_{t} = \frac{1}{20} \sum_{i=0}^{19} ON_{t-i}; \quad ON\_PR20\_Z_{t} = \frac{ON\_PR20_{t}}{\sigma_{60}(ON\_PR20)_{t} + 10^{-12}}
"""
import pandas as pd
import numpy as np

def calculate_ON_PR20_Z(daily_pv_path="daily_pv.h5"):
    # Load data
    df = pd.read_hdf(daily_pv_path, key="data")
    # Ensure sorted
    df = df.sort_index()

    # Extract needed columns
    open_px = df['$open']
    close_px = df['$close']

    # Previous close per instrument
    prev_close = close_px.groupby(level='instrument').shift(1)

    # Overnight return
    on = open_px / prev_close - 1.0

    # 20-day rolling mean per instrument
    on_pr20 = on.groupby(level='instrument').transform(lambda s: s.rolling(window=20, min_periods=20).mean())

    # 60-day rolling std of ON_PR20 per instrument
    sigma60 = on_pr20.groupby(level='instrument').transform(lambda s: s.rolling(window=60, min_periods=60).std())

    # Normalized factor
    on_pr20_z = on_pr20 / (sigma60 + 1e-12)

    # Build result dataframe
    result = on_pr20_z.to_frame(name='ON_PR20_Z')
    # Drop NaNs
    result = result.dropna()

    # Save
    result.to_hdf("result.h5", key="data", mode="w")
    return result

if __name__ == "__main__":
    result = calculate_ON_PR20_Z()
    print(result)
    print('\nData type:', type(result))
    print('Shape:', result.shape)
    print('Columns:', result.columns.tolist())
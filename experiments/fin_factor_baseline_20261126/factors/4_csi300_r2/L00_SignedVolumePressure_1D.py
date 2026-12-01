"""run 4_csi300_r2 loop 0 (accepted)
factor: SignedVolumePressure_1D
description: [Microstructure Factor] Adverse-selection pressure measured as the ratio of signed 1-day return to volume, normalized by its 20-day rolling mean absolute value. High values indicate strong price moves on low volume (potential manipulation or illiquidity), while low values indicate strong volume-confirmed moves.
formulation: \text{SP}_{t} = \frac{r_t / V_t}{\frac{1}{20}\sum_{i=1}^{20} |r_{t-i} / V_{t-i}|}
"""
import pandas as pd
import numpy as np

def calculate_SignedVolumePressure_1D(daily_pv_path: str = "daily_pv.h5", output_path: str = "result.h5"):
    df = pd.read_hdf(daily_pv_path, key="data")

    df = df.sort_index()

    close = df["$close"]
    volume = df["$volume"]

    # 1-day return
    ret = close.groupby(level="instrument").transform(lambda s: s / s.shift(1) - 1)

    # signed pressure = ret / volume
    with np.errstate(divide="ignore", invalid="ignore"):
        pressure = ret / volume

    pressure = pressure.replace([np.inf, -np.inf], np.nan)

    # 20-day rolling mean of absolute pressure (per instrument), inclusive of current day
    abs_pressure = pressure.abs()

    baseline = abs_pressure.groupby(level="instrument").transform(
        lambda s: s.rolling(window=20, min_periods=20).mean()
    )

    with np.errstate(divide="ignore", invalid="ignore"):
        factor = pressure / baseline

    factor = factor.replace([np.inf, -np.inf], np.nan)

    result = factor.to_frame(name="SignedVolumePressure_1D")
    result = result.dropna()

    result.to_hdf(output_path, key="data", mode="w")

    return result

if __name__ == "__main__":
    result = calculate_SignedVolumePressure_1D()
    print(result)
    print("Shape:", result.shape)
    print("Non-null count:", result.notna().sum())

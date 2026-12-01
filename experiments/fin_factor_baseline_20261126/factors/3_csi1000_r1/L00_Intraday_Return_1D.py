"""run 3_csi1000_r1 loop 0 (accepted)
factor: Intraday_Return_1D
description: [Intraday Microstructure Reversal Factor] Intraday return captures sentiment-driven moves within the trading session that may reverse on the next day. This factor is the 1-day close-to-open return.
formulation: INTRADAY_{t} = \frac{Close_{t}}{Open_{t}} - 1
"""
import pandas as pd
import numpy as np


def calculate_Intraday_Return_1D():
    df = pd.read_hdf("daily_pv.h5", key="data")

    close = df["$close"]
    open_ = df["$open"]

    factor = close / open_ - 1.0
    factor = factor.replace([np.inf, -np.inf], np.nan)

    result = factor.to_frame(name="Intraday_Return_1D")
    result = result.dropna()
    result.index.names = ["datetime", "instrument"]

    result.to_hdf("result.h5", key="data", mode="w")
    print(result)
    return result


if __name__ == "__main__":
    calculate_Intraday_Return_1D()
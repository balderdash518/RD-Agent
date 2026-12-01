"""run 3_csi1000_r1 loop 0 (accepted)
factor: Overnight_Gap_1D
description: [Intraday Microstructure Reversal Factor] Overnight gap captures information-driven moves that may reverse during the intraday session. This factor is the 1-day overnight gap: open price relative to previous close minus one.
formulation: GAP_{t} = \frac{Open_{t}}{Close_{t-1}} - 1
"""
import pandas as pd
import numpy as np


def calculate_Overnight_Gap_1D():
    df = pd.read_hdf("daily_pv.h5", key="data")

    df = df.reset_index()
    df = df.sort_values(["instrument", "datetime"]).reset_index(drop=True)

    df["prev_close"] = df.groupby("instrument")["$close"].shift(1)

    df["gap"] = df["$open"] / df["prev_close"] - 1.0

    df = df.set_index(["datetime", "instrument"])
    result = df[["gap"]].rename(columns={"gap": "Overnight_Gap_1D"})

    result.to_hdf("result.h5", key="data", mode="w")
    return result


if __name__ == "__main__":
    result = calculate_Overnight_Gap_1D()
    print(result)
    print(result.info())

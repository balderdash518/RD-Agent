"""run 9_csi1000_r3 loop 1 (accepted)
factor: intraday_reversal_x_volume_ratio_1d
description: [Volume-Conditioned Reversal Factor] Negative intraday return weighted by relative volume over the past 20 days. Intraday moves on abnormally high volume are more likely to be liquidity-driven overreactions that reverse the next day.
formulation: f_t = -\ln\left(\frac{close_t}{open_t}\right) \cdot \frac{V_t}{\frac{1}{20}\sum_{i=0}^{19} V_{t-i}}
"""
import pandas as pd
import numpy as np

def calculate_intraday_reversal_x_volume_ratio_1d(df):
    """
    Calculate volume-conditioned reversal factor:
    -ln(close/open) * (V_t / mean(V over trailing 20 days))
    Args:
        df: DataFrame with MultiIndex (datetime, instrument) and columns $open, $close, $volume
    Returns:
        Series with same index as df, name 'intraday_reversal_x_volume_ratio_1d'
    """
    # Calculate intraday reversal component
    open_prices = df['$open']
    close_prices = df['$close']
    ratio = close_prices / open_prices
    ratio = ratio.replace([np.inf, -np.inf], np.nan)
    ratio = ratio.where((open_prices > 0) & (close_prices > 0), 1.0)
    intraday_rev = -np.log(ratio)

    # Calculate rolling mean volume over trailing 20 days (including day t)
    volume = df['$volume']
    # Group by instrument to compute rolling mean within each instrument
    # Since df is MultiIndex (datetime, instrument), we need to group by instrument
    # and compute rolling mean over time per instrument
    if isinstance(volume.index, pd.MultiIndex):
        vol_rolling_mean = volume.groupby(level='instrument').transform(
            lambda s: s.rolling(window=20, min_periods=20).mean()
        )
    else:
        vol_rolling_mean = volume.rolling(window=20, min_periods=20).mean()

    # Compute volume ratio
    vol_ratio = volume / vol_rolling_mean
    vol_ratio = vol_ratio.replace([np.inf, -np.inf], np.nan)

    # Multiply reversal by volume ratio
    factor_values = intraday_rev * vol_ratio
    factor_values.name = 'intraday_reversal_x_volume_ratio_1d'
    return factor_values


if __name__ == '__main__':
    # Read the daily price and volume data
    df = pd.read_hdf('daily_pv.h5', key='data')
    # Compute factor
    result = calculate_intraday_reversal_x_volume_ratio_1d(df)
    # Convert to DataFrame with single column
    result_df = result.to_frame()
    # Save to HDF5
    result_df.to_hdf('result.h5', key='data', mode='w')
    print(result_df)

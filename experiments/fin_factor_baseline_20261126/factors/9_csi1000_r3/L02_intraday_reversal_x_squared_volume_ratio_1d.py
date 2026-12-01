"""run 9_csi1000_r3 loop 2 (accepted)
factor: intraday_reversal_x_squared_volume_ratio_1d
description: [Volume-Conditioned Reversal Factor] Negative intraday return weighted by the square of the 20-day relative volume ratio. The squared volume ratio amplifies intraday moves that occur on extreme volume, which are more likely to be liquidity-driven overreactions that reverse. The factor is oriented so that high values predict negative future returns (reversal).
formulation: f_t = -\ln\left(\frac{close_t}{open_t}\right) \cdot \left(\frac{V_t}{\frac{1}{20}\sum_{i=0}^{19} V_{t-i}}\right)^2
"""
import pandas as pd
import numpy as np

def calculate_intraday_reversal_x_squared_volume_ratio_1d(df):
    """
    Calculate volume-conditioned intraday reversal factor:
    f_t = -ln(close_t / open_t) * (V_t / mean(V_{t-19..t}))^2
    The 20-day mean volume includes the current day.
    """
    # Ensure datetime index is sorted for rolling operations
    df = df.sort_index()

    # Compute intraday log return (negative for reversal)
    open_prices = df['$open']
    close_prices = df['$close']
    ratio = close_prices / open_prices
    ratio = ratio.replace([np.inf, -np.inf], np.nan)
    ratio = ratio.where((open_prices > 0) & (close_prices > 0), 1.0)
    rev = -np.log(ratio)

    # Compute 20-day trailing mean volume per instrument
    volume = df['$volume']
    # rolling with window 20, min_periods=20 to require full window
    mean_vol = volume.groupby(level='instrument').rolling(window=20, min_periods=20).mean()
    # After groupby-rolling, the index has (instrument, datetime); align back to original MultiIndex
    mean_vol = mean_vol.reset_index(level=0, drop=True).sort_index()
    mean_vol = mean_vol.reindex(df.index)

    # Volume ratio squared
    vol_ratio_sq = (volume / mean_vol) ** 2

    # Final factor
    factor_values = rev * vol_ratio_sq
    factor_values.name = 'intraday_reversal_x_squared_volume_ratio_1d'
    return factor_values

if __name__ == '__main__':
    # Read the daily price and volume data
    df = pd.read_hdf('daily_pv.h5', key='data')
    # Compute factor
    result = calculate_intraday_reversal_x_squared_volume_ratio_1d(df)
    # Convert to DataFrame with single column
    result_df = result.to_frame()
    # Save to HDF5
    result_df.to_hdf('result.h5', key='data', mode='w')
    print(result_df)

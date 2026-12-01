"""run 4_csi300_r2 loop 2 (accepted)
factor: DownsideSemivarianceScaledIntradayRangePosition_5D
description: [Intraday Positioning Factor] Downside-risk-scaled version of the 5-day intraday range positioning signal. The average close location within the daily high-low range over the past 5 days is divided by the 20-day downside semideviation of daily returns, conditioning the signal on downside stress rather than symmetric volatility. High values indicate strong intraday strength relative to recent downside risk; low values indicate weakness or elevated downside stress.
formulation: \text{DSSIRP}_{t} = \frac{\frac{1}{5} \sum_{i=0}^{4} \frac{$close_{t-i} - $low_{t-i}}{$high_{t-i} - $low_{t-i} + \epsilon}}{\sigma^{-}_{20}(r)_{t} + \epsilon}, \quad \sigma^{-}_{20}(r)_{t} = \sqrt{\frac{1}{20}\sum_{j=0}^{19} \min(r_{t-j}, 0)^2}
"""
import pandas as pd
import numpy as np

def calculate_DownsideSemivarianceScaledIntradayRangePosition_5D(daily_pv_path='daily_pv.h5', output_path='result.h5'):
    df = pd.read_hdf(daily_pv_path, key='data')

    close = df['$close']
    high = df['$high']
    low = df['$low']

    eps = 1e-8

    # Intraday positioning: (close - low) / (high - low + eps)
    intraday_pos = (close - low) / (high - low + eps)

    # 5-day rolling mean of intraday positioning
    pos_5d = intraday_pos.groupby(level='instrument').transform(
        lambda s: s.rolling(window=5, min_periods=5).mean()
    )

    # Daily returns: close_t / close_{t-1} - 1
    ret = close.groupby(level='instrument').transform(lambda s: s.pct_change(1))

    # Downside returns: min(r, 0)
    downside_ret = ret.clip(upper=0.0)

    # 20-day downside semideviation: sqrt(mean of squared negative returns)
    downside_semidev_20d = downside_ret.groupby(level='instrument').transform(
        lambda s: np.sqrt(s.pow(2).rolling(window=20, min_periods=20).mean())
    )

    # Downside-semivariance-scaled intraday range positioning
    factor = pos_5d / (downside_semidev_20d + eps)

    result = factor.to_frame(name='DownsideSemivarianceScaledIntradayRangePosition_5D')
    result = result.dropna()

    result.to_hdf(output_path, key='data', mode='w')
    return result


if __name__ == '__main__':
    result = calculate_DownsideSemivarianceScaledIntradayRangePosition_5D()
    print(result)

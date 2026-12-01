"""run 8_csi500_r3 loop 25 (accepted)
factor: intraday_momentum_vol_conditioned_vol_norm_10d
description: [Intraday Price Dynamics Factor] Ten-day volatility-normalized intraday momentum with volume weighting only on high-volume days. Each daily intraday return is weighted by its relative volume (Volume_t / 10-day average volume) if the relative volume exceeds 1, and weighted by 1 otherwise. The weighted average is then divided by the 10-day standard deviation of intraday returns. This factor emphasizes high-volume momentum days while avoiding the noise introduced by weighting all days by volume.
formulation: \text{IntradayRet}_t = \frac{Close_t}{Open_t} - 1. \quad v_t = \frac{Volume_t}{\frac{1}{10} \sum_{i=1}^{10} Volume_{t-i+1} + \epsilon}. \quad w_t = \begin{cases} v_t & \text{if } v_t > 1 \\ 1 & \text{otherwise} \end{cases}. \quad \sigma^{IR}_t = \sqrt{\frac{1}{10} \sum_{i=1}^{10} \left( \text{IntradayRet}_{t-i+1} - \overline{\text{IntradayRet}} \right)^2}, \quad \overline{\text{IntradayRet}} = \frac{1}{10} \sum_{i=1}^{10} \text{IntradayRet}_{t-i+1}. \quad \text{factor}_t = \frac{1}{10} \sum_{i=1}^{10} \frac{w_{t-i+1} \cdot \text{IntradayRet}_{t-i+1}}{\sigma^{IR}_t + \epsilon}, \quad \epsilon = 1 \times 10^{-8}.
"""
import pandas as pd
import numpy as np

def calculate_intraday_momentum_vol_conditioned_vol_norm_10d(daily_pv_path='daily_pv.h5', output_path='result.h5'):
    df = pd.read_hdf(daily_pv_path, key='data')
    df = df[['$open', '$close', '$volume']].copy()
    df = df.sort_index()

    window = 10
    eps = 1e-8

    def calc_factor(group):
        open_ = group['$open']
        close = group['$close']
        volume = group['$volume']

        intraday_ret = close / open_ - 1

        # relative volume: Volume_t / 10-day avg volume (inclusive of current day, per formulation)
        vol_ma = volume.rolling(window, min_periods=window).mean()
        rel_vol = volume / (vol_ma + eps)

        # weight: rel_vol if > 1 else 1
        weight = np.where(rel_vol > 1, rel_vol, 1.0)
        weight = pd.Series(weight, index=group.index)

        # weighted intraday return
        weighted_ret = weight * intraday_ret

        # rolling averages
        roll_mean_wr = weighted_ret.rolling(window, min_periods=window).mean()

        # 10-day std of intraday returns (population std, ddof=0)
        roll_std = intraday_ret.rolling(window, min_periods=window).std(ddof=0)

        factor = roll_mean_wr / (roll_std + eps)
        return factor

    factor_series = df.groupby(level='instrument', group_keys=False).apply(calc_factor)
    factor_series.name = 'intraday_momentum_vol_conditioned_vol_norm_10d'
    result = factor_series.to_frame()
    result = result.dropna(subset=['intraday_momentum_vol_conditioned_vol_norm_10d'])
    result.to_hdf(output_path, key='data', mode='w')
    return result


if __name__ == '__main__':
    result = calculate_intraday_momentum_vol_conditioned_vol_norm_10d()
    print(result.head())
    print(result.shape)

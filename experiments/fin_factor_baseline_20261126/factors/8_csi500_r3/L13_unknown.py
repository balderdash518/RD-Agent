"""run 8_csi500_r3 loop 13 (accepted)
factor: unknown
"""
import pandas as pd
import numpy as np

def calculate_intraday_momentum_residual_vol_norm_10d(daily_pv_path='daily_pv.h5', output_path='result.h5'):
    df = pd.read_hdf(daily_pv_path, key='data')
    df = df[['$open', '$close']].copy()
    df = df.sort_index()

    window = 10
    eps = 1e-8

    def calc_factor(group):
        open_ = group['$open']
        close_ = group['$close']
        intraday_ret = close_ / open_ - 1.0
        prev_close = close_.shift(1)
        gap = open_ / prev_close - 1.0

        # Rolling beta over window: cov(gap, intraday_ret) / var(gap)
        # Using rolling sums to avoid extra NaN propagation
        gap_mean = gap.rolling(window, min_periods=window).mean()
        ir_mean = intraday_ret.rolling(window, min_periods=window).mean()
        cov = (gap * intraday_ret).rolling(window, min_periods=window).mean() - gap_mean * ir_mean
        var_gap = (gap * gap).rolling(window, min_periods=window).mean() - gap_mean * gap_mean
        # beta uses sum of squared deviations + eps in denominator; var_gap = sum/window
        # So denominator = window * var_gap + eps. To keep epsilon scale consistent,
        # use (var_gap + eps/window) in denominator after multiplying by window:
        # Actually cov (mean) / (var_gap (mean) + eps) would have eps scaled differently.
        # The formulation uses sum: cov_sum / (var_sum + eps) = (window*cov)/(window*var_gap + eps)
        # = cov / (var_gap + eps/window). So use eps/window.
        beta = cov / (var_gap + eps / window)

        residual = intraday_ret - beta * gap

        res_mean = residual.rolling(window, min_periods=window).mean()
        res_var = (residual * residual).rolling(window, min_periods=window).mean() - res_mean * res_mean
        res_std = np.sqrt(res_var.clip(lower=0))

        # factor = mean_i( residual_{t-i+1} / (sigma_t + eps) ) = res_mean / (res_std + eps)
        factor = res_mean / (res_std + eps)
        return factor

    factor_series = df.groupby(level='instrument', group_keys=False).apply(calc_factor)
    factor_series.name = 'intraday_momentum_residual_vol_norm_10d'
    result = factor_series.to_frame()
    result = result.dropna(subset=['intraday_momentum_residual_vol_norm_10d'])
    result.to_hdf(output_path, key='data', mode='w')
    return result

if __name__ == '__main__':
    result = calculate_intraday_momentum_residual_vol_norm_10d()
    print(result.head())
    print(result.shape)

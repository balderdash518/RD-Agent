"""run 2_csi500_r1 loop 31 (accepted)
factor: ResidRev5_FixedCoef_CSRank
description: [Residual Reversal Factor] Negative cross-sectional rank of the 5-day return residual orthogonal to its fixed-coefficient cross-sectional regression prediction. The regression coefficients are estimated once on data from 2016-01-01 to 2019-12-31 (strictly before the 2021 test period) by pooled cross-sectional OLS of the 5-day forward return on a small set of lagged price/volume characteristics. For any day t, the fitted 5-day return is computed as X_t^T beta_hat (using only information available at the end of day t), and the residual e_t = R5_t - X_t^T beta_hat is taken negative and cross-sectionally ranked to produce a point-in-time-safe, scale-free reversal signal that isolates stock-specific overreaction.
formulation: \text{Step 1 (fixed estimation, done once): } \hat{\beta} = \arg\min_{\beta} \sum_{d \in [2016\text{-}01\text{-}01,\, 2019\text{-}12\text{-}31]} \sum_i \left( R^{(5)}_{i,d} - X_{i,d-5}^\top \beta \right)^2, \quad \text{where } R^{(5)}_{i,d} = \frac{close_{i,d}}{close_{i,d-5}} - 1 \text{ and } X_{i,d-5} = \left[ON_{i,d-5},\, ID_{i,d-5},\, R20_{i,d-5},\, \Delta\log V_{i,d-5},\, HL_{i,d-5},\, \text{VWAPRatio10}_{i,d-5}\right]. \text{Step 2 (daily OOS application, } t > 2019\text{-}12\text{-}31\text{): } \hat{R}^{(5)}_{i,t} = X_{i,t-5}^\top \hat{\beta}, \quad e_{i,t} = R^{(5)}_{i,t} - \hat{R}^{(5)}_{i,t}, \quad \text{Factor}_{i,t} = -\left( \frac{\mathrm{rank}_{\text{cross-section}}(e_{i,t}) - 0.5}{N_t} \cdot 2 - 1 \right)
"""
import pandas as pd
import numpy as np

def calculate_ResidRev5_FixedCoef_CSRank():
    df = pd.read_hdf("daily_pv.h5", key="data")
    df = df[['$open', '$close', '$high', '$low', '$volume']].copy()
    df = df.sort_index()

    open_s = df['$open']
    close_s = df['$close']
    high_s = df['$high']
    low_s = df['$low']
    vol_s = df['$volume']

    grp_close = close_s.groupby(level='instrument')
    prev_close = grp_close.shift(1)

    # ON = open/prev_close - 1
    ON = open_s / prev_close - 1.0

    # ID = close/open - 1
    ID = close_s / open_s - 1.0

    # R20 = 20-day cumulative return: close_t/close_{t-20} - 1
    close_20ago = grp_close.shift(20)
    R20 = close_s / close_20ago - 1.0

    # dlogV = log(vol+1) - log(prev_vol+1)
    log_vol = np.log(vol_s + 1.0)
    prev_log_vol = log_vol.groupby(level='instrument').shift(1)
    dlogV = log_vol - prev_log_vol

    # HL = (high - low) / close
    HL = (high_s - low_s) / close_s

    # VWAPRatio10 = close / VWAP10 - 1
    # VWAP10 = sum(close*vol over last 10 days) / (sum(vol over last 10 days) + eps)
    eps = 1e-8
    pv = close_s * vol_s
    sum_pv = pv.groupby(level='instrument').transform(lambda x: x.rolling(10, min_periods=10).sum())
    sum_v = vol_s.groupby(level='instrument').transform(lambda x: x.rolling(10, min_periods=10).sum())
    vwap10 = sum_pv / (sum_v + eps)
    vwap_ratio = close_s / vwap10 - 1.0

    # R5 = close_t / close_{t-5} - 1
    close_5ago = grp_close.shift(5)
    R5 = close_s / close_5ago - 1.0

    # Build feature DataFrame (X_t)
    feat = pd.DataFrame({
        'ON': ON,
        'ID': ID,
        'R20': R20,
        'dlogV': dlogV,
        'HL': HL,
        'VWAPRatio10': vwap_ratio,
    }, index=df.index)

    feature_cols = ['ON', 'ID', 'R20', 'dlogV', 'HL', 'VWAPRatio10']

    # For estimation: pairs (X_{d-5}, R5_d). At feature date s = d-5, target = R5 at s+5 = d.
    # R5_lead5 at t = R5 at t+5 = close_{t+5}/close_t - 1, which is the forward 5-day return ending at t+5.
    grp_R5 = R5.groupby(level='instrument')
    R5_lead5 = grp_R5.shift(-5)  # R5 at t+5 aligned to t (i.e., target R5_d where d = t+5)

    est_df = feat.copy()
    est_df['target'] = R5_lead5

    # Estimation: target date d ∈ [2016-01-01, 2019-12-31], i.e., feature date t = d-5.
    # We need feature date t such that t+5 ∈ [2016-01-01, 2019-12-31].
    # Since target is R5_lead5 at t which equals R5 at t+5, filter target date d = t+5.
    # We'll create a target-date column for masking.
    dates = pd.Series(df.index.get_level_values('datetime'), index=df.index)
    target_dates = dates.groupby(level='instrument').shift(-5)
    est_df['target_date'] = target_dates

    est_mask = (est_df['target_date'] >= '2016-01-01') & \
               (est_df['target_date'] <= '2019-12-31')
    est_sub = est_df[est_mask].dropna(subset=feature_cols + ['target'])

    X_est = est_sub[feature_cols].values
    y_est = est_sub['target'].values

    # OLS with intercept
    if len(y_est) == 0:
        beta = np.zeros(len(feature_cols) + 1)
    else:
        X_est_int = np.column_stack([np.ones(len(X_est)), X_est])
        beta, _, _, _ = np.linalg.lstsq(X_est_int, y_est, rcond=None)

    # Daily application: for each t, predict R5_hat_t using X_{t-5}.
    # Lag features by 5 rows within each instrument.
    feat_lag5 = feat.groupby(level='instrument').shift(5)

    X_lag = feat_lag5[feature_cols].values
    X_lag_int = np.column_stack([np.ones(len(X_lag)), X_lag])
    pred = X_lag_int @ beta

    # Residual e_t = R5_t - X_{t-5}^T beta
    e = R5.values - pred
    e_series = pd.Series(e, index=df.index)

    # Factor = negative cross-sectional rank of e
    def cs_rank_neg(s):
        valid = s.dropna()
        n = len(valid)
        if n == 0:
            return pd.Series(np.nan, index=s.index)
        ranks = valid.rank(method='average', ascending=True)
        ranked = (ranks - 0.5) / n * 2.0 - 1.0
        return -ranked

    factor = e_series.groupby(level='datetime').apply(cs_rank_neg)
    factor = factor.reset_index(level=0, drop=True)
    factor.name = 'ResidRev5_FixedCoef_CSRank'

    result = factor.dropna().to_frame('ResidRev5_FixedCoef_CSRank')
    result.index.names = ['datetime', 'instrument']

    result.to_hdf('result.h5', key='data', mode='w')

    return result

if __name__ == '__main__':
    result = calculate_ResidRev5_FixedCoef_CSRank()
    print(result)

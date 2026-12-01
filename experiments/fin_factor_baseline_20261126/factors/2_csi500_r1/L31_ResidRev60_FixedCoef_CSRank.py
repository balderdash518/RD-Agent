"""run 2_csi500_r1 loop 31 (accepted)
factor: ResidRev60_FixedCoef_CSRank
description: [Residual Reversal Factor] Negative cross-sectional rank of the 60-day return residual orthogonal to its fixed-coefficient cross-sectional regression prediction. The regression coefficients are estimated once on data from 2016-01-01 to 2019-12-31 (strictly pre-test) by pooled cross-sectional OLS of the 60-day forward return on a small set of lagged price/volume characteristics. For any day t, the fitted 60-day return is computed as X_t^T beta_hat (using only information available at the close of day t), and the residual e_t = R60_t - X_t^T beta_hat is taken negative and cross-sectionally ranked. This provides a slower idiosyncratic mean-reversion signal that complements the 5-day version without re-estimating coefficients out-of-sample.
formulation: \text{Step 1 (fixed estimation, done once): } \hat{\beta} = \arg\min_{\beta} \sum_{d \in [2016\text{-}01\text{-}01,\, 2019\text{-}12\text{-}31]} \sum_i \left( R^{(60)}_{i,d} - X_{i,d-60}^\top \beta \right)^2, \quad \text{where } R^{(60)}_{i,d} = \frac{close_{i,d}}{close_{i,d-60}} - 1 \text{ and } X_{i,d-60} = \left[ON_{i,d-60},\, ID_{i,d-60},\, R120_{i,d-60},\, \Delta\log V_{i,d-60},\, HL_{i,d-60},\, \text{VWAPRatio20}_{i,d-60}\right]. \text{Step 2 (daily OOS application, } t > 2019\text{-}12\text{-}31\text{): } \hat{R}^{(60)}_{i,t} = X_{i,t-60}^\top \hat{\beta}, \quad e_{i,t} = R^{(60)}_{i,t} - \hat{R}^{(60)}_{i,t}, \quad \text{Factor}_{i,t} = -\left( \frac{\mathrm{rank}_{\text{cross-section}}(e_{i,t}) - 0.5}{N_t} \cdot 2 - 1 \right)
"""
import pandas as pd
import numpy as np

def calculate_ResidRev60_FixedCoef_CSRank():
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

    # R120 = 120-day cumulative return: close_t/close_{t-120} - 1
    close_120ago = grp_close.shift(120)
    R120 = close_s / close_120ago - 1.0

    # dlogV = log(vol+1) - log(prev_vol+1)
    log_vol = np.log(vol_s + 1.0)
    prev_log_vol = log_vol.groupby(level='instrument').shift(1)
    dlogV = log_vol - prev_log_vol

    # HL = (high - low) / close
    HL = (high_s - low_s) / close_s

    # VWAPRatio20 = close / VWAP20 - 1
    eps = 1e-8
    pv = close_s * vol_s
    sum_pv = pv.groupby(level='instrument').transform(lambda x: x.rolling(20, min_periods=20).sum())
    sum_v = vol_s.groupby(level='instrument').transform(lambda x: x.rolling(20, min_periods=20).sum())
    vwap20 = sum_pv / (sum_v + eps)
    vwap_ratio = close_s / vwap20 - 1.0

    # R60 = close_t / close_{t-60} - 1
    close_60ago = grp_close.shift(60)
    R60 = close_s / close_60ago - 1.0

    # Build feature DataFrame (X_t)
    feat = pd.DataFrame({
        'ON': ON,
        'ID': ID,
        'R120': R120,
        'dlogV': dlogV,
        'HL': HL,
        'VWAPRatio20': vwap_ratio,
    }, index=df.index)

    feature_cols = ['ON', 'ID', 'R120', 'dlogV', 'HL', 'VWAPRatio20']

    # For estimation: pairs (X_{d-60}, R60_d). At feature date s = d-60, target = R60 at s+60 = d.
    grp_R60 = R60.groupby(level='instrument')
    R60_lead60 = grp_R60.shift(-60)  # R60 at t+60 aligned to t

    est_df = feat.copy()
    est_df['target'] = R60_lead60

    dates = pd.Series(df.index.get_level_values('datetime'), index=df.index)
    target_dates = dates.groupby(level='instrument').shift(-60)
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

    # Daily application: for each t, predict R60_hat_t using X_{t-60}.
    feat_lag60 = feat.groupby(level='instrument').shift(60)

    X_lag = feat_lag60[feature_cols].values
    X_lag_int = np.column_stack([np.ones(len(X_lag)), X_lag])
    pred = X_lag_int @ beta

    # Residual e_t = R60_t - X_{t-60}^T beta
    e = R60.values - pred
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
    factor.name = 'ResidRev60_FixedCoef_CSRank'

    result = factor.dropna().to_frame('ResidRev60_FixedCoef_CSRank')
    result.index.names = ['datetime', 'instrument']

    result.to_hdf('result.h5', key='data', mode='w')

    return result

if __name__ == '__main__':
    result = calculate_ResidRev60_FixedCoef_CSRank()
    print(result)

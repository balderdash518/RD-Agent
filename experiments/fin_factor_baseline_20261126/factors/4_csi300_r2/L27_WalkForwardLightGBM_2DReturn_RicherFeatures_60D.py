"""run 4_csi300_r2 loop 27 (accepted)
factor: WalkForwardLightGBM_2DReturn_RicherFeatures_60D
description: [Machine Learning based Factor] A walk-forward LightGBM prediction of the 2-day forward close-to-close return, trained strictly on past data using a richer feature set that includes cross-sectional rank features and 60-day market-relative reversal signals. The prediction is generated out-of-fold via an expanding-window walk-forward scheme with retraining every 20 trading days, ensuring no look-ahead. The single static output column encodes nonlinear threshold and interaction effects across the enriched feature set, designed to directly target the 2-day forward return label and raise cross-sectional IC above the linear reversal composite SOTA while maintaining low turnover through periodic retraining.
formulation: \hat{y}_{i,t} = f_{\theta_{t-1}}(\mathbf{x}_{i,t-1}), \quad \mathbf{x}_{i,s} = \left[ \text{CSRank}\left(r^{(1)}_s\right), \text{CSRank}\left(r^{(5)}_s\right), \text{CSRank}\left(r^{(20)}_s\right), \text{CSRank}\left(\sigma^{(5)}_s\right), \text{CSRank}\left(\sigma^{(20)}_s\right), \text{CSRank}\left(\text{CLV}^{(5)}_s\right), \text{CSRank}\left(\text{VR}^{(5)}_s\right), \text{CSRank}\left(\text{OvernightGap}^{(5)}_s\right), \text{MRR}^{(20,60)}_s, \text{VC-MRR}^{(5,20)}_s, r^{(1)}_s, r^{(5)}_s, r^{(20)}_s, \sigma^{(5)}_s, \text{CLV}^{(5)}_s, \text{VR}^{(5)}_s, \text{Turnover}^{(20)}_s \right],\\ \theta_{t-1} = \arg\min_{\theta} \sum_{s \le t-1} \ell\left(y_{s}, f_{\theta}(\mathbf{x}_{s-1})\right), \quad y_s = \frac{$close_{s+2}}{$close_s} - 1,\\ \ell = \text{MSE}, \quad \text{retrain every } 20 \text{ trading days},\\ \text{MRR}^{(20,60)}_s = -\frac{r^{(20)}_s - r^{(20)}_{m,s}}{\sigma_{60}\left(r^{(20)} - r^{(20)}_m\right)_s + \epsilon}, \quad \text{VC-MRR}^{(5,20)}_s = -\sum_{k=0}^{4} \left(r_{s-k} - r_{m,s-k}\right) \cdot \frac{V_{s-k}}{\text{SMA}_{20}(V)_{s-k} + \epsilon}
"""
import pandas as pd
import numpy as np
import lightgbm as lgb

def calculate_WalkForwardLightGBM_2DReturn_RicherFeatures_60D():
    df = pd.read_hdf("daily_pv.h5", key="data")
    df = df.sort_index()
    df = df[~df.index.duplicated(keep="first")]

    eps = 1e-8

    close = df["$close"]
    open_ = df["$open"]
    high = df["$high"]
    low = df["$low"]
    volume = df["$volume"]

    def roll_mean(series, window):
        return series.groupby(level="instrument").rolling(window=window, min_periods=window).mean().reset_index(level=0, drop=True).sort_index()

    def roll_std(series, window):
        return series.groupby(level="instrument").rolling(window=window, min_periods=window).std().reset_index(level=0, drop=True).sort_index()

    def roll_sum(series, window):
        return series.groupby(level="instrument").rolling(window=window, min_periods=window).sum().reset_index(level=0, drop=True).sort_index()

    # Daily return per instrument
    ret1 = close / close.groupby(level="instrument").shift(1) - 1

    feats = {}

    # Momentum r^(k)
    for k in [1, 5, 20]:
        prev = close.groupby(level="instrument").shift(k)
        feats[f"r_{k}"] = close / prev - 1

    # Rolling std of daily returns
    for k in [5, 20]:
        feats[f"sigma_{k}"] = roll_std(ret1, k)

    # CLV 5-day average
    clv = (close - low) / (high - low + eps)
    feats["CLV_5"] = roll_mean(clv, 5)

    # Volume ratio 5
    vol_sma5 = roll_mean(volume, 5)
    feats["VR_5"] = volume / (vol_sma5 + eps)

    # Overnight gap 5
    prev_close = close.groupby(level="instrument").shift(1)
    log_gap = np.log((open_ / (prev_close + eps)) + eps)
    feats["OvernightGap_5"] = roll_sum(log_gap, 5)

    # Turnover 20
    dollar_vol = close * volume
    feats["Turnover_20"] = roll_mean(dollar_vol, 20)

    feat_df = pd.DataFrame(feats, index=df.index)
    feat_df = feat_df.replace([np.inf, -np.inf], np.nan)

    # Compute market daily return (equal-weighted across instruments per day)
    daily_ret_df = pd.DataFrame({"ret": ret1}, index=df.index)
    mkt_daily_ret = daily_ret_df.groupby(level="datetime")["ret"].mean()

    # Market 20-day cumulative return per day
    mkt_close_proxy = (1 + mkt_daily_ret).cumprod()
    mkt_r20 = mkt_close_proxy / mkt_close_proxy.shift(20) - 1

    # Broadcast market r20 to each row
    mkt_r20_row = mkt_r20.reindex(df.index.get_level_values("datetime")).values

    # MRR^(20,60): negative of (stock r20 - market r20) / rolling std of (r20 - market r20) over 60 days
    stock_r20 = feats["r_20"]
    excess_r20 = stock_r20.values - mkt_r20_row
    excess_r20_s = pd.Series(excess_r20, index=df.index)
    vol_excess60 = roll_std(excess_r20_s, 60)
    feats["MRR_20_60"] = -(excess_r20_s / (vol_excess60 + eps))

    # VC-MRR^(5,20): -sum_{k=0}^{4} (r_{s-k} - r_{m,s-k}) * V_{s-k}/SMA20(V)_{s-k}
    # daily excess return on each day
    mkt_daily_ret_row = mkt_daily_ret.reindex(df.index.get_level_values("datetime")).values
    daily_excess = pd.Series(ret1.values - mkt_daily_ret_row, index=df.index)

    # Volume ratio (daily): V / SMA20(V)
    vol_sma20 = roll_mean(volume, 20)
    vol_ratio_daily = volume / (vol_sma20 + eps)

    mrr_daily = daily_excess * vol_ratio_daily
    # 5-day rolling sum of mrr_daily (k=0..4)
    feats["VC_MRR_5_20"] = -roll_sum(mrr_daily, 5)

    # --- Cross-sectional rank features ---
    cs_rank_inputs = {
        "CSRank_r_1": feats["r_1"],
        "CSRank_r_5": feats["r_5"],
        "CSRank_r_20": feats["r_20"],
        "CSRank_sigma_5": feats["sigma_5"],
        "CSRank_sigma_20": feats["sigma_20"],
        "CSRank_CLV_5": feats["CLV_5"],
        "CSRank_VR_5": feats["VR_5"],
        "CSRank_OvernightGap_5": feats["OvernightGap_5"],
    }
    for name, series in cs_rank_inputs.items():
        feats[name] = series.groupby(level="datetime").rank(pct=True, method="average")

    feat_df = pd.DataFrame(feats, index=df.index)
    feat_df = feat_df.replace([np.inf, -np.inf], np.nan)

    # Shift features by 1 day: prediction at day t uses features from day t-1
    feat_df = feat_df.groupby(level="instrument").shift(1)

    # Label: 2-day forward return close_{s+2}/close_s - 1 (per instrument)
    fwd_close = close.groupby(level="instrument").shift(-2)
    label = fwd_close / close - 1

    combined = feat_df.copy()
    combined["label"] = label

    feature_cols = list(feat_df.columns)

    # Walk-forward expanding-window retraining
    dates = df.index.get_level_values("datetime").unique().sort_values()
    n_dates = len(dates)
    min_train_days = 60
    window_step = 20

    predictions = pd.Series(index=df.index, dtype=np.float64)

    lgb_params = {
        "objective": "regression",
        "metric": "mse",
        "num_leaves": 64,
        "max_depth": 8,
        "learning_rate": 0.01,
        "subsample": 0.8789,
        "subsample_freq": 1,
        "colsample_bytree": 1.0,
        "lambda_l1": 205.7,
        "lambda_l2": 580.98,
        "verbosity": -1,
        "num_threads": 4,
        "seed": 42,
    }

    for t_idx in range(min_train_days, n_dates, window_step):
        # Training rows must have label not extending beyond day t-1: s+2 <= t-1 => s <= t-3
        train_end_idx = max(0, t_idx - 3)
        train_dates = dates[:train_end_idx + 1]
        pred_dates = dates[t_idx:t_idx + window_step]

        if len(train_dates) < min_train_days or len(pred_dates) == 0:
            continue

        train_mask = combined.index.get_level_values("datetime").isin(train_dates)
        train_df = combined.loc[train_mask]
        train_df = train_df.dropna(subset=feature_cols + ["label"])

        if len(train_df) < 100:
            continue

        train_dates_sorted = sorted(train_df.index.get_level_values("datetime").unique())
        n_val = max(1, int(len(train_dates_sorted) * 0.1))
        val_dates = set(train_dates_sorted[-n_val:])
        fit_dates = set(train_dates_sorted[:-n_val])
        if len(fit_dates) == 0:
            fit_dates = set(train_dates_sorted)
            val_dates = set()

        fit_mask = train_df.index.get_level_values("datetime").isin(fit_dates)
        val_mask = train_df.index.get_level_values("datetime").isin(val_dates)

        X_fit = train_df.loc[fit_mask, feature_cols].values
        y_fit = train_df.loc[fit_mask, "label"].values
        X_val = train_df.loc[val_mask, feature_cols].values
        y_val = train_df.loc[val_mask, "label"].values

        model = lgb.LGBMRegressor(**lgb_params, n_estimators=2000)
        if len(X_val) > 0:
            model.fit(
                X_fit, y_fit,
                eval_set=[(X_val, y_val)],
                callbacks=[lgb.early_stopping(stopping_rounds=50, verbose=False)],
            )
        else:
            model.fit(X_fit, y_fit)

        pred_mask = combined.index.get_level_values("datetime").isin(pred_dates)
        pred_df = combined.loc[pred_mask]
        if len(pred_df) == 0:
            continue

        pred_features = pred_df[feature_cols]
        valid_feat_mask = pred_features.notna().all(axis=1)
        pred_df_valid = pred_df.loc[valid_feat_mask]

        if len(pred_df_valid) == 0:
            continue

        X_pred = pred_df_valid[feature_cols].values
        y_pred = model.predict(X_pred)
        predictions.loc[pred_df_valid.index] = y_pred

    factor = predictions.copy()
    factor.name = "WalkForwardLightGBM_2DReturn_RicherFeatures_60D"
    result = factor.to_frame()
    result = result.dropna(subset=["WalkForwardLightGBM_2DReturn_RicherFeatures_60D"])
    result = result[~result.index.duplicated(keep="first")]

    result.to_hdf("result.h5", key="data", mode="w")
    print(result.head())
    print(result.info())
    return result

if __name__ == "__main__":
    calculate_WalkForwardLightGBM_2DReturn_RicherFeatures_60D()

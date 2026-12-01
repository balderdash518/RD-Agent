"""run 6_csi1000_r2 loop 29 (accepted)
factor: cs_rank_contemporaneous_residual_1d
description: [Cross-Sectional Rank / Contemporaneous Market-Model Residual Factor] Daily cross-sectional percentile rank (in [0,1]) of the most recent day's residual from a 20-day rolling market-model regression of each stock's daily return on the equal-weighted market return. It captures today's idiosyncratic price move orthogonal to the market, rank-transformed to be bounded, outlier-insensitive, and cross-sectionally comparable. Static 20-day estimation window; no lookahead.
formulation: r_{i,t} = \frac{\$close_{i,t}}{\$close_{i,t-1}} - 1, \quad r^{mkt}_t = \frac{1}{N_t}\sum_{j=1}^{N_t} r_{j,t}, \quad \beta_{i,t} = \frac{\sum_{k=0}^{19} (r_{i,t-k} - \bar{r}_{i,t})(r^{mkt}_{t-k} - \bar{r}^{mkt}_t)}{\sum_{k=0}^{19} (r^{mkt}_{t-k} - \bar{r}^{mkt}_t)^2 + \epsilon}, \quad \alpha_{i,t} = \bar{r}_{i,t} - \beta_{i,t}\bar{r}^{mkt}_t, \quad \varepsilon_{i,t} = r_{i,t} - \alpha_{i,t} - \beta_{i,t} r^{mkt}_t, \quad F_{i,t} = \operatorname{rank}_{\text{cross-section}}(\varepsilon_{i,t}) \in [0,1]
"""
import pandas as pd
import numpy as np

def calculate_cs_rank_contemporaneous_residual_1d(daily_pv_path='daily_pv.h5', output_path='result.h5'):
    df = pd.read_hdf(daily_pv_path, key='data')
    df = df.sort_index()

    close = df['$close'].astype('float64')

    # Compute daily close-to-close return per instrument
    inst_close = close.groupby(level='instrument')
    r = inst_close.pct_change()
    r = r.replace([np.inf, -np.inf], np.nan)

    # Build a DataFrame with datetime and instrument index and return column
    ret_df = r.to_frame(name='ret')

    # Equal-weighted market return per day: mean of valid returns across instruments
    mkt_ret = ret_df.groupby(level='datetime')['ret'].mean()
    mkt_ret.name = 'mkt'

    # Merge market return back onto each row
    ret_df = ret_df.join(mkt_ret, how='left')

    # For each instrument, compute rolling 20-day regression of ret on mkt
    # We need rolling sums of products and rolling means
    def compute_residuals(group):
        # group is a DataFrame indexed by datetime with columns 'ret' and 'mkt'
        # Sort by datetime (should be sorted already, but ensure)
        g = group.sort_index()
        ret = g['ret']
        mkt = g['mkt']
        window = 20
        min_periods = 20

        # Rolling means
        mean_ret = ret.rolling(window=window, min_periods=min_periods).mean()
        mean_mkt = mkt.rolling(window=window, min_periods=min_periods).mean()

        # Rolling covariance and variance
        # Using pandas rolling cov/var with aligned series
        # For each t, cov = mean of (ret - mean_ret)*(mkt - mean_mkt) over window
        # Easier: use rolling cov and var
        cov = ret.rolling(window=window, min_periods=min_periods).cov(mkt)
        var_mkt = mkt.rolling(window=window, min_periods=min_periods).var()

        beta = cov / (var_mkt + 1e-8)
        alpha = mean_ret - beta * mean_mkt

        # Contemporaneous residual for day t
        resid = ret - alpha - beta * mkt
        return resid

    resid = ret_df.groupby(level='instrument').apply(compute_residuals)
    # The result from groupby.apply has a MultiIndex (instrument, datetime); we need to reorder
    # to (datetime, instrument)
    resid = resid.reset_index(level=0, drop=True)  # drop instrument level, keep datetime
    resid.name = 'resid'

    # Now resid is a Series indexed by datetime and instrument (from original index)
    # Actually after groupby apply, the index may be (instrument, original_index)
    # Let's reconstruct properly:
    # The above is tricky. Instead, let's compute per instrument and concatenate.

    # Recompute in a cleaner way:
    # Build a DataFrame with columns ret, mkt, datetime, instrument
    ret_df_clean = ret_df.copy()
    ret_df_clean = ret_df_clean.reset_index()
    # Now columns: datetime, instrument, ret, mkt

    resid_list = []
    for inst, group in ret_df_clean.groupby('instrument'):
        group = group.sort_values('datetime').set_index('datetime')
        ret = group['ret']
        mkt = group['mkt']
        window = 20
        min_periods = 20
        mean_ret = ret.rolling(window=window, min_periods=min_periods).mean()
        mean_mkt = mkt.rolling(window=window, min_periods=min_periods).mean()
        cov = ret.rolling(window=window, min_periods=min_periods).cov(mkt)
        var_mkt = mkt.rolling(window=window, min_periods=min_periods).var()
        beta = cov / (var_mkt + 1e-8)
        alpha = mean_ret - beta * mean_mkt
        resid_series = ret - alpha - beta * mkt
        resid_series.name = 'resid'
        resid_series = resid_series.reset_index()
        resid_series['instrument'] = inst
        resid_list.append(resid_series)

    resid_df = pd.concat(resid_list, ignore_index=True)

    # Set index to (datetime, instrument)
    resid_df = resid_df.set_index(['datetime', 'instrument'])['resid']

    # Now resid_df is a Series with MultiIndex (datetime, instrument)
    # Cross-sectional rank per day
    # We want percentile rank in [0,1] across instruments for each datetime
    def rank_cs(x):
        # x is a Series of residuals for a single day
        # percentile rank: (rank - 1) / (n - 1) gives [0,1] with min=0, max=1
        # But if n=1, division by zero. Use rank(method='average') and then normalize.
        n = x.notna().sum()
        if n <= 1:
            return pd.Series(np.nan, index=x.index)
        ranks = x.rank(method='average', na_option='keep')
        # Map to [0,1]: (rank - 1) / (n - 1)
        # But ranks for NaN remain NaN after rank with na_option='keep'
        result = (ranks - 1) / (n - 1)
        return result

    factor_series = resid_df.groupby(level='datetime').apply(rank_cs)
    # groupby apply may return a Series with index (datetime, instrument) or (datetime, original_index)
    # Let's check: resid_df has MultiIndex (datetime, instrument). groupby(level='datetime') gives groups with index (datetime, instrument).
    # apply returns a Series indexed by the original index (datetime, instrument) if the function returns a Series with same index.
    # But since we return a Series with same index, it should be fine.
    # However, groupby.apply may add an extra level. Let's reset properly:
    factor_series = factor_series.reset_index(level=0, drop=True) if isinstance(factor_series.index, pd.MultiIndex) and factor_series.index.nlevels > 2 else factor_series
    # The above is hacky. Better to use transform:

    # Alternative: use transform
    # factor_series = resid_df.groupby(level='datetime').transform(rank_cs)

    # Let's just use transform which preserves the original index
    factor_series = resid_df.groupby(level='datetime').transform(rank_cs)
    factor_series.name = 'cs_rank_contemporaneous_residual_1d'

    result = factor_series.to_frame()
    result = result.dropna()
    result.to_hdf(output_path, key='data', mode='w')
    return result

if __name__ == '__main__':
    result = calculate_cs_rank_contemporaneous_residual_1d()
    print(result)
    print(result.info())
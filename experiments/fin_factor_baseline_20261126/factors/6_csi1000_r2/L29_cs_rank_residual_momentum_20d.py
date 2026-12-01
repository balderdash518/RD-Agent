"""run 6_csi1000_r2 loop 29 (accepted)
factor: cs_rank_residual_momentum_20d
description: [Cross-Sectional Rank / Market-Model Residual Momentum Factor] Daily cross-sectional percentile rank (in [0,1]) of the 20-day cumulative residual return from a rolling market-model regression of each stock's daily return on the equal-weighted market return. The residual isolates idiosyncratic, market-neutral momentum; the cross-sectional rank bounds heavy tails and isolates persistent stock-specific ordering, making it directly suitable for a rank-based prediction model. Static 20-day rolling window; no lookahead.
formulation: r_{i,t} = \frac{\$close_{i,t}}{\$close_{i,t-1}} - 1, \quad r^{mkt}_t = \frac{1}{N_t}\sum_{j=1}^{N_t} r_{j,t}, \quad \beta_{i,t} = \frac{\sum_{k=0}^{19} (r_{i,t-k} - \bar{r}_{i,t})(r^{mkt}_{t-k} - \bar{r}^{mkt}_t)}{\sum_{k=0}^{19} (r^{mkt}_{t-k} - \bar{r}^{mkt}_t)^2 + \epsilon}, \quad \alpha_{i,t} = \bar{r}_{i,t} - \beta_{i,t}\bar{r}^{mkt}_t, \quad \varepsilon_{i,t} = r_{i,t} - \alpha_{i,t} - \beta_{i,t} r^{mkt}_t, \quad RM_{i,t} = \sum_{k=0}^{19} \varepsilon_{i,t-k}, \quad F_{i,t} = \operatorname{rank}_{\text{cross-section}}(RM_{i,t}) \in [0,1]
"""
import pandas as pd
import numpy as np

def calculate_cs_rank_residual_momentum_20d(daily_pv_path='daily_pv.h5', output_path='result.h5'):
    df = pd.read_hdf(daily_pv_path, key='data')
    df = df.sort_index()

    close = df['$close'].astype('float64')

    # daily close-to-close return per instrument
    r = close.groupby(level='instrument').pct_change()
    r = r.replace([np.inf, -np.inf], np.nan)

    # equal-weighted cross-sectional market return per day
    mkt = r.groupby(level='datetime').transform('mean')

    r_df = r.to_frame('r')
    r_df['mkt'] = mkt

    window = 20
    eps = 1e-8

    # per-instrument rolling regression beta over trailing 20 days
    def rolling_stats(g):
        r_s = g['r']
        m_s = g['mkt']
        cov = r_s.rolling(window=window, min_periods=window).cov(m_s)
        var = m_s.rolling(window=window, min_periods=window).var()
        beta = cov / (var + eps)
        r_mean = r_s.rolling(window=window, min_periods=window).mean()
        m_mean = m_s.rolling(window=window, min_periods=window).mean()
        alpha = r_mean - beta * m_mean
        resid = r_s - alpha - beta * m_s
        return pd.DataFrame({'resid': resid}, index=g.index)

    resid_frames = []
    for inst, g in r_df.groupby(level='instrument'):
        g_dropped = g.reset_index(level='instrument', drop=True)
        stats = rolling_stats(g_dropped)
        stats.index = g.index
        resid_frames.append(stats)

    resid = pd.concat(resid_frames).sort_index()
    resid = resid['resid'].replace([np.inf, -np.inf], np.nan)

    # 20-day cumulative residual return per instrument
    rm = resid.groupby(level='instrument').transform(
        lambda s: s.rolling(window=window, min_periods=window).sum()
    )
    rm = rm.replace([np.inf, -np.inf], np.nan)

    # cross-sectional percentile rank in [0,1] per day
    def rank_pct(s):
        if s.notna().sum() == 0:
            return s
        return s.rank(pct=True, method='average')

    factor = rm.groupby(level='datetime').transform(rank_pct)
    factor = factor.replace([np.inf, -np.inf], np.nan)
    factor.name = 'cs_rank_residual_momentum_20d'

    result = factor.to_frame()
    result = result.dropna()
    result.to_hdf(output_path, key='data', mode='w')
    return result


if __name__ == '__main__':
    result = calculate_cs_rank_residual_momentum_20d()
    print(result)
    print(result.info())

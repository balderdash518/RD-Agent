"""run 3_csi1000_r1 loop 14 (accepted)
factor: Idiosyncratic_Volatility_20D
description: [Volatility Factor] 20-day realized volatility of residuals from a market-model regression, negated to capture the low-volatility anomaly. The market model regresses individual daily excess returns on the equal-weighted cross-sectional market excess return over the trailing 20 days. The idiosyncratic volatility is the sample standard deviation of the regression residuals. A higher (negated) value indicates lower idiosyncratic volatility, which is hypothesized to earn higher future returns in the csi1000 universe.
formulation: IVOL_{20D,t} = -\sqrt{\frac{1}{N-1}\sum_{i=0}^{19} \hat{\epsilon}_{t-i}^2}, \quad \hat{\epsilon}_{t-i} = R_{t-i} - \hat{\alpha}_t - \hat{\beta}_t R_{m,t-i}
"""
import pandas as pd
import numpy as np

def calculate_Idiosyncratic_Volatility_20D():
    df = pd.read_hdf('daily_pv.h5', key='data')
    df = df.reset_index()
    df = df.sort_values(['instrument', 'datetime'])

    # Compute daily returns per instrument
    df['ret'] = df.groupby('instrument')['$close'].transform(
        lambda x: x / x.shift(1) - 1.0
    )

    # Compute equal-weighted cross-sectional market return per day
    df['mkt_ret'] = df.groupby('datetime')['ret'].transform('mean')

    # For each instrument, run rolling OLS of ret on mkt_ret over trailing 20 days
    # and compute std of residuals, then negate
    def rolling_ivol(sub):
        r = sub['ret'].values
        m = sub['mkt_ret'].values
        n = len(sub)
        out = np.full(n, np.nan)
        window = 20
        for i in range(window - 1, n):
            rw = r[i - window + 1:i + 1]
            mw = m[i - window + 1:i + 1]
            if np.isnan(rw).any() or np.isnan(mw).any():
                continue
            # OLS: r = alpha + beta*m + eps
            m_mean = mw.mean()
            r_mean = rw.mean()
            m_dm = mw - m_mean
            denom = (m_dm * m_dm).sum()
            if denom == 0:
                continue
            beta = (m_dm * (rw - r_mean)).sum() / denom
            alpha = r_mean - beta * m_mean
            resid = rw - alpha - beta * mw
            # sample std with ddof=1
            ivol = np.std(resid, ddof=1)
            out[i] = -ivol
        return pd.Series(out, index=sub.index)

    df['factor'] = df.groupby('instrument', group_keys=False).apply(rolling_ivol)

    result = pd.DataFrame({
        'Idiosyncratic_Volatility_20D': df['factor'].values
    }, index=pd.MultiIndex.from_arrays([df['datetime'].values, df['instrument'].values], names=['datetime', 'instrument']))

    result = result.dropna()
    result.to_hdf('result.h5', key='data')
    print(result)

if __name__ == '__main__':
    calculate_Idiosyncratic_Volatility_20D()

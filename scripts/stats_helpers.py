"""Small, dependency-light helpers for CoInquiry analysis (pandas optional).

wilson(k, n)            95% Wilson interval in percent, matches the page's 'range' chart.
grade(scope, completeness)  A>=95, B>=85, C>=70, D below, by the LEAST complete column.
completeness(df)        {column: % non-missing} for a DataFrame, for summary.quality.columns.
standardise(rates, mix) re-weight group rates to another group's mix (counterfactual arithmetic).
"""
import math


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    m = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (round(100 * (m - h), 1), round(100 * (m + h), 1))


def grade(scope, comp):
    m = min(comp.get(c, 100) for c in scope)
    return "A" if m >= 95 else "B" if m >= 85 else "C" if m >= 70 else "D"


def completeness(df):
    return {c: round(100 * float(df[c].notna().mean()), 1) for c in df.columns}


def standardise(rates, mix):
    """rates: {group: rate in 0-1}; mix: {group: share or count}. Returns the mix-weighted rate (0-1)."""
    tot = float(sum(mix.values()))
    return sum(rates[g] * mix[g] for g in mix) / tot

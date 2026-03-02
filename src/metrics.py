from __future__ import annotations

from math import erf, sqrt


def _norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + erf(x / sqrt(2.0)))


def _norm_ppf(p: float) -> float:
    # Rational approximation (Acklam's inverse-normal method)
    a = [-3.969683028665376e01, 2.209460984245205e02, -2.759285104469687e02, 1.383577518672690e02, -3.066479806614716e01, 2.506628277459239e00]
    b = [-5.447609879822406e01, 1.615858368580409e02, -1.556989798598866e02, 6.680131188771972e01, -1.328068155288572e01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e00, -2.549732539343734e00, 4.374664141464968e00, 2.938163982698783e00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e00, 3.754408661907416e00]

    plow = 0.02425
    phigh = 1 - plow

    if p < plow:
        q = sqrt(-2 * __import__("math").log(p))
        return (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / (
            ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q) + 1
        )
    if p > phigh:
        q = sqrt(-2 * __import__("math").log(1 - p))
        return -(((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / (
            ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q) + 1
        )

    q = p - 0.5
    r = q * q
    return (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / (
        (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r) + 1
    )


def conversion_rate(conversions: int, total: int) -> float:
    return 0.0 if total <= 0 else conversions / total


def absolute_lift(control_rate: float, treatment_rate: float) -> float:
    return treatment_rate - control_rate


def relative_lift(control_rate: float, treatment_rate: float) -> float:
    if control_rate == 0:
        return 0.0
    return (treatment_rate - control_rate) / control_rate


def pooled_standard_error(control_conv: int, control_n: int, treatment_conv: int, treatment_n: int) -> float:
    total_n = control_n + treatment_n
    if min(control_n, treatment_n) <= 0 or total_n <= 0:
        return 0.0
    pooled = (control_conv + treatment_conv) / total_n
    return sqrt(pooled * (1 - pooled) * (1 / control_n + 1 / treatment_n))


def z_score(control_conv: int, control_n: int, treatment_conv: int, treatment_n: int) -> float:
    se = pooled_standard_error(control_conv, control_n, treatment_conv, treatment_n)
    if se == 0:
        return 0.0
    diff = conversion_rate(treatment_conv, treatment_n) - conversion_rate(control_conv, control_n)
    return diff / se


def two_sided_p_value(z: float) -> float:
    return float(2 * (1 - _norm_cdf(abs(z))))


def confidence_interval_diff(
    control_conv: int,
    control_n: int,
    treatment_conv: int,
    treatment_n: int,
    alpha: float = 0.05,
) -> tuple[float, float]:
    p_c = conversion_rate(control_conv, control_n)
    p_t = conversion_rate(treatment_conv, treatment_n)
    diff = p_t - p_c

    if min(control_n, treatment_n) <= 0:
        return (0.0, 0.0)

    se = sqrt((p_c * (1 - p_c) / control_n) + (p_t * (1 - p_t) / treatment_n))
    z_crit = _norm_ppf(1 - alpha / 2)
    margin = z_crit * se
    return (diff - margin, diff + margin)


def guardrail_delta(control_value: float, treatment_value: float) -> float:
    if control_value == 0:
        return 0.0
    return (treatment_value - control_value) / control_value

"""Small, dependency-free statistics helpers for the scorecard (runs in GitHub Actions without pandas).

wilson(h, n)            95% confidence interval for a hit rate
p_above(h, n, p0)       one-sided exact binomial p-value that the true rate is above p0
n_needed(p, p0)         bets needed to show rate p beats p0 (one-sided 5%, 80% power)
brier / log_loss        accuracy of probabilities (lower is better)
calibration(probs, ys)  predicted vs actual hit rate in probability buckets
"""
import math

Z95 = 1.959964
BREAK_EVEN = 110 / 210  # -110 juice: 52.38%


def wilson(h, n, z=Z95):
    if n == 0:
        return (0.0, 1.0)
    p = h / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    w = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - w), min(1.0, c + w))


def _log_binom_pmf(k, n, p):
    return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1) + k * math.log(p) + (n - k) * math.log(1 - p)


def p_above(h, n, p0):
    """P(X >= h | n, p0): small = evidence the true rate beats p0."""
    if n == 0:
        return 1.0
    return min(1.0, sum(math.exp(_log_binom_pmf(k, n, p0)) for k in range(h, n + 1)))


def n_needed(p, p0, alpha_z=1.644854, power_z=0.841621):
    """Sample size for a one-sided test of rate p vs p0 (normal approximation)."""
    if p <= p0:
        return None
    num = alpha_z * math.sqrt(p0 * (1 - p0)) + power_z * math.sqrt(p * (1 - p))
    return math.ceil((num / (p - p0)) ** 2)


def brier(probs, ys):
    return sum((p - y) ** 2 for p, y in zip(probs, ys)) / len(ys) if ys else None


def log_loss(probs, ys, eps=1e-4):
    if not ys:
        return None
    s = 0.0
    for p, y in zip(probs, ys):
        p = min(max(p, eps), 1 - eps)
        s -= y * math.log(p) + (1 - y) * math.log(1 - p)
    return s / len(ys)


def calibration(probs, ys, edges=(0.5, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 1.0001)):
    """Buckets of [lo, hi): n, mean predicted, actual hit rate and its 95% CI."""
    out = []
    for lo, hi in zip(edges[:-1], edges[1:]):
        b = [(p, y) for p, y in zip(probs, ys) if lo <= p < hi]
        if not b:
            continue
        h = sum(y for _, y in b)
        out.append(dict(bucket=f"{lo:.2f}-{min(hi, 1):.2f}", n=len(b), predicted=sum(p for p, _ in b) / len(b),
                        actual=h / len(b), ci=wilson(h, len(b))))
    return out


def mean_ci(xs, z=Z95):
    """Mean and normal-approximation 95% CI (for CLV in points)."""
    n = len(xs)
    if n == 0:
        return None, (None, None)
    m = sum(xs) / n
    if n == 1:
        return m, (None, None)
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))
    return m, (m - z * sd / math.sqrt(n), m + z * sd / math.sqrt(n))


def ml_to_prob(ml):
    ml = float(ml)
    return 100 / (ml + 100) if ml > 0 else -ml / (-ml + 100)


def no_vig(home_ml, away_ml):
    """Market home win probability with the bookmaker's margin removed."""
    ph, pa = ml_to_prob(home_ml), ml_to_prob(away_ml)
    return ph / (ph + pa)

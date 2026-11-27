"""Population Stability Index (PSI) for numeric drift detection.

PSI compares the distribution of a feature in production (``actual``) with the
distribution seen at training time (``expected``). A common rule of thumb:

* below 0.1 - no significant change
* 0.1 to 0.25 - moderate change, investigate
* above 0.25 - significant change, consider retraining

These thresholds are conventions, not guarantees; tune them per feature.
"""

import math
from collections.abc import Sequence

_EPSILON = 1e-6


def _bin_edges(values: Sequence[float], bins: int) -> list[float]:
    low, high = min(values), max(values)
    if low == high:
        return [low, high]
    step = (high - low) / bins
    return [low + step * i for i in range(bins + 1)]


def _proportions(values: Sequence[float], edges: list[float]) -> list[float]:
    counts = [0] * (len(edges) - 1)
    for value in values:
        index = len(counts) - 1
        for i in range(len(counts)):
            if value < edges[i + 1]:
                index = i
                break
        index = max(0, index)
        counts[index] += 1
    total = len(values)
    return [max(count / total, _EPSILON) for count in counts]


def population_stability_index(
    expected: Sequence[float], actual: Sequence[float], bins: int = 10
) -> float:
    """Return the PSI between two samples, using bins built from ``expected``.

    Raises:
        ValueError: If either sample is empty or ``bins`` is below 1.
    """
    if not expected or not actual:
        raise ValueError("Both samples must contain values.")
    if bins < 1:
        raise ValueError("bins must be at least 1.")

    edges = _bin_edges(expected, bins)
    expected_share = _proportions(expected, edges)
    actual_share = _proportions(actual, edges)
    pairs = zip(expected_share, actual_share, strict=True)
    return sum((a - e) * math.log(a / e) for e, a in pairs)


def drift_level(psi: float) -> str:
    """Label a PSI value as ``none``, ``moderate`` or ``significant``."""
    if psi < 0.1:
        return "none"
    if psi < 0.25:
        return "moderate"
    return "significant"

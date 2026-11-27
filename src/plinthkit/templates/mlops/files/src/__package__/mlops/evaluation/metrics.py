"""Binary classification metrics without external dependencies.

For multi-class problems or curves (ROC, precision-recall), install the ``ml``
extra and use scikit-learn; keep the same function names so callers do not change.
"""

from collections.abc import Sequence

from pydantic import BaseModel


class ClassificationMetrics(BaseModel):
    """Standard binary classification metrics."""

    accuracy: float
    precision: float
    recall: float
    f1: float
    support: int


def _safe_divide(numerator: float, denominator: float) -> float:
    return numerator / denominator if denominator else 0.0


def binary_classification_metrics(
    y_true: Sequence[int], y_pred: Sequence[int], positive: int = 1
) -> ClassificationMetrics:
    """Compute accuracy, precision, recall and F1 for one positive class.

    Raises:
        ValueError: If the inputs are empty or have different lengths.
    """
    if len(y_true) != len(y_pred):
        raise ValueError("y_true and y_pred must have the same length.")
    if not y_true:
        raise ValueError("At least one prediction is needed.")

    pairs = list(zip(y_true, y_pred, strict=True))
    true_pos = sum(1 for t, p in pairs if t == positive and p == positive)
    false_pos = sum(1 for t, p in pairs if t != positive and p == positive)
    false_neg = sum(1 for t, p in pairs if t == positive and p != positive)
    correct = sum(1 for t, p in pairs if t == p)

    precision = _safe_divide(true_pos, true_pos + false_pos)
    recall = _safe_divide(true_pos, true_pos + false_neg)
    return ClassificationMetrics(
        accuracy=correct / len(pairs),
        precision=precision,
        recall=recall,
        f1=_safe_divide(2 * precision * recall, precision + recall),
        support=len(pairs),
    )

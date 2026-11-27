"""Seed every random number generator the project uses.

Call :func:`set_global_seed` at the start of every training or evaluation run,
with the seed from ``configs/model.yaml``, so results can be reproduced.
"""

import importlib.util
import os
import random

from ...core.constants import DEFAULT_RANDOM_SEED


def set_global_seed(seed: int = DEFAULT_RANDOM_SEED) -> list[str]:
    """Seed Python, NumPy and PyTorch (when installed).

    ``PYTHONHASHSEED`` is also set so that child processes started after this
    call hash strings consistently.

    Returns:
        The names of the libraries that were seeded.
    """
    random.seed(seed)
    os.environ["PYTHONHASHSEED"] = str(seed)
    seeded = ["random"]

    if importlib.util.find_spec("numpy") is not None:
        import numpy as np

        np.random.seed(seed)
        seeded.append("numpy")

    if importlib.util.find_spec("torch") is not None:
        import torch

        torch.manual_seed(seed)
        seeded.append("torch")

    return seeded

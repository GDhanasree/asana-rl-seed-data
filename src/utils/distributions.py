import random
import numpy as np


def set_global_seed(seed: int):
    """
    Sets random seed across libraries to ensure reproducibility.
    """
    random.seed(seed)
    np.random.seed(seed)

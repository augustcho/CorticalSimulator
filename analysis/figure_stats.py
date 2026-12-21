"""Figure 7A and S7 bootstrap; same run weights as audit.py."""
import numpy as np
from scipy.io import loadmat

rt = loadmat("task3.mat")["rt"]
profile = {3: (np.isfinite(rt).sum(-1) * 100 / rt.shape[-1],)}
weights = np.random.default_rng(639025).multinomial(100, [.01]*100, 100000)

def ci(values):
    assert np.isfinite(values).all()
    return np.array([np.mean(values, 0),
                     *np.percentile(weights @ values / 100, [2.5, 97.5], axis=0)])

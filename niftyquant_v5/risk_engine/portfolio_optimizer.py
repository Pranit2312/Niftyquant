import numpy as np

def optimize_portfolio(returns_matrix):

    cov = np.cov(returns_matrix)

    inv_cov = np.linalg.pinv(cov)

    ones = np.ones(len(cov))

    weights = inv_cov @ ones

    weights = weights / (ones @ inv_cov @ ones)

    return weights
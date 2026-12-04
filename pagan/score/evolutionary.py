# evolutionary.py

import math
from collections.abc import Mapping
from itertools import product

from pagan.score.score import Scores, BASES, TRANSITIONS


__all__ = [
    'evolutionary_scores'
]


def evolutionary_scores(
    distance: float,
    frequencies: Mapping[str, float],
    kappa: float = 2.0,
    rho: float = 1.0,
    indel_rate: float = 0.01,
    gap_extension: float = 0.9,
    unused: float = math.log(0.2),
) -> Scores:
    """The scores of the paper, for two graphs ``distance`` apart: the sum of
    the two branches to their parent. The other defaults are PAGAN 0.33's."""
    if distance <= 0:
        raise ValueError("the distance must be positive")

    q = frequencies
    p = substitution_probabilities(distance, q, kappa, rho)

    # Eq. (1), with q_z = (q(a) + q(b)) / 2
    bases = {
        (a, b): math.log((q[a] + q[b]) / 2 * p[a, b] / (q[a] * q[b]))
        for a, b in product(BASES, repeat=2)
    }

    return Scores(
        bases,
        gap_open=-math.log(1 - math.exp(-indel_rate * distance)),  # -delta
        gap_extend=-math.log(gap_extension),  # -epsilon
        unused=unused,
    )


def substitution_probabilities(
    distance: float, frequencies: Mapping[str, float], kappa: float, rho: float
) -> dict[tuple[str, str], float]:
    """P(a, b; t) of Tamura and Nei (1993), the paper's model for DNA.

    ``kappa / 2`` is the expected number of transitions per transversion, and
    ``rho`` the rate of purine transitions relative to pyrimidine ones.
    """

    if any(frequencies.get(base, 0) <= 0 for base in BASES):
        raise ValueError("every base needs a positive frequency")

    a, c, g, t = (frequencies[base] for base in BASES)
    purines, pyrimidines, ratio = a + g, c + t, kappa / 2

    beta = 1 / (2 * purines * pyrimidines * (1 + ratio))

    alpha_pyrimidines = (
        (purines * pyrimidines * ratio - a * g - c * t) /
        (2 * (1 + ratio) * (pyrimidines * a * g * rho + purines * c * t))
    )

    group = {"A": purines, "G": purines, "C": pyrimidines, "T": pyrimidines}
    alpha = {base: alpha_pyrimidines * (rho if base in "AG" else 1) for base in BASES}

    probabilities = {}

    for x, y in product(BASES, repeat=2):
        no_change = math.exp(-(alpha[x] + beta) * distance)
        within_group = math.exp(-beta * distance) - no_change
        probabilities[x, y] = (1 - math.exp(-beta * distance)) * frequencies[y]

        if x == y or x + y in TRANSITIONS:
            probabilities[x, y] += within_group * frequencies[y] / group[y]

        if x == y:
            probabilities[x, y] += no_change

    if min(probabilities.values()) <= 0:
        raise ValueError("kappa is too small for these base frequencies")

    return probabilities


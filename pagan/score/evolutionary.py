# evolutionary.py

import math
from collections.abc import Mapping
from itertools import product

from pagan.score.score import Scores, BASES, TRANSITIONS
from pagan.score.wag import FREQUENCIES, RATES, wag_probabilities


__all__ = [
    'evolutionary_bases_scores',
    'evolutionary_protein_scores'
]


def evolutionary_bases_scores(
    distance: float,
    frequencies: Mapping[str, float],
    kappa: float = 2.0,
    rho: float = 1.0,
    indel_rate: float = 0.01,
    gap_extension: float = 0.9,
    unused: float = math.log(0.2),
) -> Scores:
    """The scores of the paper for DNA, for two graphs ``distance`` apart: the sum
    of the two branches to their parent. The other defaults are PAGAN 0.33's."""
    if distance <= 0:
        raise ValueError("the distance must be positive")

    p = substitution_probabilities(distance, frequencies, kappa, rho)

    return Scores(
        log_odds(p, frequencies),
        *gap_penalties(distance, indel_rate, gap_extension),
        unused=unused,
    )


def evolutionary_protein_scores(
    distance: float,
    indel_rate: float = 0.05,
    gap_extension: float = 0.7,
    unused: float = math.log(0.2),
    max_states: int | None = None,
) -> Scores:
    """The scores of the paper for proteins, with the WAG model and its own
    amino-acid frequencies. The defaults are PAGAN 0.33's.

    ``max_states=2`` limits the amino acids of a parent as PAGAN does.
    """
    if distance <= 0:
        raise ValueError("the distance must be positive")

    return Scores(
        log_odds(wag_probabilities(distance), FREQUENCIES),
        *gap_penalties(distance, indel_rate, gap_extension),
        unused=unused,
        rates=RATES,
        max_states=max_states,
    )


def log_odds(
    p: Mapping[tuple[str, str], float],
    q: Mapping[str, float]
) -> dict[tuple[str, str], float]:
    """Eq. (1), with q_z = (q(a) + q(b)) / 2."""
    return {
        (a, b): math.log((q[a] + q[b]) / 2 * probability / (q[a] * q[b]))
        for (a, b), probability in p.items()
    }


def gap_penalties(distance: float, indel_rate: float, gap_extension: float) -> tuple[float, float]:
    """-delta and -epsilon of the paper: the gap_open and gap_extend of Scores."""
    return -math.log(1 - math.exp(-indel_rate * distance)), -math.log(gap_extension)


def substitution_probabilities(
    distance: float,
    frequencies: Mapping[str, float],
    kappa: float,
    rho: float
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

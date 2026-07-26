"""
교배(breeding): 두 부모 Genome 으로부터 자식 Genome 을 생성한다.

각 형질(locus)마다 부모가 감수분열(meiosis)로 두 대립유전자 중 하나를
무작위로 물려주는 멘델의 분리의 법칙(law of segregation)을 그대로 흉내낸다.
형질끼리는 서로 독립적으로 무작위 분리되므로(독립의 법칙), 15개 형질을
개별적으로 처리한다.
"""

import random
from typing import Optional

from .genome import Genome
from .traits import TRAITS, CATEGORICAL

DEFAULT_MUTATION_RATE = 0.02  # 대립유전자 1개가 돌연변이를 일으킬 확률


def _inherit_one(parent: Genome, trait_index: int, rng: random.Random) -> int:
    a, b = parent.data[trait_index * 2], parent.data[trait_index * 2 + 1]
    return rng.choice((a, b))


def _mutate(byte: int, trait, rng: random.Random) -> int:
    if trait.kind == CATEGORICAL:
        return rng.randrange(len(trait.variants))
    return rng.randrange(0, 256)


def breed(
    parent_a: Genome,
    parent_b: Genome,
    mutation_rate: float = DEFAULT_MUTATION_RATE,
    rng: Optional[random.Random] = None,
) -> Genome:
    rng = rng or random
    child = Genome()
    for i in range(len(TRAITS)):
        allele_from_a = _inherit_one(parent_a, i, rng)
        allele_from_b = _inherit_one(parent_b, i, rng)

        if rng.random() < mutation_rate:
            allele_from_a = _mutate(allele_from_a, TRAITS[i], rng)
        if rng.random() < mutation_rate:
            allele_from_b = _mutate(allele_from_b, TRAITS[i], rng)

        child.data[i * 2] = allele_from_a & 0xFF
        child.data[i * 2 + 1] = allele_from_b & 0xFF
    return child

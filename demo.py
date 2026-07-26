import random

from genetics import Genome, breed, TRAITS

rng = random.Random(42)


def show(label: str, genome: Genome) -> None:
    print(f"\n[{label}] bytes({len(bytes(genome))}) = {genome.hex()}")
    phenotype = genome.phenotype()
    for trait in TRAITS:
        print(f"  {trait.name_ko:6s}: {phenotype[trait.key]}")


father = Genome.random(rng)
mother = Genome.random(rng)
child = breed(father, mother, rng=rng)

show("아버지", father)
show("어머니", mother)
show("자식", child)

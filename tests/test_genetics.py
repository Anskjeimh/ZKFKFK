import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from genetics import Genome, breed, TRAITS, GENOME_SIZE
from genetics.traits import CATEGORICAL, QUANTITATIVE


class TestGenome(unittest.TestCase):
    def test_genome_size_is_30_bytes(self):
        self.assertEqual(GENOME_SIZE, 30)
        self.assertEqual(len(bytes(Genome())), 30)

    def test_rejects_wrong_length(self):
        with self.assertRaises(ValueError):
            Genome(bytearray(10))

    def test_categorical_dominant_wins(self):
        genome = Genome()
        # hair_color variants: 검은색(우성,0), 갈색, 금발, 빨간색, 은발(열성,4)
        genome.set_alleles("hair_color", 0, 4)
        self.assertEqual(genome.phenotype()["hair_color"], "검은색")

    def test_categorical_homozygous_recessive(self):
        genome = Genome()
        genome.set_alleles("hair_color", 4, 4)
        self.assertEqual(genome.phenotype()["hair_color"], "은발")

    def test_quantitative_dominant_weighted_more(self):
        from genetics.genome import encode_quantitative_allele

        trait = next(t for t in TRAITS if t.key == "martial")
        strong = encode_quantitative_allele(100.0, trait, dominant=True)
        weak = encode_quantitative_allele(0.0, trait, dominant=False)
        genome = Genome()
        genome.set_alleles("martial", strong, weak)
        value = genome.phenotype()["martial"]
        # 우성 가중치 0.7 이므로 50보다 커야 한다
        self.assertGreater(value, 50)

    def test_quantitative_blend_when_same_dominance(self):
        from genetics.genome import encode_quantitative_allele

        trait = next(t for t in TRAITS if t.key == "intellect")
        a = encode_quantitative_allele(20.0, trait, dominant=True)
        b = encode_quantitative_allele(80.0, trait, dominant=True)
        genome = Genome()
        genome.set_alleles("intellect", a, b)
        value = genome.phenotype()["intellect"]
        self.assertAlmostEqual(value, 50.0, delta=1.5)

    def test_hex_roundtrip(self):
        genome = Genome.random(random.Random(1))
        restored = Genome.from_hex(genome.hex())
        self.assertEqual(bytes(genome), bytes(restored))

    def test_all_traits_present_in_phenotype(self):
        genome = Genome.random(random.Random(7))
        phenotype = genome.phenotype()
        for trait in TRAITS:
            self.assertIn(trait.key, phenotype)
            if trait.kind == QUANTITATIVE:
                lo, hi = trait.value_range
                self.assertGreaterEqual(phenotype[trait.key], lo)
                self.assertLessEqual(phenotype[trait.key], hi)
            else:
                self.assertIn(phenotype[trait.key], trait.variants)

    def test_breed_child_alleles_come_from_parents(self):
        rng = random.Random(3)
        father = Genome.random(rng)
        mother = Genome.random(rng)
        child = breed(father, mother, mutation_rate=0.0, rng=rng)

        for i, trait in enumerate(TRAITS):
            fa, fb = father.data[i * 2], father.data[i * 2 + 1]
            ma, mb = mother.data[i * 2], mother.data[i * 2 + 1]
            ca, cb = child.data[i * 2], child.data[i * 2 + 1]
            self.assertIn(ca, (fa, fb))
            self.assertIn(cb, (ma, mb))


if __name__ == "__main__":
    unittest.main()

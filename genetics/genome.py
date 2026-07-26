"""
Genome: 한 개체의 유전자형을 30바이트(bytearray)로 담는 컨테이너.

바이트 레이아웃
----------------
index = trait_index * 2 + allele_slot   (allele_slot: 0 또는 1)

CATEGORICAL 대립유전자 (1 byte):
    byte 전체 값을 variants 개수로 나눈 나머지가 변이 인덱스.
    예) hair_color 는 변이 5개 -> byte % 5 == 변이 인덱스

QUANTITATIVE 대립유전자 (1 byte):
    bit7      : 우성(1) / 열성(0) 플래그
    bit0~bit6 : 원시 수치 (0~127), value_range 로 선형 매핑
"""

import random
from typing import Dict, List, Union

from .traits import (
    CATEGORICAL,
    QUANTITATIVE,
    TRAITS,
    TRAIT_INDEX,
    GENOME_SIZE,
    DOMINANT_WEIGHT,
)

DOMINANCE_BIT = 0b1000_0000
VALUE_MASK = 0b0111_1111
MAX_RAW = VALUE_MASK  # 127


def _decode_categorical(byte: int, trait) -> str:
    return trait.variants[byte % len(trait.variants)]


def _decode_quantitative(byte: int, trait) -> float:
    dominant = bool(byte & DOMINANCE_BIT)
    raw = byte & VALUE_MASK
    lo, hi = trait.value_range
    value = lo + (raw / MAX_RAW) * (hi - lo)
    return dominant, value


def encode_categorical_allele(variant_index: int) -> int:
    """variant_index(0~255 아무 값)를 대립유전자 바이트로 그대로 저장한다."""
    return variant_index & 0xFF


def encode_quantitative_allele(value: float, trait, dominant: bool) -> int:
    lo, hi = trait.value_range
    ratio = 0.0 if hi == lo else (value - lo) / (hi - lo)
    raw = round(max(0.0, min(1.0, ratio)) * MAX_RAW)
    byte = raw & VALUE_MASK
    if dominant:
        byte |= DOMINANCE_BIT
    return byte


class Genome:
    __slots__ = ("data",)

    def __init__(self, data: Union[bytes, bytearray, None] = None):
        if data is None:
            data = bytearray(GENOME_SIZE)
        if len(data) != GENOME_SIZE:
            raise ValueError(f"genome must be exactly {GENOME_SIZE} bytes, got {len(data)}")
        self.data = bytearray(data)

    @classmethod
    def random(cls, rng: random.Random = random) -> "Genome":
        genome = cls()
        for i, trait in enumerate(TRAITS):
            for slot in range(2):
                if trait.kind == CATEGORICAL:
                    byte = rng.randrange(len(trait.variants))
                else:
                    byte = rng.randrange(0, 256)
                genome.data[i * 2 + slot] = byte
        return genome

    def alleles(self, trait_key: str) -> tuple:
        i = TRAIT_INDEX[trait_key]
        return self.data[i * 2], self.data[i * 2 + 1]

    def set_alleles(self, trait_key: str, allele_a: int, allele_b: int) -> None:
        i = TRAIT_INDEX[trait_key]
        self.data[i * 2] = allele_a & 0xFF
        self.data[i * 2 + 1] = allele_b & 0xFF

    def phenotype(self) -> Dict[str, Union[str, float]]:
        """대립유전자 쌍을 발현 규칙에 따라 실제 표현형 값으로 변환한다."""
        result: Dict[str, Union[str, float]] = {}
        for i, trait in enumerate(TRAITS):
            a, b = self.data[i * 2], self.data[i * 2 + 1]
            if trait.kind == CATEGORICAL:
                result[trait.key] = self._express_categorical(a, b, trait)
            else:
                result[trait.key] = round(self._express_quantitative(a, b, trait), 1)
        return result

    @staticmethod
    def _express_categorical(a: int, b: int, trait) -> str:
        order = trait.variants  # index 0 = 가장 우성
        idx_a = a % len(order)
        idx_b = b % len(order)
        dominant_idx = min(idx_a, idx_b)  # 인덱스가 낮을수록 우성
        return order[dominant_idx]

    @staticmethod
    def _express_quantitative(a: int, b: int, trait) -> float:
        dom_a, val_a = _decode_quantitative(a, trait)
        dom_b, val_b = _decode_quantitative(b, trait)
        if dom_a == dom_b:
            return (val_a + val_b) / 2
        if dom_a and not dom_b:
            return val_a * DOMINANT_WEIGHT + val_b * (1 - DOMINANT_WEIGHT)
        return val_b * DOMINANT_WEIGHT + val_a * (1 - DOMINANT_WEIGHT)

    def hex(self) -> str:
        return self.data.hex()

    @classmethod
    def from_hex(cls, s: str) -> "Genome":
        return cls(bytearray.fromhex(s))

    def __bytes__(self) -> bytes:
        return bytes(self.data)

    def __repr__(self) -> str:
        return f"Genome({self.hex()})"

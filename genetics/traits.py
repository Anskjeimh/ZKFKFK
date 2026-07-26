"""
유전 형질(trait) 정의 테이블.

한 사람(개체)의 유전자형(genotype)은 15개 형질 x 2개 대립유전자(allele)
= 30바이트(byte)로 저장된다. genome[trait_index * 2 + 0/1] 가 각 대립유전자다.

형질은 두 종류로 나뉜다.

1. CATEGORICAL (외형 9종: 머리 모양, 머리카락, 눈 모양, 눈 색, 눈썹, 코, 입,
   얼굴형태, 체형)
   - 대립유전자 1바이트 = variants 리스트의 인덱스(모듈로 연산으로 매핑).
   - 각 trait 마다 "우성 -> 열성" 순서로 정렬된 dominance_order 를 가지며,
     실제 발현(표현형)은 두 대립유전자 중 더 우성인 쪽의 값으로 결정된다
     (완전우성, Mendelian dominant-recessive).

2. QUANTITATIVE (키 + 능력치 5종: 무력, 지력, 외교력, 기만력, 행정력)
   - 대립유전자 1바이트의 최상위 비트(bit7)가 우성/열성 플래그
     (1=우성, 0=열성), 나머지 7비트(bit0~6, 0~127)가 원시 수치다.
   - 능력치는 다인자 유전(polygenic)이므로 완전우성이 아니라, 두 대립유전자
     값을 가중 평균해 표현형을 만든다. 우성 플래그가 있는 대립유전자가
     DOMINANT_WEIGHT 만큼, 열성 쪽이 (1 - DOMINANT_WEIGHT) 만큼 반영된다.
     둘 다 같은 우열이면 50:50 평균(공동우성/blending)이 된다.
"""

from dataclasses import dataclass, field
from typing import List, Tuple

CATEGORICAL = "categorical"
QUANTITATIVE = "quantitative"

DOMINANT_WEIGHT = 0.7  # 우성 대립유전자가 표현형에 반영되는 비중


@dataclass(frozen=True)
class Trait:
    key: str
    name_ko: str
    kind: str
    # categorical: 우성 -> 열성 순으로 정렬된 변이(variant) 이름 목록
    variants: Tuple[str, ...] = field(default_factory=tuple)
    # quantitative: 발현 가능한 실제 수치 범위 (최솟값, 최댓값)
    value_range: Tuple[float, float] = (0.0, 0.0)
    unit: str = ""


TRAITS: List[Trait] = [
    Trait(
        key="hair_style",
        name_ko="머리 모양",
        kind=CATEGORICAL,
        variants=("곱슬머리", "웨이브머리", "직모", "대머리"),
    ),
    Trait(
        key="hair_color",
        name_ko="머리카락",
        kind=CATEGORICAL,
        variants=("검은색", "갈색", "금발", "빨간색", "은발"),
    ),
    Trait(
        key="eye_shape",
        name_ko="눈 모양",
        kind=CATEGORICAL,
        variants=("둥근눈", "처진눈", "올라간눈", "가는눈"),
    ),
    Trait(
        key="eye_color",
        name_ko="눈 색",
        kind=CATEGORICAL,
        variants=("갈색", "초록색", "회색", "파란색"),
    ),
    Trait(
        key="eyebrows",
        name_ko="눈썹",
        kind=CATEGORICAL,
        variants=("짙은눈썹", "보통눈썹", "옅은눈썹"),
    ),
    Trait(
        key="nose",
        name_ko="코",
        kind=CATEGORICAL,
        variants=("매부리코", "뭉툭코", "오똑코", "들창코"),
    ),
    Trait(
        key="mouth",
        name_ko="입",
        kind=CATEGORICAL,
        variants=("두꺼운입술", "보통입술", "얇은입술"),
    ),
    Trait(
        key="face_shape",
        name_ko="얼굴형태",
        kind=CATEGORICAL,
        variants=("사각형", "둥근형", "계란형", "역삼각형"),
    ),
    Trait(
        key="body_type",
        name_ko="체형",
        kind=CATEGORICAL,
        variants=("근육형", "보통형", "마른형", "비만형"),
    ),
    Trait(
        key="height",
        name_ko="키",
        kind=QUANTITATIVE,
        value_range=(150.0, 200.0),
        unit="cm",
    ),
    Trait(
        key="martial",
        name_ko="무력",
        kind=QUANTITATIVE,
        value_range=(0.0, 100.0),
    ),
    Trait(
        key="intellect",
        name_ko="지력",
        kind=QUANTITATIVE,
        value_range=(0.0, 100.0),
    ),
    Trait(
        key="diplomacy",
        name_ko="외교력",
        kind=QUANTITATIVE,
        value_range=(0.0, 100.0),
    ),
    Trait(
        key="deceit",
        name_ko="기만력",
        kind=QUANTITATIVE,
        value_range=(0.0, 100.0),
    ),
    Trait(
        key="administration",
        name_ko="행정력",
        kind=QUANTITATIVE,
        value_range=(0.0, 100.0),
    ),
]

TRAIT_INDEX = {t.key: i for i, t in enumerate(TRAITS)}
ALLELES_PER_TRAIT = 2
GENOME_SIZE = len(TRAITS) * ALLELES_PER_TRAIT  # 30 bytes

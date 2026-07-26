# 유전 형질 바이트 저장 시스템 (genetics)

캐릭터의 15가지 유전 형질(외형 9종 + 능력치 6종)을 **30바이트짜리 유전자형
(genotype)** 으로 저장하고, 부모 두 명을 교배시켜 우성/열성 조합으로 자식의
표현형(phenotype)을 계산하는 모듈입니다.

- 외형: 머리 모양, 머리카락, 눈 모양, 눈 색, 눈썹, 코, 입, 얼굴형태, 체형
- 능력치: 키, 무력, 지력, 외교력, 기만력, 행정력

## 바이트 레이아웃

한 개체(`Genome`)는 `bytearray(30)` 입니다. 15개 형질 x 2개 대립유전자
(allele, 이배체) = 30바이트이며, 인덱스는 `trait_index * 2 + allele_slot`
(`allele_slot` 은 0 또는 1) 입니다. `genetics/traits.py` 의 `TRAITS` 리스트
순서가 곧 `trait_index` 순서입니다.

### 1) 외형 9종 — CATEGORICAL (완전우성)

대립유전자 1바이트를 해당 형질의 변이(variant) 개수로 나눈 나머지가 변이
인덱스입니다. 변이는 `variants` 튜플에 **우성 -> 열성 순서**로 저장되어
있으며, 두 대립유전자 중 인덱스가 더 낮은(더 우성인) 변이가 실제로
발현됩니다. 두 대립유전자가 같은 변이면 동형접합(homozygous)으로 그대로
발현됩니다.

```
byte(0~255) % len(variants)  ->  variant index
표현형 = variants[min(idx_a, idx_b)]
```

예) 머리카락 = (검은색, 갈색, 금발, 빨간색, 은발). 대립유전자가
(검은색, 은발)이면 검은색이 우성으로 발현됩니다.

### 2) 능력치 6종 — QUANTITATIVE (다인자유전 / 가중 블렌딩)

키·무력·지력·외교력·기만력·행정력은 실제 유전학에서도 단일유전자가 아닌
다인자유전(polygenic)에 가깝기 때문에, 한쪽이 무조건 이기는 완전우성 대신
**우성 대립유전자가 더 큰 비중으로 반영되는 가중 평균**으로 표현형을
계산합니다.

대립유전자 1바이트 구조:

| bit    | 의미                          |
|--------|-------------------------------|
| bit7   | 우성(1) / 열성(0) 플래그        |
| bit0~6 | 원시 수치(raw, 0~127)          |

`raw / 127` 비율을 형질의 `value_range` (예: 무력 0~100) 에 선형 매핑해
실제 값을 얻습니다.

```
if dom_a != dom_b:
    표현형 = 우성값 * 0.7 + 열성값 * 0.3      # 우성이 더 강하게 발현
else:
    표현형 = (값_a + 값_b) / 2                # 동형접합 -> 단순 평균(블렌딩)
```

`DOMINANT_WEIGHT`(기본 0.7)는 `genetics/traits.py` 에서 조정할 수 있습니다.

## 교배(유전)

`breed(parent_a, parent_b)` 는 멘델의 분리의 법칙을 그대로 흉내냅니다.
각 형질마다 부모 각각이 자신의 두 대립유전자 중 하나를 무작위로(감수분열)
자식에게 물려주고, 15개 형질은 서로 독립적으로 분리됩니다(독립의 법칙).
`mutation_rate`(기본 2%) 확률로 대립유전자 하나가 무작위 값으로 돌연변이를
일으킵니다.

## 사용 예

```python
from genetics import Genome, breed

father = Genome.random()
mother = Genome.random()
child = breed(father, mother)

print(child.hex())        # 30바이트 -> 60자리 hex 문자열로 저장/직렬화
print(child.phenotype())  # {'hair_style': '곱슬머리', 'martial': 42.7, ...}
```

`Genome.from_hex(s)` 로 저장된 hex 문자열을 다시 `Genome` 객체로 복원할 수
있습니다(DB에는 30바이트 BLOB 또는 60자 hex/base64 문자열로 저장하면 됩니다).

## 실행

```bash
python3 demo.py                          # 부모 2명 교배 데모
python3 -m unittest discover -s tests -v # 테스트
```

## 파일 구성

- `genetics/traits.py` — 15개 형질 정의(이름, 종류, 변이/범위)
- `genetics/genome.py` — `Genome` 클래스: 인코딩/디코딩, 표현형 계산
- `genetics/breeding.py` — `breed()`: 부모 유전자형 교배 + 돌연변이
- `demo.py` — 실행 예시
- `tests/test_genetics.py` — 단위 테스트

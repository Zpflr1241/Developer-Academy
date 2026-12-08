## 문제
택배 무게 구간 코드, 건널목 신호 코드, 평균 점수를 구하는 함수 세 개가 `src/lib.rs`에 있다. 시작 코드는 컴파일되지 않는다. 컴파일러의 진단을 읽고 원인을 찾아 고치되, 아래 요구사항 표의 모든 입력에서 표와 같은 값을 돌려주도록 만든다. 진단이 사라지는 것과 요구사항을 만족하는 것은 다른 일이다.

## 요구사항
1. `weight_class(weight)`는 택배 무게(단위 100g, `u8` 전체 범위 0~255)를 요금 구간 코드로 바꾼다. 범위의 양 끝을 포함한다.

   | 무게 | 코드 |
   |---|---:|
   | 0 ~ 9 | 1 |
   | 10 ~ 49 | 2 |
   | 50 ~ 199 | 3 |
   | 200 ~ 255 | 4 |

2. `lane_signal(car, pedestrian)`는 건널목에 차량이 있는지, 보행자가 있는지로 신호 코드를 돌려준다.

   | `car` | `pedestrian` | 코드 |
   |---|---|---:|
   | `false` | `false` | 0 |
   | `true` | `false` | 1 |
   | `false` | `true` | 2 |
   | `true` | `true` | 3 |

3. `average_score(total, count)`는 점수 합계 `total`을 응시 인원 `count`로 나눈 평균을 `f64`로 돌려준다. 소수 부분을 버리지 않는다. `count`가 0이면 `total`의 값과 관계없이 `0.0`을 돌려준다.
4. 함수 시그니처(인자와 반환 타입)는 바꾸지 않는다. 세 함수 모두 표나 설명에 적힌 모든 경우에서 맞는 값을 돌려줘야 한다.

## 구현할 API
```rust
pub fn weight_class(weight: u8) -> u8
pub fn lane_signal(car: bool, pedestrian: bool) -> u8
pub fn average_score(total: u32, count: u32) -> f64
```

- 이 단원에서 배운 `match`, `if`, 범위 패턴, 튜플 패턴, `as`만으로 해결한다.

## 예시
| 호출 | 결과 |
|---|---|
| `weight_class(30)` | 2 |
| `weight_class(200)` | 4 |
| `lane_signal(true, false)` | 1 |
| `lane_signal(true, true)` | 3 |
| `average_score(7, 2)` | `3.5` |
| `average_score(9, 0)` | `0.0` |

## 제약 조건
- 에디션 2024, 표준 라이브러리만 사용한다. `src/lib.rs`에 `#[cfg(test)]` 테스트를 넣지 않는다.
- 시그니처를 바꾸지 않는다.
- 입력은 각 함수 시그니처가 허용하는 모든 값이다(`weight_class`는 0~255 전부, `count`와 `total`은 `u32`). 단, `average_score`의 평균은 정확히 표현되는 값만 시험한다.

## 채점 방식
먼저 컴파일에 성공해야 한다. 공개 테스트는 세 함수의 대표 동작을 확인한다. 평가 테스트는 구간의 양 끝, 표의 모든 조합, 나누어떨어지지 않는 평균, 응시 인원 0 같은 경계를 확인한다.

## 문제

네트워크 패킷의 시퀀스 번호는 `u16`이어서 65535 다음에 0으로 돌아가고, 동시 접속자 수 같은 계수기는 0 아래로 내려가거나 정해진 상한을 넘어서는 안 된다. 두 경우 모두 일반 `+`, `-`를 쓰면 dev 빌드에서 경계 값이 오버플로 panic이 된다. 경계에서 어떻게 동작해야 하는지가 연산 선택을 정한다. 계수기는 끝에서 **멈추고**(포화), 시퀀스 번호는 끝에서 **돌아간다**(래핑). 함수 네 개를 R02-L03에서 배운 연산으로 구현한다.

## 요구사항

1. `bump_counter(value, step, limit)`는 `value + step`을 돌려주되 `limit`을 넘지 않는다. `value + step`이 `limit`보다 크면 `limit`이다. `value`는 `limit` 이하이다. `value + step`이 `u8` 범위(255)를 넘는 입력에서도 panic 없이 `limit`을 돌려준다.
2. `drop_counter(value, step)`은 `value - step`을 돌려주되 0 아래로 내려가지 않는다. `value`가 `step`보다 작으면 0이다.
3. `next_seq(seq)`는 시퀀스 번호의 다음 값 `seq + 1`을 돌려준다. `seq`가 65535이면 0이다.
4. `seq_distance(from, to)`는 `from`에서 시작해 번호를 앞으로 한 칸씩 올릴 때(65535 다음은 0) `to`에 도달하기까지의 칸 수를 돌려준다. `from`과 `to`가 같으면 0, `from`이 65535이고 `to`가 0이면 1이다. 결과는 0 이상 65535 이하다.
5. 네 함수 모두 모든 입력(위에 적힌 전제를 지킨 입력)에서 dev 프로필 빌드에서도 오버플로 panic 없이 동작한다. 본문의 마지막 표현식으로 값을 돌려주고 시그니처는 바꾸지 않는다.

## 구현할 API

`src/lib.rs`에 시그니처가 이미 있다. 본문의 `todo!("구현하세요")`만 바꾼다.

```rust
pub fn bump_counter(value: u8, step: u8, limit: u8) -> u8
pub fn drop_counter(value: u8, step: u8) -> u8
pub fn next_seq(seq: u16) -> u16
pub fn seq_distance(from: u16, to: u16) -> u16
```

- 사용할 수 있는 연산은 R02-L03에서 배운 `saturating_add`, `saturating_sub`, `wrapping_add`, `wrapping_sub` 등이다.
- 이 단원에서 아직 다루지 않은 메서드 하나를 알려 준다. `a.min(b)`는 `a`와 `b` 중 작은 쪽을 돌려준다. 같은 타입의 정수끼리 쓴다(예: `7u8.min(3)`은 `3`).

## 예시

| 호출 | 결과 |
|---|---|
| `bump_counter(10, 5, 100)` | `15` |
| `bump_counter(98, 5, 100)` | `100` |
| `bump_counter(250, 10, 255)` | `255` |
| `drop_counter(10, 3)` | `7` |
| `drop_counter(3, 10)` | `0` |
| `next_seq(100)` | `101` |
| `next_seq(65535)` | `0` |
| `seq_distance(10, 15)` | `5` |
| `seq_distance(65535, 0)` | `1` |
| `seq_distance(10, 5)` | `65531` |

## 제약 조건

- 에디션 2024, 표준 라이브러리만 사용한다.
- `if`, `match`, 반복문은 필요하지 않다. 위에 소개한 연산만으로 한 줄씩 풀 수 있다.
- `src/lib.rs`에 `#[cfg(test)]` 테스트를 넣지 않는다.
- `bump_counter`의 입력은 `value <= limit`을 만족한다. 이 전제를 어기는 입력에서의 동작은 정해져 있지 않다.

## 채점 방식

공개 테스트는 네 함수의 대표 동작을 확인한다. 평가 테스트는 `u8` 범위를 넘는 합, 상한에 정확히 닿는 경우와 이미 상한인 경우, 0에 정확히 닿는 경우, `u8`·`u16`의 양 끝, 순환 구간을 건너는 거리를 확인한다. 채점은 dev 프로필로 빌드하므로 경계에서 오버플로가 일어나면 panic이 되어 해당 테스트가 실패한다.

## 문제

처음으로 Rust 함수 본문을 직접 채워 보는 문제다. `src/lib.rs`에 정수 계산 함수 네 개의 시그니처가 주어져 있고 본문은 `todo!("구현하세요")`로 비어 있다. 공개 테스트를 실행하면 네 테스트가 모두 실패한다. 처음에는 본문이 `todo!`이므로 각 실패의 메시지가 `not yet implemented: 구현하세요`이고 위치는 `src/lib.rs`의 그 함수 줄이다. 본문을 식으로 바꾼 뒤에도 계산이 틀리면 ``assertion `left == right` failed``와 함께 `left`(함수가 돌려준 값)와 `right`(테스트가 기대한 값)가 나온다. 실패 출력에서 **어느 테스트가 실패했는지**와 두 값을 읽고, 본문을 하나씩 완성해 모든 테스트를 통과시킨다.

함수 모양은 **주어진 형태 그대로 사용한다**. `pub fn 이름(매개변수: i32) -> i32 { ... }`에서 `pub`은 테스트가 함수를 가져다 쓸 수 있게 공개한다는 뜻이고, `매개변수: i32`는 이름과 타입, `-> i32`는 반환 타입이다. 본문의 **마지막 식이 반환값이며 그 식 끝에 세미콜론을 붙이지 않는다**. 세미콜론을 붙이면 값이 반환되지 않아 컴파일 오류가 난다. 함수의 정식 설명은 R02-L04에서 다룬다.

## 요구사항

1. `rectangle_perimeter(width, height)`는 가로 `width`, 세로 `height`인 직사각형의 둘레 `2 * (width + height)`를 반환한다.
2. `remaining_seconds(total_seconds, elapsed_seconds)`는 전체 시간에서 지난 시간을 뺀 남은 초를 반환한다.
3. `average_floor(a, b)`는 두 수의 합 `a + b`를 2로 나눈 평균을 반환한다. 정수 나눗셈이므로 소수점 이하는 버린다. 예: `(3, 4)`의 평균은 3.5이므로 3을, `(5, 7)`의 평균은 6이므로 6을 반환한다.
4. `celsius_to_fahrenheit(celsius)`는 `celsius * 9 / 5 + 32`를 계산한 정수를 반환한다. 곱한 뒤에 나누므로 소수점 이하는 나눗셈 결과에서 버려진다. 예: 37도는 `333 / 5 = 66`에 32를 더해 98이다.
5. 모든 함수는 아래 입력 범위 안에서만 호출된다. 범위 안에서는 어떤 계산도 `i32`를 넘치지 않는다.

## 구현할 API

시그니처는 시작 코드에 이미 있다. 본문의 `todo!("구현하세요")`만 식으로 바꾸고 시그니처는 바꾸지 않는다.

```rust
pub fn rectangle_perimeter(width: i32, height: i32) -> i32
pub fn remaining_seconds(total_seconds: i32, elapsed_seconds: i32) -> i32
pub fn average_floor(a: i32, b: i32) -> i32
pub fn celsius_to_fahrenheit(celsius: i32) -> i32
```

| 함수 | 입력 범위 |
|---|---|
| `rectangle_perimeter` | `0 <= width, height <= 10000` |
| `remaining_seconds` | `0 <= elapsed_seconds <= total_seconds <= 86400` |
| `average_floor` | `0 <= a, b <= 1000000` |
| `celsius_to_fahrenheit` | `0 <= celsius <= 1000` |

## 예시

| 호출 | 결과 |
|---|---|
| `rectangle_perimeter(3, 5)` | `16` |
| `remaining_seconds(100, 30)` | `70` |
| `average_floor(3, 4)` | `3` |
| `average_floor(10, 20)` | `15` |
| `celsius_to_fahrenheit(100)` | `212` |
| `celsius_to_fahrenheit(37)` | `98` |

## 제약 조건

- 에디션 2024, 표준 라이브러리만 사용한다. `let`으로 중간 값을 두어도 되고 식 하나로 써도 된다.
- 함수 이름, 매개변수, 타입, 반환 타입을 바꾸지 않는다.
- `src/lib.rs`에 `#[cfg(test)]` 테스트를 넣지 않는다.

## 채점 방식

공개 테스트는 함수마다 대표 입력 하나씩 모두 네 개를 확인한다. 평가 테스트는 0과 범위 끝 값, 합이 홀수일 때의 버림, 두 수가 모두 홀수일 때의 평균, 곱한 뒤 나누는 순서처럼 경계와 연산 순서를 확인한다. 테스트는 `tests/` 디렉터리의 통합 테스트이며 `use exercise::함수이름;`으로 여러분의 함수를 가져다 호출한다.

---
id: R01-L05
unit: R01
title: cargo test로 테스트 실행하고 결과 읽기
order: 5
summary: "#[test] 함수와 assert!·assert_eq!·assert_ne!, tests 디렉터리의 통합 테스트와 use 크레이트이름::함수 형태의 가져오기, cargo test가 테스트를 빌드하고 실행하는 과정, 실패 출력의 left·right와 panic 위치 읽기, 이름 필터와 --nocapture·--test-threads, 그리고 이 플랫폼의 Rust 단위 테스트 문제에서 공개 테스트를 읽어 요구사항을 역추적하는 방법을 다룬다."
objectives:
  - "#[test] 함수와 assert!·assert_eq!·assert_ne!의 의미를 설명하고 실패 메시지의 left와 right가 각각 어느 인자인지 코드에서 찾는다"
  - tests 디렉터리의 통합 테스트가 use 크레이트이름::함수로 라이브러리의 pub fn을 가져오는 구조를 설명하고 단위 테스트 모듈과의 차이를 말한다
  - cargo test가 테스트용 빌드, 테스트 하네스, 병렬 실행과 출력 캡처를 거쳐 결과를 내는 과정을 설명한다
  - cargo test 실패 출력에서 실패한 테스트, panic 위치, 기대값과 실제값, 요약 줄을 찾아 결함에 대한 가설을 세운다
  - 이름 필터, --nocapture, --test-threads=1로 필요한 테스트만 원하는 방식으로 실행한다
  - 플랫폼의 공개 테스트 코드를 읽고 함수 이름, 시그니처, 입력과 기대 결과를 역추적해 구현할 요구사항을 정리한다
prerequisites: [R01-L02, R01-L04]
estimated_minutes: 55
related_exercises: [R01-E03]
examples: [R01-L05-X01, R01-L05-X02, R01-L05-X03, R01-L05-X04, R01-L05-X05]
references:
  - {title: "The Rust Programming Language, 11.1 How to Write Tests", url: "https://doc.rust-lang.org/book/ch11-01-writing-tests.html"}
  - {title: "The Rust Programming Language, 11.2 Controlling How Tests Are Run", url: "https://doc.rust-lang.org/book/ch11-02-running-tests.html"}
  - {title: "The Rust Programming Language, 11.3 Test Organization", url: "https://doc.rust-lang.org/book/ch11-03-test-organization.html"}
  - {title: "The Cargo Book, cargo test", url: "https://doc.rust-lang.org/cargo/commands/cargo-test.html"}
  - {title: "The rustc book, Tests", url: "https://doc.rust-lang.org/rustc/tests/index.html"}
  - {title: "Macro std::assert_eq", url: "https://doc.rust-lang.org/std/macro.assert_eq.html"}
  - {title: "Macro std::assert", url: "https://doc.rust-lang.org/std/macro.assert.html"}
version: 1.0.0
status: published
---

## 학습 목표

이 강의를 마치면 다음을 할 수 있다.

- `#[test]` 함수가 무엇이고 언제 통과·실패로 판정되는지 말하고, `assert!`, `assert_eq!`, `assert_ne!`이 실패할 때 출력하는 `left`와 `right`가 각각 어느 인자인지 테스트 코드에서 찾는다.
- `tests/` 디렉터리의 통합 테스트가 `use exercise::rect_area;`처럼 라이브러리의 `pub fn`을 가져오는 구조를 설명하고, 같은 파일 안의 단위 테스트 모듈과 무엇이 다른지 말한다.
- `cargo test`가 테스트용으로 빌드하고, 테스트 하네스가 테스트를 병렬로 실행하며 출력을 캡처하는 과정을 설명한다.
- 실패 출력에서 실패한 테스트 이름, panic 위치, 두 값, 마지막 요약 줄을 찾아 "어떤 입력에서 무엇이 틀렸는가"라는 가설로 바꾼다.
- 이름 필터, `-- --nocapture`, `-- --test-threads=1`로 필요한 테스트만, 필요한 방식으로 실행한다.
- 이 플랫폼의 Rust 단위 테스트 문제에서 공개 테스트 코드를 읽어 구현할 함수의 이름, 시그니처, 입력과 기대 결과를 정리한다.

## 선수 지식

- [Cargo 프로젝트 구조와 명령](lesson:R01-L02): 라이브러리 패키지와 `src/lib.rs`, `cargo build`와 `target` 디렉터리.
- [서식 출력, 표준 입력, 컴파일러 진단 읽기](lesson:R01-L04): `{:?}`(Debug 표시), panic 메시지의 `panicked at 파일:줄:열`, 컴파일러 진단의 구조.
- [소스 코드가 실행 파일이 되기까지](lesson:R01-L03): 컴파일 시점 오류와 실행 시점 panic의 구분. 테스트 실패는 실행 시점 panic이다.
- [플랫폼에서 실행하고 테스트 결과 읽기](lesson:J01-L04)와 [경계값 사고와 단위 테스트 읽고 쓰기](lesson:J04-L06): JUnit의 `@Test`, `assertEquals(expected, actual)`, `expected: <..> but was: <..>` 읽기, 공개 테스트와 평가 테스트, `공개 테스트 실행`과 `제출`의 차이. 이 강의는 같은 일을 Rust에서 하면서 무엇이 다른지 짚는다.

이 강의에서 다음 문법을 미리 쓴다. 정식 설명은 뒤에서 하며 **여기서는 주어진 형태를 그대로 사용한다.**

- `fn` 함수 정의, 매개변수와 반환 타입, 마지막 식의 값이 반환값이 되는 규칙: R02-L04(함수와 표현식)에서 다룬다. 이 강의는 시그니처를 읽는 데 필요한 최소한만 소개한다.
- `pub`, `use`, `mod`: 공개 범위와 모듈은 R12에서 다룬다.
- `#[test]`, `#[cfg(test)]`처럼 `#[...]`로 쓰는 표시는 **속성**(attribute)이다. 바로 뒤에 오는 항목(함수, 모듈)에 대해 컴파일러에게 추가 정보를 주는 표기다.
- `let`, `i64`: R02에서 다룬다.

## 개념과 배경

### 테스트는 "이 입력이면 이 결과"를 실행해서 확인하는 코드다

컴파일러는 타입이 맞는지, 이름이 있는지, 소유권 규칙을 지키는지를 검사한다. 그러나 둘레를 구하는 함수가 `(width + height) * 2` 대신 `width + height * 2`를 계산해도 타입은 모두 `i64`라서 컴파일러는 아무 말도 하지 않는다. 계산이 **맞는지**는 실행해서 결과를 기대값과 비교해야 알 수 있다. 이 비교를 코드로 적어 두고 언제든 다시 돌릴 수 있게 한 것이 테스트다.

Java에서는 JUnit이라는 별도의 라이브러리가 `@Test`와 `assertEquals`를 제공했고, 플랫폼은 JUnit 실행기를 따로 실행했다. Rust는 테스트 기능이 툴체인에 들어 있다. `#[test]` 속성은 컴파일러가 알아듣고, 단언 매크로 `assert_eq!` 등은 표준 라이브러리에 있으며, `cargo test` 한 명령이 빌드와 실행을 모두 맡는다. 외부 의존성 없이 어느 Rust 프로젝트에서든 같은 방식으로 테스트를 쓴다.

### 테스트가 실패한다는 것은 panic한다는 것이다

Rust의 테스트 함수는 끝까지 정상적으로 실행되면 통과, 실행 중에 panic하면 실패다. 단언 매크로는 조건이 거짓이면 panic하는 매크로일 뿐이다. 그래서 테스트 실패 메시지는 [서식 출력, 표준 입력, 컴파일러 진단 읽기](lesson:R01-L04)에서 본 panic 메시지와 같은 모양(`thread '...' panicked at 파일:줄:열:`)을 가진다. 단언이 아니라 테스트 대상 함수 안에서 0으로 나누거나 `todo!()`를 만나 panic해도 똑같이 실패다.

### 테스트를 두는 두 자리

| 종류 | 위치 | 볼 수 있는 것 | 이 과정에서 |
|---|---|---|---|
| 단위 테스트 | `src/lib.rs` 같은 소스 파일 안의 `#[cfg(test)] mod tests { ... }` | 같은 파일의 비공개 항목까지 | 개요만 다룬다 |
| 통합 테스트 | 패키지의 `tests/` 디렉터리에 있는 `.rs` 파일 | 라이브러리가 `pub`으로 공개한 것만 | 플랫폼의 Rust 단위 테스트 문제가 쓰는 방식 |

통합 테스트는 라이브러리를 **바깥에서 쓰는 사용자**의 자리에 선다. `tests/` 안의 파일 하나하나가 별도의 크레이트로 컴파일되고, 라이브러리를 이름으로 가져와 공개된 함수만 호출할 수 있다. 플랫폼이 통합 테스트를 쓰는 이유도 여기에 있다. 학습자가 제출한 `src/lib.rs`의 내부 구현과 상관없이, 약속한 이름과 시그니처의 `pub fn`이 약속한 결과를 내는지만 검사할 수 있다.

## 문법과 사용법

### pub fn 시그니처 읽기 (최소한)

단위 테스트 문제의 시작 코드는 함수의 시그니처를 정해 주고 본문만 비워 둔다. 시그니처는 다음과 같이 읽는다. 함수 문법의 정식 설명은 R02-L04에서 한다.

```rust
pub fn rect_perimeter(width: i64, height: i64) -> i64 {
    (width + height) * 2
}
```

| 부분 | 뜻 |
|---|---|
| `pub` | 이 함수를 크레이트 밖(통합 테스트)에서 호출할 수 있게 공개한다. 빠뜨리면 테스트가 이 함수를 가져오지 못한다 |
| `fn rect_perimeter` | 함수 이름. 테스트가 이 이름으로 호출하므로 한 글자도 바꾸면 안 된다 |
| `(width: i64, height: i64)` | 매개변수 목록. `이름: 타입`을 쉼표로 나열한다 |
| `-> i64` | 반환 타입. 이 함수는 `i64` 값 하나를 돌려준다 |
| `{ (width + height) * 2 }` | 본문. **세미콜론 없이 끝나는 마지막 식의 값이 반환값**이 된다 |

마지막 식에 세미콜론을 붙이면 그 식은 값을 버리는 문장이 되고 함수는 아무 값도 돌려주지 않는 것으로 취급되어 E0308이 난다(오류 예제 X05). 문제의 시작 코드에서 본문이 `todo!("구현하세요")`인 경우가 있다. `todo!()`는 "아직 구현하지 않았다"는 표시로, 호출되면 `not yet implemented: 구현하세요`라는 메시지로 panic한다. 또 본문이 매개변수를 쓰지 않으므로 컴파일러가 `unused variable` 경고를 낸다. 구현하면 둘 다 사라진다.

### 테스트 함수와 단언 매크로

통합 테스트 파일 `tests/basic.rs`의 모양은 다음과 같다. 이 강의의 출력 인용은 모두 이 파일로 실행한 결과다.

```rust
use exercise::{rect_area, rect_perimeter};

/// 가로 3, 세로 4인 직사각형의 넓이는 12다
#[test]
fn area_of_3_by_4() {
    assert_eq!(rect_area(3, 4), 12);
}

/// 가로 3, 세로 4인 직사각형의 둘레는 14다
#[test]
fn perimeter_of_3_by_4() {
    assert_eq!(rect_perimeter(3, 4), 14);
}

/// 정사각형의 둘레는 한 변의 4배다
#[test]
fn perimeter_of_square() {
    let side = 5;
    println!("side = {side}");
    assert_eq!(rect_perimeter(side, side), side * 4, "한 변이 {side}인 정사각형");
}
```

- `use exercise::{rect_area, rect_perimeter};`: 크레이트 `exercise`에서 두 함수를 가져온다. 하나만 가져올 때는 `use exercise::rect_area;`처럼 중괄호 없이 쓴다. 크레이트 이름은 `Cargo.toml`의 패키지 이름이다(이름에 `-`가 있으면 `_`로 바꾸어 쓴다).
- `#[test]`: 바로 아래 함수가 테스트라는 표시다. 테스트 함수는 인자를 받지 않는다. 일반 빌드에서는 무시되고 테스트 빌드에서만 수집된다.
- `/// ...`: 문서 주석이다. Rust 자체에서는 다음 항목에 대한 설명일 뿐 실행에 영향이 없다. 이 플랫폼은 이 한 줄을 결과 화면의 테스트 이름으로 쓴다(뒤에서 설명).
- 테스트 함수 안에서는 보통의 코드(`let`, `println!`, 함수 호출)를 자유롭게 쓴다.

| 단언 | 통과 조건 | 실패 시 메시지(호스트 rustc 1.96에서 관찰) |
|---|---|---|
| `assert!(조건)` | 조건이 `true` | ``assertion failed: rect_area(1, 1) == 2``처럼 조건식의 소스가 그대로 나온다 |
| `assert!(조건, "메시지 {}", 값)` | 위와 같음 | 사용자 메시지만 나온다. 예: `넓이가 양수가 아니다: -6` |
| `assert_eq!(a, b)` | `a == b` | ``assertion `left == right` failed`` 다음 줄에 `  left: a의 값`, ` right: b의 값` |
| `assert_ne!(a, b)` | `a != b` | ``assertion `left != right` failed`` 다음 줄에 두 값 |
| `assert_eq!(a, b, "메시지 {}", 값)` | `a == b` | 첫 줄 끝에 `: 메시지`가 붙는다 |

**`left`는 첫째 인자, `right`는 둘째 인자다.** 이 이름은 매크로 호출에서의 위치일 뿐 어느 쪽이 기대값인지에 대한 정보가 없다. `assert_eq!` 문서도 두 값을 각각의 Debug 표현으로 출력한다고만 설명한다. 그래서 두 값은 `{:?}`로 찍힌 모양으로 나온다. 문자열이면 따옴표가 붙어 `left: "file-3"`처럼 보인다. 비교와 Debug 출력이 가능한 타입이어야 `assert_eq!`를 쓸 수 있는데, 그 조건이 무엇인지는 R08(트레이트)에서 다룬다.

단언 매크로는 테스트 전용이 아니다. `main` 안에 써도 같은 검사를 하고 실패하면 같은 메시지로 panic한다. 이 강의의 예제가 이 성질을 이용한다.

### JUnit의 assertEquals와 인자 관례의 차이

JUnit의 `assertEquals(expected, actual)`은 **API가 첫째 인자를 기대값으로 정해 두었다.** 그래서 메시지가 `expected: <3600> but was: <1203>`처럼 기대값과 실제값을 구분해 말한다. 인자 순서를 바꿔 쓰면 메시지가 거꾸로 된다는 점을 [경계값 사고와 단위 테스트 읽고 쓰기](lesson:J04-L06)에서 보았다.

Rust의 `assert_eq!(left, right)`는 두 인자를 대칭으로 다룬다. 통과 여부는 순서와 무관하고, 메시지도 `left`와 `right`라는 중립적인 이름만 쓴다. The Rust Programming Language의 테스트 장도 Rust에서는 기대값과 실제값을 어느 쪽에 써도 된다고 설명한다. 대신 **어느 쪽이 기대값인지는 테스트 코드를 봐야 안다.** 이 저장소의 Rust 공개 테스트(예: R04 단원 문제)는 `assert_eq!(함수 호출, 기대값)`처럼 실제값을 왼쪽, 기대값을 오른쪽에 쓰고 있다. 그러나 이것은 작성 관례일 뿐 문법이 강제하는 것이 아니므로, 실패 메시지를 읽을 때마다 패닉 위치의 줄을 열어 어느 쪽이 함수 호출인지 확인하는 습관을 들인다. 같은 결함을 두 순서로 검사한 X03과 X04가 이 차이를 보여 준다.

### #[should_panic] 개요

"이 입력에서는 panic해야 한다"를 검사할 때는 `#[test]` 아래에 `#[should_panic]`을 붙인다. 이 테스트는 panic하면 통과, panic하지 않으면 실패다.

```rust
/// 0명으로 나누면 panic해야 한다
#[test]
#[should_panic]
fn divide_by_zero_people_panics() {
    per_person(100, 0);
}
```

호스트에서 실행하면 결과 줄이 `test divide_by_zero_people_panics - should panic ... ok`처럼 표시되었다. panic하지 않는 함수에 붙이면 실패하면서 `note: test did not panic as expected`가 나온다. `#[should_panic(expected = "divide by zero")]`처럼 쓰면 panic 메시지에 그 문자열이 들어 있어야 통과한다. 이 과정에서 panic을 요구하는 문제는 드물고, 실패를 값으로 돌려주는 방법(R07)을 배운 뒤에는 더 드물다.

### 단위 테스트 모듈 개요

같은 파일 안에 테스트를 두는 형태는 다음과 같다. `#[cfg(test)]`는 테스트 빌드일 때만 이 모듈을 컴파일하라는 표시이고, `use super::*;`는 바깥(이 파일)의 항목을 모두 가져온다는 뜻이다.

```rust
#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn area_inside_crate() {
        assert_eq!(rect_area(2, 5), 10);
    }
}
```

단위 테스트는 비공개 함수도 검사할 수 있고 통합 테스트는 공개된 것만 검사할 수 있다는 것이 핵심 차이다. 모듈의 의미는 R12에서 다룬다. 이 플랫폼의 단위 테스트 문제는 제출하는 `src/lib.rs` 안에 `#[cfg(test)]` 테스트를 넣지 않는 것을 규약으로 하고, 채점은 `tests/` 쪽의 공개·평가 테스트로만 한다.

### cargo test 명령의 형태

| 명령 | 하는 일 |
|---|---|
| `cargo test` | 모든 테스트를 빌드하고 실행한다 |
| `cargo test perimeter` | 이름에 `perimeter`가 **들어 있는** 테스트만 실행한다. 나머지는 `filtered out`으로 센다 |
| `cargo test --test basic` | 통합 테스트 파일 `tests/basic.rs`만 실행한다 |
| `cargo test -- --nocapture` | 통과한 테스트의 `println!` 출력도 감추지 않고 바로 보여 준다 |
| `cargo test -- --test-threads=1` | 테스트를 한 번에 하나씩 차례로 실행한다 |

`--` 앞의 인자는 cargo가 받고, `--` 뒤의 인자는 cargo가 만든 테스트 실행 파일에 그대로 넘어간다. `--nocapture`와 `--test-threads`는 테스트 실행 파일(테스트 하네스)의 옵션이므로 `--` 뒤에 쓴다. 이름 필터와 함께 쓸 수도 있다(`cargo test square -- --nocapture`).

## 동작 원리

### 테스트 작성부터 실패 해석까지

```mermaid
flowchart TB
  W["테스트 작성: tests/basic.rs의 #[test] 함수와 단언"] --> C["cargo test 실행"]
  C --> B1["테스트용 빌드: 라이브러리, 단위 테스트 실행 파일, 통합 테스트 실행 파일"]
  B1 -->|"컴파일 오류"| CE["진단 읽기: 이름, pub, 시그니처 확인"]
  CE --> FIX["src/lib.rs 수정"]
  B1 --> H["테스트 하네스: #[test] 함수를 모아 스레드에서 실행, 출력 캡처"]
  H --> R{"테스트마다 panic 여부"}
  R -->|"panic 없음"| OK["test 이름 ... ok"]
  R -->|"panic"| NG["test 이름 ... FAILED"]
  NG --> F["failures 블록: panic 위치, 메시지, left와 right, 캡처된 출력"]
  F --> RD["테스트 코드의 그 줄에서 어느 쪽이 기대값인지 확인"]
  RD --> HY["입력과 두 값의 차이로 가설 세우기"]
  HY --> FIX
  FIX --> C
  OK --> SUM["test result 요약 줄"]
  NG --> SUM
```

### cargo test가 하는 일

1. **테스트용 빌드.** cargo는 `test` 프로필로 빌드한다. 출력의 ``Finished `test` profile [unoptimized + debuginfo]``가 그 표시이며, 최적화 없이 디버그 정보를 넣는 dev 프로필과 같은 설정이다([Cargo 프로젝트 구조와 명령](lesson:R01-L02)의 프로필 참고). 라이브러리 패키지라면 (1) 라이브러리 자체, (2) `src/lib.rs`를 테스트 모드로 다시 컴파일한 단위 테스트 실행 파일, (3) `tests/`의 파일마다 하나씩 통합 테스트 실행 파일을 만든다. 문서 주석 안의 코드 예시를 검사하는 문서 테스트(Doc-tests)도 함께 돌린다.
2. **테스트 하네스.** 테스트 모드로 컴파일하면 컴파일러가 `#[test]` 함수를 모두 모으고, 그것들을 실행하는 `main`을 대신 만들어 넣는다. 이 실행기를 테스트 하네스라고 한다. 그래서 테스트 파일에는 `main`이 없다. JUnit 실행기가 `@Test` 메서드를 찾아 호출하던 일을 Rust는 컴파일 단계에서 실행 파일 안에 넣는 셈이다.
3. **병렬 실행과 격리.** 하네스는 각 테스트를 별도의 스레드에서 실행하고, 기본적으로 여러 테스트를 동시에 실행한다. 한 테스트가 panic해도 그 스레드만 끝나고 나머지 테스트는 계속 실행된다. 동시에 실행되므로 `test 이름 ... ok` 줄의 순서는 실행할 때마다 달라질 수 있다. 호스트에서 같은 테스트를 두 번 실행했더니 한 번은 `area_of_3_by_4`, 한 번은 `perimeter_of_square`가 먼저 출력되었다. `--test-threads=1`로 실행하면 하나씩 차례로 실행되고, 호스트에서는 이름의 알파벳 순서로 출력되었다.
4. **출력 캡처.** 하네스는 테스트 안의 `println!` 출력을 가로채 보관한다. 통과한 테스트의 출력은 버리고, 실패한 테스트의 출력은 실패 보고에 함께 보여 준다. 화면에 테스트 결과 줄이 뒤섞이지 않게 하기 위해서다. `--nocapture`는 이 캡처를 끈다.
5. **실행 순서와 중단.** cargo는 단위 테스트 실행 파일, 통합 테스트 실행 파일들, 문서 테스트 순서로 돌린다. 어느 실행 파일에서 실패가 나면 기본적으로 그다음 실행 파일은 돌리지 않고 멈춘다(cargo 문서의 `--no-fail-fast` 옵션 설명). 아래 실패 출력에 `Doc-tests` 부분이 없는 이유다. 실행되지 않은 테스트는 실패한 것이 아니라 결과가 없는 것이다.

### 실패 출력의 구조

`rect_perimeter`를 `width + height * 2`로 잘못 구현하고, 위의 `tests/basic.rs`(넓이 테스트 하나와 둘레 테스트 둘)로 호스트의 cargo 1.96(Windows)으로 `cargo test`를 실행한 출력이다. 첫 줄의 패키지 경로는 줄여 적었다. 실행 파일 이름 끝의 해시(`-51c7905cb454291b`), 스레드 번호(`(2544)`), 걸린 시간은 환경과 실행마다 달라진다. Windows라서 경로 구분자가 `\`이고 실행 파일에 `.exe`가 붙는다.

```text
   Compiling exercise v0.1.0 (패키지 경로)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.76s
     Running unittests src\lib.rs (target\debug\deps\exercise-21013b35631252a4.exe)

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

     Running tests\basic.rs (target\debug\deps\basic-51c7905cb454291b.exe)

running 3 tests
test area_of_3_by_4 ... ok
test perimeter_of_3_by_4 ... FAILED
test perimeter_of_square ... FAILED

failures:

---- perimeter_of_3_by_4 stdout ----

thread 'perimeter_of_3_by_4' (2544) panicked at tests\basic.rs:12:5:
assertion `left == right` failed
  left: 11
 right: 14
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace

---- perimeter_of_square stdout ----
side = 5

thread 'perimeter_of_square' (29844) panicked at tests\basic.rs:20:5:
assertion `left == right` failed: 한 변이 5인 정사각형
  left: 15
 right: 20


failures:
    perimeter_of_3_by_4
    perimeter_of_square

test result: FAILED. 1 passed; 2 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

error: test failed, to rerun pass `--test basic`
```

| 부분 | 읽는 법 |
|---|---|
| `Running unittests src\lib.rs` | 단위 테스트 실행 파일. 이 패키지에는 `#[cfg(test)]` 테스트가 없어서 `running 0 tests`다 |
| `Running tests\basic.rs` | 통합 테스트 파일 하나에 해당하는 실행 파일. 파일마다 이 묶음이 하나씩 나온다 |
| `running 3 tests` | 이 실행 파일이 실행할 테스트 수 |
| `test 이름 ... ok` / `FAILED` | 테스트별 결과. 이름은 함수 이름이다. 순서는 실행마다 달라질 수 있다 |
| `failures:` 아래 `---- 이름 stdout ----` | 실패한 테스트마다 하나. 그 테스트가 출력한 내용(`side = 5`)과 panic 메시지가 들어 있다 |
| `panicked at tests\basic.rs:12:5` | panic이 일어난 곳. 단언이 실패했다면 **테스트 파일의 단언 줄**이다 |
| `left: 11`, `right: 14` | 단언의 첫째 인자와 둘째 인자의 값 |
| 두 번째 `failures:` 목록 | 실패한 테스트 이름만 모은 목록 |
| `test result: FAILED. 1 passed; 2 failed; ...` | 이 실행 파일의 요약. `ignored`는 건너뛰도록 표시된 테스트, `filtered out`은 이름 필터로 제외된 테스트 수다 |
| ``error: test failed, to rerun pass `--test basic` `` | cargo의 안내. 이 파일만 다시 돌리는 방법을 알려 준다 |

**읽는 순서.** 맨 아래 `test result` 줄로 몇 개가 실패했는지 보고, `failures:` 목록에서 실패한 이름을 확인한 뒤, 블록 하나씩 다음을 한다. ① `panicked at`의 파일과 줄을 열어 어떤 호출을 검사했는지 본다. 12번째 줄은 `assert_eq!(rect_perimeter(3, 4), 14);`이다. ② 어느 쪽이 함수 호출인지 확인한다. 왼쪽이 호출이므로 `left: 11`이 실제값, `right: 14`가 기대값이다. ③ 입력과 두 값의 관계에서 가설을 세운다. 가로 3, 세로 4에서 14를 기대했는데 11이 나왔다. 11 = 3 + 4 × 2이므로 덧셈보다 곱셈을 먼저 계산해 괄호가 빠졌다는 가설이 나온다. 두 번째 실패(5, 5에서 기대 20, 실제 15 = 5 + 5 × 2)가 같은 가설을 뒷받침한다. 실패 두 개가 하나의 결함에서 나온 것이다.

`panicked at`이 가리키는 곳은 **결함이 있는 곳이 아니라 결함이 드러난 곳**이다. 단언이 실패하면 위치는 테스트 파일의 단언 줄이고, 고칠 곳은 `src/lib.rs`다. 반대로 테스트 대상 함수 안에서 panic이 나면 위치가 `src/lib.rs`를 가리킨다. 호스트에서 본문이 `todo!("구현하세요")`인 함수를 테스트했더니 `panicked at src\lib.rs:3:5:`와 `not yet implemented: 구현하세요`가 나왔고, 0으로 나누는 함수는 `attempt to divide by zero`와 함께 그 나눗셈이 있는 `src\lib.rs`의 줄을 가리켰다.

### 이름 필터, 캡처 끄기, 순차 실행의 출력

`cargo test perimeter`를 같은 결함 구현에 실행하면 통합 테스트 실행 파일에서 둘레 테스트 두 개만 실행되고 요약 줄이 `test result: FAILED. 0 passed; 2 failed; 0 ignored; 0 measured; 1 filtered out; finished in 0.00s`로 바뀌었다. 이름에 `perimeter`가 없는 `area_of_3_by_4`가 `1 filtered out`으로 세어졌다. 필터는 이름의 일부와 맞으면 되므로 고친 함수와 관련된 테스트만 빠르게 다시 돌릴 때 쓴다.

`cargo test square -- --nocapture`의 통합 테스트 부분은 다음과 같았다.

```text
running 1 test
side = 5

thread 'perimeter_of_square' (34152) panicked at tests\basic.rs:20:5:
assertion `left == right` failed: 한 변이 5인 정사각형
  left: 15
 right: 20
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
test perimeter_of_square ... FAILED

failures:

failures:
    perimeter_of_square

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 2 filtered out; finished in 0.00s
```

캡처를 끄자 `side = 5`와 panic 메시지가 실행되는 순간 곧바로 출력되었고, `test ... FAILED` 줄은 그 뒤에 나왔다. 실패 블록은 비어 있다. 이미 출력했기 때문이다. 여러 테스트를 `--nocapture`로 동시에 돌리면 테스트들의 출력이 뒤섞일 수 있으므로 필터로 하나만 고르거나 `--test-threads=1`과 함께 쓴다. `--test-threads=1`은 파일이나 전역 상태를 함께 쓰는 테스트가 서로 간섭할 때도 쓴다.

### 이 플랫폼에서 Rust 단위 테스트 문제가 채점되는 방식

`docs/EXERCISE_SPEC.md`, `docs/TEST_SPEC.md`와 채점기 소스에서 확인한 내용이다.

- 학습자가 편집하는 파일은 `src/lib.rs`다. 패키지 이름이 `exercise`인 에디션 2024 라이브러리 크레이트이고, `Cargo.toml`은 채점기가 만든다. 그래서 테스트는 언제나 `use exercise::함수이름;`으로 시작한다.
- 공개 테스트 `tests/public/basic.rs`는 채점할 때 `tests/public_basic.rs`로, 평가 테스트 `tests/hidden/edge.rs`는 `tests/hidden_edge.rs`로 배치되어 각각 통합 테스트 실행 파일이 된다. 실패 메시지의 위치가 `tests/public_basic.rs:12:5`처럼 나오는 이유다.
- 채점은 세 단계다. ① `cargo build`로 제출한 `src/lib.rs`만 컴파일한다. 여기서 실패하면 결과는 `컴파일 오류`다. ② 테스트 파일을 넣고 테스트까지 컴파일한다(`cargo test --no-run`). 제출 코드는 컴파일되는데 여기서 실패하면 `컴파일 오류 (테스트 코드와 함께 컴파일하는 단계)`라는 제목과 "테스트가 요구하는 이름·시그니처와 맞지 않는다"는 안내가 나온다. ③ 통합 테스트 실행 파일마다 `--test-threads=1`로 실행하고 출력을 해석한다.
- 결과 목록의 테스트 이름은 테스트 함수 바로 위의 `///` 한국어 설명이다. 설명이 없으면 함수 이름이 그대로 쓰인다. 실패한 행을 펼치면 위 출력의 `---- 이름 stdout ----` 블록 내용, 즉 캡처된 출력과 panic 메시지와 두 값이 표시된다. 백트레이스 안내 줄(`note: run with ...`)은 빠진다.
- `공개 테스트 실행`은 공개 테스트만, `제출`은 공개와 평가 테스트를 모두 실행한다. 평가 테스트는 이름과 메시지가 가려지고 통과 여부만 보인다([플랫폼에서 실행하고 테스트 결과 읽기](lesson:J01-L04)에서 본 규칙과 같다).

앞의 결함 구현과 테스트를 임시 문제로 만들어 플랫폼의 채점기로 공개 테스트만 채점한 결과는 다음과 같았다. 점수는 `33점`, `테스트 1/3 통과`였다.

| 상태 | 테스트 이름 | 메시지(`자세히`를 누르면 보임) |
|---|---|---|
| `통과` | 가로 3, 세로 4인 직사각형의 넓이는 12다 | 없음 |
| `실패` | 가로 3, 세로 4인 직사각형의 둘레는 14다 | `thread 'perimeter_of_3_by_4' (153) panicked at tests/public_basic.rs:12:5:` 다음 줄에 ``assertion `left == right` failed``, `  left: 11`, ` right: 14` |
| `실패` | 정사각형의 둘레는 한 변의 4배다 | `side = 5`, 빈 줄, `thread 'perimeter_of_square' (154) panicked at tests/public_basic.rs:20:5:` 다음 줄에 ``assertion `left == right` failed: 한 변이 5인 정사각형``, `  left: 15`, ` right: 20` |

같은 임시 문제에서 `rect_area`의 이름을 `area`로 바꾼 코드를 채점했더니 결과는 `컴파일 오류 (테스트 코드와 함께 컴파일하는 단계)`였고, 출력은 안내 문장 다음에 ``error[E0432]: unresolved import `exercise::rect_area` ``와 위치 `tests/public_basic.rs:1:16`, 라벨 ``no `rect_area` in the root``였다. 호스트에서 `pub`을 지웠을 때는 ``error[E0603]: function `rect_area` is private``가 났다. 둘 다 내 코드의 계산이 틀린 것이 아니라 **테스트와의 약속(이름, 공개 여부, 시그니처)**이 어긋났다는 뜻이다.

### 공개 테스트를 읽고 요구사항 역추적하기

단위 테스트 문제의 `공개 테스트` 탭에는 공개 테스트 파일의 소스 코드가 표시된다. 이것은 명세를 보완하는 **실행 가능한 예시 모음**이다. 다음 순서로 읽는다.

1. **`use` 줄**에서 구현해야 할 함수의 목록을 얻는다. 이름은 철자까지 정확히 맞아야 한다.
2. **`///` 줄**마다 그 테스트가 확인하는 요구사항을 한 문장으로 얻는다. 결과 화면의 테스트 이름도 이 문장이다.
3. **단언마다** "어떤 인자로 호출하면 어떤 값을 기대하는가"를 한 행씩 표로 옮긴다. 어느 쪽이 기대값인지는 호출이 어느 쪽에 있는지로 판단한다.
4. 표의 행들을 비교해 규칙을 추론하고, 그 규칙이 문제 명세의 문장과 일치하는지 확인한다. 명세가 우선이다. 테스트는 명세의 일부 사례일 뿐이다.
5. 공개 테스트가 다루지 않은 경우(0, 음수, 경계)는 평가 테스트가 확인한다고 가정하고 명세에서 찾아 직접 점검한다.

앞의 `tests/basic.rs`라면 다음 표가 나온다.

| 테스트 설명 | 호출 | 기대 |
|---|---|---|
| 가로 3, 세로 4인 직사각형의 넓이는 12다 | `rect_area(3, 4)` | `12` |
| 가로 3, 세로 4인 직사각형의 둘레는 14다 | `rect_perimeter(3, 4)` | `14` |
| 정사각형의 둘레는 한 변의 4배다 | `rect_perimeter(5, 5)` | `20` |

이 표만으로도 "둘레는 두 변의 합의 두 배"라는 규칙을 세울 수 있고, 구현한 식에 (3, 4)와 (5, 5)를 넣어 손으로 계산해 본 뒤 제출 전에 `공개 테스트 실행`으로 확인한다.

## 실행 예제

{{example:R01-L05-X01}}

두 함수는 단위 테스트 문제의 시작 코드가 주는 것과 같은 모양의 `pub fn`이다. `rect_area`의 본문은 세미콜론 없는 식 `width * height` 하나이고, 그 값이 그대로 반환값이 되었다. `main`의 단언 네 개는 테스트 함수 안에서 하는 일과 같다. 네 단언이 모두 참이라 아무 출력 없이 지나갔고, 그다음 `println!`이 실행되어 첫 줄이 나왔다. 단언은 통과하면 흔적을 남기지 않는다는 점이 중요하다. 테스트 결과에서 `ok` 외에 아무것도 보이지 않는 이유다. 두 번째 단언처럼 메시지를 붙여도 통과하면 메시지는 쓰이지 않는다. 마지막 두 줄은 같은 호출의 값을 직접 출력해 단언이 무엇을 비교했는지 눈으로 확인한 것이다.

{{example:R01-L05-X02}}

테스트가 실패했을 때 "기대값과 실제값을 나란히 놓고 본다"는 작업을 출력으로 해 본 예제다. `pages_needed`는 물건 `items`개를 한 쪽에 `per_page`개씩 담을 때 필요한 쪽 수를 올림으로 구하고, `pages_naive`는 정수 나눗셈만 한다. Rust의 정수 나눗셈은 0 쪽으로 버리므로 나머지가 있으면 한 쪽이 모자란다. 표를 보면 9개를 3개씩(나머지 없음)과 0개는 두 구현이 모두 맞고, 10개를 3개씩과 1개를 5개씩(나머지 있음)에서만 `naive`가 `false`다. 실패하는 입력과 통과하는 입력을 나란히 놓으면 "나머지가 있을 때만 틀린다"는 공통점이 보인다. 공개 테스트 하나만 실패할 때도 같은 방식으로, 통과한 테스트와 실패한 테스트의 입력이 무엇이 다른지를 먼저 본다. 이 예제의 `show`처럼 `->`가 없는 함수는 값을 돌려주지 않고 출력만 하는 함수다.

## 오류 예제

{{example:R01-L05-X03}}

첫 단언 `pages_needed(9, 3) == 3`은 통과해 `9개를 3개씩: 통과`가 출력되었다. 두 번째 단언에서 panic했고 표준 오류에는 다음이 나왔다.

```text
thread 'main' (78) panicked at src/main.rs:11:5:
assertion `left == right` failed: 10개를 3개씩 담으면 4쪽
  left: 3
 right: 4
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
```

테스트 하네스 밖이라 스레드 이름이 `'main'`이지만 나머지 모양은 `cargo test`의 실패 블록과 같다. 11번째 줄의 단언은 `assert_eq!(pages_needed(10, 3), 4, ...)`이므로 `left: 3`이 함수가 돌려준 값, `right: 4`가 기대값이다. 사용자 메시지가 첫 줄 끝에 붙어 어떤 상황을 검사하던 중인지 알려 준다. 9개는 통과하고 10개는 실패했다는 사실, 그리고 실제값이 기대값보다 정확히 1 작다는 사실에서 "나머지가 있을 때 한 쪽을 더하지 않았다"는 가설이 나온다. 단언이 실패하면 그 뒤의 코드는 실행되지 않으므로 마지막 `println!`은 출력되지 않았다. 테스트 함수 안에서도 마찬가지로 첫 번째로 실패한 단언에서 그 테스트가 끝나고, 같은 테스트의 뒤쪽 단언은 검사되지 않는다.

{{example:R01-L05-X04}}

같은 결함을 JUnit의 `assertEquals(expected, actual)` 순서로 검사했다. 출력은 다음과 같다.

```text
thread 'main' (77) panicked at src/main.rs:9:5:
assertion `left == right` failed
  left: 4
 right: 3
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
```

X03과 값이 좌우로 바뀌었다. 판정은 똑같이 실패지만, 메시지만 보고 "왼쪽이 실제값"이라고 가정한 사람은 "함수가 4를 돌려주는데 3이 기대된다"고 거꾸로 읽게 된다. `left`와 `right`는 기대값·실제값과 아무 관계가 없는 위치 이름이라는 것, 그래서 9번째 줄을 열어 `expected`가 첫째 인자라는 것을 확인해야 올바르게 읽을 수 있다는 것이 이 예제의 요점이다. JUnit은 API가 인자의 역할을 정해 두었기 때문에 메시지만 보고 읽을 수 있었지만, Rust에서는 테스트 코드가 함께 있어야 메시지가 완성된다.

{{example:R01-L05-X05}}

플랫폼에서 실행한 컴파일러 출력은 다음과 같다.

```text
error[E0308]: mismatched types
 --> src/main.rs:1:51
  |
1 | pub fn pages_needed(items: i64, per_page: i64) -> i64 {
  |        ------------                               ^^^ expected `i64`, found `()`
  |        |
  |        implicitly returns `()` as its body has no tail or `return` expression
2 |     // 마지막 식 뒤에 세미콜론을 붙였다
3 |     (items + per_page - 1) / per_page;
  |                                      - help: remove this semicolon to return this value

For more information about this error, try `rustc --explain E0308`.
```

주 라벨(`^^^`)은 반환 타입 `i64`를 가리키며 "`i64`를 기대했는데 `()`를 찾았다"고 말한다. `()`는 "값 없음"을 뜻하는 타입이다(R02-L04에서 다룬다). 보조 라벨은 함수 이름 아래에서 "본문에 마지막 식(tail)이나 `return`이 없어서 `()`를 돌려준다"고 이유를 설명하고, help는 3번째 줄 끝의 세미콜론을 지우라고 제안한다. 이 제안은 의도와 일치하므로 그대로 적용한다. 단위 테스트 문제에서 함수를 처음 완성할 때 가장 흔하게 만나는 컴파일 오류다. 이때 결과 화면은 테스트를 하나도 실행하지 않은 `컴파일 오류`이므로, 진단부터 고쳐야 테스트 결과를 볼 수 있다.

## 흔한 오해와 실패 원인

**"`left`가 기대값이다" 또는 "`right`가 기대값이다".** 둘 다 아니다. `left`는 첫째 인자, `right`는 둘째 인자일 뿐이다(X03, X04). 이 저장소의 공개 테스트는 대개 함수 호출을 왼쪽에 두지만, 메시지를 읽을 때는 항상 panic 위치의 줄을 열어 확인한다.

**"`panicked at`이 가리키는 줄을 고치면 된다."** 단언이 실패한 경우 그 줄은 테스트 파일의 단언이다. 테스트 파일은 수정 대상이 아니고(플랫폼에서 편집해 제출하는 파일은 `src/lib.rs`뿐이다), 고칠 곳은 `src/lib.rs`다. 위치가 `src/lib.rs`를 가리키는 경우는 함수 안에서 panic이 난 경우(`todo!()`, 0으로 나누기 등)다.

**"테스트 안의 `println!`이 안 보이니 그 줄이 실행되지 않았다."** 통과한 테스트의 출력은 하네스가 캡처해 버린다. 실패한 테스트의 출력은 실패 블록에 나온다. 통과한 테스트의 출력까지 보려면 `-- --nocapture`를 쓴다.

**"테스트는 파일에 적힌 순서대로 실행된다."** 기본은 병렬 실행이라 순서가 정해지지 않는다. 한 테스트의 결과가 다른 테스트에 영향을 주도록 쓰면 실행할 때마다 결과가 달라질 수 있다. 테스트는 서로 독립적으로 쓴다.

**"cargo test가 멈췄으니 뒤의 테스트도 모두 실패했다."** 실패한 실행 파일 다음의 실행 파일은 기본적으로 실행되지 않는다. 결과가 없을 뿐 실패한 것이 아니다. 모두 보고 싶으면 `cargo test --no-fail-fast`를 쓴다.

**"공개 테스트를 모두 통과하면 정답이다."** 평가 테스트는 공개 테스트가 다루지 않는 경계와 예외를 검사한다. 공개 테스트의 입력에만 맞춘 코드(특정 입력이면 특정 값을 반환하는 식)는 평가에서 실패한다. 규칙을 명세에서 찾아 구현한다.

**"시그니처는 내가 편한 대로 바꿔도 된다."** 테스트는 시작 코드의 이름, 매개변수 타입, 반환 타입, `pub`을 전제로 컴파일된다. 하나라도 바꾸면 `컴파일 오류 (테스트 코드와 함께 컴파일하는 단계)`가 나고 테스트는 하나도 실행되지 않는다(E0432, E0603, 타입이 맞지 않으면 E0308 등).

## 실무 적용과 한계

- **지속적 통합.** 실무의 Rust 프로젝트는 코드를 올릴 때마다 CI 서버에서 `cargo test`를 실행한다. 로그에서 이 강의의 실패 블록을 읽는 방법이 그대로 쓰인다. 로컬에서는 이름 필터로 고친 부분의 테스트만 빠르게 돌리고, 올리기 전에 전체를 돌린다.
- **공개 API를 검사하는 통합 테스트.** 라이브러리를 만들 때 통합 테스트는 "사용자가 실제로 쓰는 방식"으로 API를 호출해 본다. 공개하지 말아야 할 내부 함수를 테스트하려고 `pub`을 붙이는 대신 단위 테스트 모듈을 쓴다. 두 방식의 배치와 모듈 구조는 R12에서 다룬다.
- **메시지를 붙이는 습관.** `assert_eq!(실제, 기대, "입력 {}일 때", x)`처럼 상황을 설명하는 메시지를 붙이면 실패 블록만 보고도 어떤 사례인지 알 수 있다. 특히 한 테스트 안에서 여러 입력을 검사할 때 유용하다.
- **디버그 빌드에서 돈다는 점.** 테스트는 최적화하지 않은 빌드로 실행되므로 정수 오버플로 검사가 켜져 있다. 같은 코드가 release 빌드에서 다르게 동작할 수 있는데, 그 차이는 R02-L03에서 다룬다.
- **한계: 테스트는 준비한 입력만 보증한다.** 통과는 "이 입력들에서 맞다"는 뜻이지 모든 입력에서 맞다는 증명이 아니다.
- **한계: 출력 형식은 구현 세부사항이다.** `test 이름 ... ok`, `left:`/`right:` 줄, 스레드 번호 표시 같은 형식은 현재 cargo와 테스트 하네스의 출력이며 버전에 따라 바뀔 수 있다. 이 강의의 인용은 1.96 기준이다. 단언의 의미(첫째와 둘째 인자의 비교, 실패 시 panic)는 표준 라이브러리 문서가 정하는 동작이다.

## 자기 설명 확인 문제

**Q1.** JUnit의 실패 메시지 `expected: <4> but was: <3>`은 메시지만으로 기대값과 실제값을 알 수 있는데, Rust의 `left: 3`, `right: 4`는 왜 테스트 코드를 함께 봐야 하는가?

<details><summary>모범 설명 보기</summary>

JUnit의 `assertEquals`는 API 자체가 첫째 인자를 기대값, 둘째 인자를 실제값으로 정해 두었고 메시지도 그 역할 이름으로 출력한다. Rust의 `assert_eq!`는 두 인자를 대칭으로 비교할 뿐 역할을 정하지 않는다. `left`와 `right`는 매크로 호출에서의 위치 이름이므로, 어느 쪽에 함수 호출(실제값)이 있고 어느 쪽에 리터럴(기대값)이 있는지는 panic 위치가 가리키는 단언 줄을 열어 봐야 알 수 있다. 순서를 바꿔 쓴 X04에서는 같은 결함이 `left: 4`, `right: 3`으로 나와 메시지만 보고 읽으면 거꾸로 해석하게 된다.

</details>

**Q2.** 둘레 테스트가 실패하며 `panicked at tests/public_basic.rs:12:5`가 나왔다. 왜 이 줄을 고치면 안 되며, 고칠 곳은 어떻게 찾는가? 위치가 `src/lib.rs`로 나오는 경우는 언제인가?

<details><summary>모범 설명 보기</summary>

단언 매크로는 조건이 거짓일 때 그 자리에서 panic하므로 위치는 실패를 감지한 단언 줄, 즉 테스트 파일이다. 테스트는 기대 동작의 기준이고 플랫폼에서 제출하는 파일은 `src/lib.rs`뿐이다. 고칠 곳은 그 단언이 호출한 함수의 구현이다. 단언 줄에서 호출한 함수와 인자를 확인하고, 두 값의 차이에서 가설을 세운 뒤 `src/lib.rs`의 해당 함수를 본다. 위치가 `src/lib.rs`로 나오는 것은 단언에 도달하기 전에 함수 안에서 panic한 경우다. 본문이 `todo!()`인 채로 호출되었거나 0으로 나누는 연산이 있으면 그 줄이 위치로 나온다.

</details>

**Q3.** 테스트 함수 안에 `println!("중간값 = {}", x);`를 넣었는데 `cargo test` 결과에 보이지 않았다. 왜 그런가? 테스트가 실패했다면 어떻게 달라지며, 통과한 테스트의 출력을 보려면 무엇을 하는가?

<details><summary>모범 설명 보기</summary>

테스트 하네스는 여러 테스트를 동시에 실행하므로 출력이 뒤섞이지 않도록 각 테스트의 표준 출력을 가로채 보관한다. 통과한 테스트의 보관된 출력은 버리고, 실패한 테스트의 출력은 `---- 이름 stdout ----` 블록에 panic 메시지와 함께 보여 준다. 그래서 실패했다면 그 블록에서 `중간값 = ...`을 볼 수 있다. 플랫폼도 이 블록 내용을 실패 메시지로 표시한다. 통과한 테스트의 출력까지 보려면 `cargo test -- --nocapture`로 캡처를 끈다. 이때 여러 테스트의 출력이 섞일 수 있으므로 이름 필터나 `--test-threads=1`을 함께 쓴다.

</details>

**Q4.** `src/lib.rs`는 컴파일되는데 결과가 `컴파일 오류 (테스트 코드와 함께 컴파일하는 단계)`로 나왔다. 무엇이 어긋났다는 뜻이며, 어떤 오류 코드들이 대표적인가?

<details><summary>모범 설명 보기</summary>

플랫폼은 제출 코드만 먼저 컴파일하고, 성공하면 테스트 파일을 넣어 함께 컴파일한다. 두 번째 단계에서 실패했다면 내 코드 자체는 문법과 타입이 맞지만 테스트가 기대하는 약속과 다르다는 뜻이다. 함수 이름이 다르면 `use exercise::이름;`이 이름을 찾지 못해 E0432(unresolved import)가 나고, `pub`이 빠지면 E0603(private)이 나며, 매개변수나 반환 타입이 다르면 테스트 쪽 호출에서 타입 불일치(E0308 등)가 난다. 계산 논리를 볼 단계가 아니라 시작 코드와 명세의 시그니처로 되돌려야 한다.

</details>

**Q5.** 공개 테스트에 `assert_eq!(f(10, 3), 4);`와 `assert_eq!(f(9, 3), 3);`만 있다. 이 두 단언에서 어떤 규칙을 추론할 수 있고, 왜 그것만으로 구현을 확정하면 위험한가?

<details><summary>모범 설명 보기</summary>

함수 호출이 왼쪽에 있으므로 오른쪽이 기대값이다. (10, 3)에서 4, (9, 3)에서 3이므로 "첫째 값을 둘째 값으로 나눈 몫을 올림한다"는 규칙이 두 사례를 설명한다. 그러나 "몫에 나머지를 더한다"(10 / 3 + 10 % 3 = 4, 9 / 3 + 9 % 3 = 3)나 "첫째 값에 2를 더한 뒤 둘째 값으로 나눈다"((10 + 2) / 3 = 4, (9 + 2) / 3 = 3)처럼 두 사례를 똑같이 설명하는 다른 규칙도 있다. 공개 테스트가 다루지 않은 입력에서는 이 규칙들이 서로 다른 값을 낸다. 예를 들어 (11, 3)에서 올림은 4, 몫에 나머지를 더하면 5이고, (11, 5)에서 올림은 3, 2를 더해 나누면 2다. 테스트는 명세의 일부 사례일 뿐이므로 규칙은 문제 명세의 문장에서 확정하고, 공개 테스트는 그 해석이 맞는지 확인하는 데 쓴다. 평가 테스트가 바로 그 경계를 검사한다.

</details>

## 관련 실습

- [R01-E03 테스트 실패 메시지를 따라 첫 함수 완성하기](exercise:R01-E03): 시그니처가 주어진 정수 계산 함수들을 `src/lib.rs`에 완성하는 단위 테스트 문제다. 먼저 `공개 테스트` 탭의 코드를 읽어 이 강의의 역추적 표를 만들고, 명세와 대조한 뒤 구현한다. `공개 테스트 실행`으로 실패한 행을 펼쳐 panic 위치의 단언을 확인하고, 어느 쪽이 기대값인지 판단해 두 값의 차이에서 가설을 세운다. 컴파일 오류가 나면 테스트 결과를 보기 전에 진단부터 고친다.

R01 단원의 강의는 여기까지다. R02부터는 거의 모든 단위 테스트 문제가 이 강의의 읽기 절차를 전제로 한다.

## 참고 자료

- [The Rust Programming Language, 11.1 How to Write Tests](https://doc.rust-lang.org/book/ch11-01-writing-tests.html): `#[test]`, `assert!`·`assert_eq!`·`assert_ne!`, 사용자 메시지, `#[should_panic]`.
- [The Rust Programming Language, 11.2 Controlling How Tests Are Run](https://doc.rust-lang.org/book/ch11-02-running-tests.html): 병렬 실행과 `--test-threads`, 출력 캡처와 `--nocapture`, 이름 필터.
- [The Rust Programming Language, 11.3 Test Organization](https://doc.rust-lang.org/book/ch11-03-test-organization.html): 단위 테스트 모듈과 `#[cfg(test)]`, `tests` 디렉터리의 통합 테스트.
- [The Cargo Book, cargo test](https://doc.rust-lang.org/cargo/commands/cargo-test.html): 명령의 옵션, `--test`, `--no-fail-fast`, `--` 뒤 인자의 전달.
- [The rustc book, Tests](https://doc.rust-lang.org/rustc/tests/index.html): 테스트 하네스가 만드는 실행 파일과 그 명령행 옵션.
- [Macro std::assert_eq](https://doc.rust-lang.org/std/macro.assert_eq.html), [Macro std::assert](https://doc.rust-lang.org/std/macro.assert.html): 단언 매크로의 정의와 실패 시 출력.

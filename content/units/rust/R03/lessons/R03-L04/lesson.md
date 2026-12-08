---
id: R03-L04
unit: R03
title: 컴파일러가 분기와 반복을 다루는 방식
order: 4
summary: 컴파일러가 match의 철저성과 도달 불가 패턴을 값 공간 계산으로 판정하는 원리, 가드가 철저성에 기여하지 않는 이유, match가 MIR의 switchInt와 LLVM의 switch를 거쳐 비교 연쇄나 점프 테이블로 낮춰지는 과정, 모든 분기가 같은 타입이어야 하는 이유와 끝나지 않는 식의 타입 !, for가 범위 위에서 동작하는 개념, 배열 인덱스의 실행 시점 경계 검사를 다룬다.
objectives:
  - 철저성 검사를 타입의 값 공간을 갈래가 덮는지 따지는 계산으로 설명하고 E0004 메시지에서 빠진 조합을 읽는다
  - 도달 불가 패턴 경고가 나오는 조건을 설명하고 가드가 붙은 갈래가 철저성 계산에 쓰이지 않는 이유를 말한다
  - match가 MIR과 LLVM IR에서 switch 계열 명령이 되고 최종 기계어 모양은 컴파일러가 고르는 구현 세부사항임을 구분한다
  - if와 match의 모든 갈래가 같은 타입이어야 하는 이유를 설명하고 E0308 메시지를 읽는다
  - 끝나지 않는 식의 타입 !가 어떤 타입 자리에도 놓일 수 있는 이유를 return, break, continue, panic!의 예로 설명한다
  - for를 카운터와 while로 풀어 쓴 형태로 설명하고 배열 인덱스의 경계 검사가 실행 시점에 일어남을 확인한다
prerequisites: [R03-L02, R03-L03]
estimated_minutes: 60
related_exercises: [R03-E04]
examples: [R03-L04-X01, R03-L04-X02, R03-L04-X03, R03-L04-X04, R03-L04-X05, R03-L04-X06]
references:
  - {title: "The Rust Reference, match expressions", url: "https://doc.rust-lang.org/reference/expressions/match-expr.html"}
  - {title: "The Rust Reference, Patterns", url: "https://doc.rust-lang.org/reference/patterns.html"}
  - {title: "The Rust Reference, Never type", url: "https://doc.rust-lang.org/reference/types/never.html"}
  - {title: "The Rust Reference, Loop expressions", url: "https://doc.rust-lang.org/reference/expressions/loop-expr.html"}
  - {title: "rustc-dev-guide, Pattern and exhaustiveness checking", url: "https://rustc-dev-guide.rust-lang.org/pat-exhaustive-checking.html"}
  - {title: "Rust 오류 코드 E0004", url: "https://doc.rust-lang.org/error_codes/E0004.html"}
  - {title: "Rust 오류 코드 E0308", url: "https://doc.rust-lang.org/error_codes/E0308.html"}
version: 1.0.0
status: published
---

## 학습 목표

이 강의를 마치면 다음을 할 수 있다.

- 철저성 검사를 "갈래들이 타입의 값 공간 전체를 덮는가"라는 계산으로 설명하고, E0004 메시지에서 빠진 조합을 읽는다.
- 도달 불가 패턴 경고가 나오는 조건을 설명하고, 가드가 붙은 갈래가 철저성 계산에서 빠지는 이유를 말한다.
- `match`가 컴파일 중간 표현(MIR)과 LLVM IR에서 분기 명령이 되고, 최종 기계어의 모양은 컴파일러와 옵션이 고르는 구현 세부사항이라는 점을 구분한다.
- `if`와 `match`의 모든 갈래가 같은 타입이어야 하는 이유를 설명하고 E0308 메시지를 읽는다.
- 끝나지 않는 식의 타입 `!`가 어떤 타입 자리에도 놓일 수 있는 이유를 `return`, `break`, `continue`, `panic!`로 설명한다.
- `for`가 범위 위에서 동작하는 방식을 카운터와 `while`로 풀어 쓴 형태로 설명하고, 배열 인덱스의 경계 검사가 실행 시점에 일어남을 확인한다.

## 선수 지식

- [match 기초](lesson:R03-L02): 리터럴, 범위, 와일드카드, 가드, 철저성 오류 E0004의 기본.
- [패턴 문법과 구조 분해](lesson:R03-L03): 패턴이 값의 모양을 적는 문법이라는 관점, 첫 일치 규칙, 반박 가능한 패턴.
- [if 표현식과 반복문](lesson:R03-L01): `if`가 값을 내는 표현식이라는 것, `loop`의 `break` 값, `a..b`와 `a..=b`.
- [소스 코드가 실행 파일이 되기까지](lesson:R01-L03): 소스가 MIR을 거쳐 LLVM으로 넘어가는 컴파일 단계의 개요.
- Java 쪽 비교로 [제어 흐름의 내부 동작과 반복 비용](lesson:J03-L04)에서 본 `tableswitch`와 `lookupswitch`.

`for`가 내부적으로 쓰는 반복자 트레이트와 `next`, `Option`은 이 강의에서 이름만 언급한다. 정식 설명은 반복자를 다루는 R11과 `Option`을 다루는 [R07 단원](unit:R07)에 있다. 여기서는 정수 카운터로 푼 동등한 형태만 쓴다.

## 개념과 배경

### 컴파일러가 해 주는 일과 언어가 약속하는 일

이 강의의 모든 내용은 한 가지 구분 위에 있다. 언어가 약속하는 것은 **의미**다. 예를 들어 "`match`는 갈래를 위에서 아래로 검사해 처음 일치하는 갈래를 실행한다", "`if`의 두 갈래는 같은 타입이다" 같은 규칙이다. 반대로 "그 의미를 기계어로 어떻게 옮길 것인가"는 컴파일러가 선택한다. 같은 소스가 컴파일러 버전, 최적화 옵션, 대상 CPU에 따라 다른 기계어가 될 수 있고, 실행 결과가 같기만 하면 어느 쪽이든 규칙에 어긋나지 않는다. 이 강의는 두 영역을 오가며 설명하므로, 각 문장이 "언어의 규칙"인지 "현재 컴파일러가 하는 일"인지 구분해서 읽어야 한다.

### 컴파일러가 분기를 미리 점검하는 이유

Java에서 `switch` 문에 `default`를 빠뜨려도 컴파일은 된다. 처리하지 않은 값이 들어오면 아무 일도 하지 않고 넘어간다. Java의 `switch` 식은 모든 경우를 덮어야 하지만, `int` 같은 열거형이 아닌 타입에서는 값을 계산하지 않고 `default`를 요구하는 규칙으로 해결한다([match 기초](lesson:R03-L02)에서 비교했다). Rust의 `match`는 한 걸음 더 나아가 값 공간을 계산해서 "어느 값이 빠졌는가"를 알려 준다. 정수 범위는 범위의 합집합으로, `bool`은 두 값으로, 튜플은 각 자리의 곱으로 계산한다. 그 결과 새 갈래를 빠뜨렸을 때 실행해 보기 전에, 그것도 빠진 값의 목록과 함께 발견한다. 이것이 철저성 검사다.

### 표현식이기 때문에 생기는 요구

`if`와 `match`는 값을 내는 표현식이다. 표현식의 타입은 컴파일 시점에 하나로 정해져야 한다. 변수 `let label = if ... { 10 } else { false };`에서 `label`이 정수인지 `bool`인지는 컴파일러가 코드를 실행하지 않고 알아야 한다. 그래서 모든 갈래가 같은 타입의 값을 내야 한다는 규칙이 생기고, "값을 내지 않고 끝나는 갈래"를 위한 예외로 끝나지 않는 식의 타입 `!`가 존재한다.

## 문법과 사용법

### 값 공간을 덮는 패턴

```rust
fn grade(score: u8) -> u8 {
    match score {
        0..=39 => 0,
        40..=69 => 1,
        70..=99 => 2,
    }
}
```

`u8`의 값은 `0`부터 `255`까지다. 위의 세 갈래는 `0..=99`만 덮으므로 [match 기초](lesson:R03-L02)의 오류 예제와 같은 E0004가 나고, 메시지는 빠진 값을 `` pattern `100_u8..=u8::MAX` not covered ``로 알려 준다. `100_u8..=u8::MAX`는 "`100`부터 `u8`의 최댓값까지"라는 뜻이다. 마지막 갈래를 `70..=255`로 넓히거나 `100..=255` 갈래를 더하면 빠진 부분이 사라진다. 이 강의의 관심은 메시지를 읽는 법이 아니라, 컴파일러가 "100부터 255까지가 빠졌다"는 사실을 어떻게 계산하는가다. 아래 동작 원리에서 다룬다.

### 가드가 있는 갈래는 덮는 것으로 치지 않는다

```rust
fn sign(n: i32) -> i32 {
    match n {
        x if x < 0 => -1,
        x if x >= 0 => 1,
    }
}
```

사람이 보면 두 조건이 모든 정수를 덮는다. 그러나 [match 기초](lesson:R03-L02)의 오류 예제에서 본 것처럼 `` `i32::MIN..=i32::MAX` not covered ``와 `match arms with guards don't count towards exhaustivity`라는 E0004로 거부된다. 덮이지 않은 값이 `i32` 전체로 보고된다는 점이 중요하다. 컴파일러에게 이 `match`는 갈래가 하나도 없는 것과 같다. 왜 그렇게 취급하는지는 아래 동작 원리에서 설명한다. 두 번째 갈래를 `x => 1`처럼 가드 없이 쓰면 해결된다. 예를 들어 `x if x < 0 => -1, x => 1,`처럼 "음수가 아니면 나머지 전부"를 가드 없는 갈래로 쓴다.

### 모든 갈래는 같은 타입이어야 한다

`match`의 한 갈래가 정수를 내고 다른 갈래가 `bool`을 내면 `` `match` arms have incompatible types ``라는 E0308이 난다. [if 표현식과 반복문](lesson:R03-L01)에서 본 `` `if` and `else` have incompatible types ``와 같은 규칙이다. 메시지는 아래 오류 예제 X05에서 읽는다. 컴파일러는 먼저 나온 갈래에서 타입의 근거를 얻고, 이후 갈래가 맞지 않으면 그 갈래를 가리킨다.

갈래가 값 대신 `()`를 내는 경우도 같은 규칙에 걸린다. `;`로 끝나는 갈래나 빈 블록은 값이 `()`다. 타입이 정해진 자리에서는 이것이 E0308이 된다. (`else`가 아예 없는 `if`는 [if 표현식과 반복문](lesson:R03-L01)에서 본 별도의 오류 E0317로 보고된다.) 다음 줄은 `else` 갈래가 빈 블록이다. `fn main()`의 둘째 줄로 두고 컴파일한 결과의 핵심은 아래와 같다.

```rust
let x: u32 = if true { 1 } else { };
```

```text
error[E0308]: mismatched types
 --> src/main.rs:2:37
  |
2 |     let x: u32 = if true { 1 } else { };
  |                                     ^^^ expected `u32`, found `()`
```

### `!` 타입과 끝나지 않는 식

`return`, `break`, `continue`, `panic!`은 값을 내지 않고 흐름을 바꾼다. 이런 식의 타입을 `!`(never 타입, "끝나지 않는다"는 뜻)라고 부른다. 언어 규칙은 `!` 타입의 식을 어떤 타입이 필요한 자리에도 놓을 수 있다고 정한다. 그 갈래는 값을 만들지 않고 빠져나가므로 "타입이 맞지 않는 값이 흘러 들어갈" 일이 없기 때문이다.

```rust
let x: u32 = if ok { 1 } else { return; };
let d: u32 = match c {
    '0'..='9' => c as u32 - '0' as u32,
    _ => continue,
};
```

위 두 조각에서 `else` 갈래와 `_` 갈래는 `u32`를 만들지 않지만 컴파일이 된다. 값을 돌려주지 않는 `loop`도 같다. `break`가 없는 `loop {}`의 타입은 `!`이다. `break 값;`이 있는 `loop`의 타입은 그 값의 타입이다. 반면 `while`과 `for`는 `break`로 값을 낼 수 없으므로 타입이 `()`다.

여기서 "어떤 타입 자리에도 놓인다"는 것은 `!` 타입의 **식**에 관한 규칙이다. `!`를 타입 표기로 직접 쓰는 일은 다르다. 현재 안정 버전(이 과정의 1.96 포함)에서 `!`를 쓸 수 있는 곳은 `fn stop() -> !`처럼 함수의 반환 타입 같은 일부 자리뿐이다. `let x: ! = ...;`처럼 변수의 타입으로 쓰면 `` the `!` type is experimental ``(E0658) 오류가 난다. 이 강의에서는 `!`를 직접 쓰지 않고, 흐름을 끊는 식들이 갖는 타입의 이름으로만 쓴다.

### `for`는 범위에서 값을 꺼내는 반복이다

```rust
for i in 1..5 {
    sum += i * i;
}
```

범위 `1..5`는 `1, 2, 3, 4`를 차례로 내주는 값이다. `for`는 "다음 값을 받는다. 값이 있으면 `i`에 묶고 본문을 실행한다. 값이 없으면 끝낸다"를 되풀이한다. 정수 카운터와 `while`로 풀어 쓰면 다음과 같다.

```rust
let mut next = 1;
while next < 5 {
    let i = next;
    sum += i * i;
    next += 1;
}
```

이 풀이는 개념을 설명하기 위한 손질본이다. 실제 컴파일러가 만드는 코드와 같다는 뜻이 아니다. 범위가 "다음 값"을 내주는 장치는 R11의 반복자 트레이트로 일반화되고, 값이 있는지 없는지를 구분하는 데는 R07의 `Option`이 쓰인다. 여기서는 이름만 알아 둔다.

## 동작 원리

### 철저성 검사는 값 공간을 갈래로 나누어 가는 과정이다

컴파일러는 `match`에 주어진 값의 타입에서 출발한다. 타입마다 가능한 값의 전체 집합이 있다. `bool`은 `{true, false}`, `u8`은 `0..=255`, `(bool, bool)`은 두 `bool`의 곱 `{(true, true), (true, false), (false, true), (false, false)}`다. 컴파일러는 이 집합에서 갈래의 패턴이 덮는 부분을 위에서 아래로 차례로 덜어 낸다. 다 덜어 내면 철저하고, 남는 값이 있으면 그 값이 오류 메시지에 나온다.

```rust
fn describe(switch: bool, powered: bool) -> u8 {
    match (switch, powered) {
        (true, true) => 1,
        (false, _) => 0,
    }
}
```

```mermaid
flowchart TD
  ALL["(bool, bool) 전체: 4가지 조합"]
  ALL -->|"첫 값 true"| T["(true, _): 2가지"]
  ALL -->|"첫 값 false"| F["(false, _): 2가지"]
  T -->|"둘째 true"| TT["(true, true): 첫째 갈래가 덮음"]
  T -->|"둘째 false"| TF["(true, false): 덮는 갈래 없음"]
  F --> FF["(false, true), (false, false): 둘째 갈래 (false, _)가 덮음"]
  TF --> ERR["E0004: pattern (true, false) not covered"]
```

`_`는 해당 자리의 모든 값을 덮는다. 그래서 `(false, _)`는 `(false, true)`와 `(false, false)` 둘을 덮는다. 위 코드를 컴파일하면 이렇게 보고된다.

```text
error[E0004]: non-exhaustive patterns: `(true, false)` not covered
 --> src/main.rs:2:11
  |
2 |     match (switch, powered) {
  |           ^^^^^^^^^^^^^^^^^ pattern `(true, false)` not covered
  |
  = note: the matched value is of type `(bool, bool)`
help: ensure that all possible cases are being handled by adding a match arm with a wildcard pattern or an explicit pattern as shown
  |
4 ~         (false, _) => 0,
5 ~         (true, false) => todo!(),
  |

For more information about this error, try `rustc --explain E0004`.
```

예제 X04가 같은 코드이므로 직접 실행해 확인한다. 정수 타입에서는 값을 하나씩 나열하지 않고 범위 단위로 계산한다. `u8` 예에서 `100_u8..=u8::MAX`가 한 덩어리로 보고된 이유다. 튜플에서 `char`처럼 값이 많은 타입이 섞이면 빠진 조합의 수가 커지므로, 컴파일러는 대표 몇 개만 보여 주고 "and N more not covered"처럼 줄여 쓴다. 이 계산이 어떤 알고리즘으로 구현되는지는 rustc 내부 설명 문서(rustc-dev-guide의 패턴 철저성 장)에 있다. 이 교재는 "값 공간을 덜어 낸다"는 개념까지만 쓰며, 알고리즘의 세부와 메시지의 문구는 컴파일러 버전에 따라 달라질 수 있다.

### 도달 불가 패턴은 같은 계산의 반대쪽 질문이다

각 갈래에 대해 "앞 갈래들이 덜어 내고 남은 값 중에 이 갈래가 덮는 값이 있는가"를 물을 수 있다. 하나도 없으면 그 갈래는 어떤 값으로도 실행될 수 없다. 이것이 `unreachable pattern` 경고다. 철저성은 "마지막에 남는 값이 있는가", 도달 가능성은 "각 갈래가 덜어 낼 값이 있는가"를 묻는 같은 계산이다. 앞 강의에서 본 `x`가 위에 있고 `0`이 아래에 있는 경우, 튜플 `(_, 2)`, `(1, _)` 아래의 `(1, 2)`도 같은 방식으로 설명된다. 후자는 두 갈래가 합쳐서 `(1, 2)`를 덮는 경우로, 컴파일러는 이를 "multiple earlier patterns match some of the same values ... collectively making this unreachable"이라고 알려 준다.

가드가 있는 갈래는 이 계산에서 값을 덜어 내지 않는 것으로 취급한다. 가드의 조건식은 `x < 0`처럼 단순한 비교일 수도, 함수 호출이나 임의의 계산일 수도 있어서, 컴파일러가 그 식이 참이 되는 값의 집합을 일반적으로 구할 수 없기 때문이다. 따라서 가드가 거짓일 때를 받아 줄 갈래가 따로 있어야 한다. 이것은 언어 규칙이므로 `x < 0`과 `x >= 0`처럼 사람이 보기에 빈틈없는 조건이라도 가드만으로는 철저성을 증명하지 못한다.

### match가 실행 파일이 되는 과정

철저한 `match`는 컴파일러 안에서 여러 표현을 거친다. 아래 소스를 예로 든다. `#[unsafe(no_mangle)]`는 함수의 이름을 그대로 두어 출력에서 찾기 쉽게 하는 속성으로, 여기서는 주어진 형태 그대로 사용한다.

```rust
#[unsafe(no_mangle)]
pub fn dense(n: u32) -> u32 {
    match n {
        0 => 11,
        1 => 23,
        2 => 37,
        3 => 41,
        4 => 59,
        5 => 61,
        _ => 0,
    }
}

#[unsafe(no_mangle)]
pub fn sparse(n: u32) -> u32 {
    match n {
        1 => 11,
        100 => 23,
        10_000 => 37,
        _ => 0,
    }
}

fn main() {
    println!("{} {}", dense(2), sparse(100));
}
```

```mermaid
flowchart TD
  SRC["소스: match n { ... }"] --> MIR["MIR: switchInt 하나로 표현"]
  MIR --> IR["LLVM IR: switch 명령"]
  IR --> A["기계어 선택지 1: 비교 연쇄"]
  IR --> B["기계어 선택지 2: 점프 테이블"]
  IR --> C["기계어 선택지 3: 값 테이블 조회 등 최적화된 형태"]
```

이 파일에 대해 `rustc --edition 2024 --emit=mir`로 얻은 MIR에서 `dense`의 분기는 다음 한 줄이다. 출력은 사람이 읽기 위한 형식이며 컴파일러가 바꿀 수 있다.

```text
switchInt(copy _1) -> [0: bb7, 1: bb6, 2: bb5, 3: bb4, 4: bb3, 5: bb2, otherwise: bb1];
```

`sparse`는 `switchInt(copy _1) -> [1: bb4, 100: bb3, 10000: bb2, otherwise: bb1];`로 같은 형태다. 같은 소스에서 `--emit=llvm-ir`로 얻은 LLVM IR의 `dense`에는 이렇게 나온다.

```text
switch i32 %n, label %bb1 [
  i32 0, label %bb7
  i32 1, label %bb6
  i32 2, label %bb5
  i32 3, label %bb4
  i32 4, label %bb3
  i32 5, label %bb2
]
```

여기까지는 갈래의 "집합"을 담은 표현이다. 이후에 어떤 기계어가 되는지는 LLVM의 선택이다. 집필에 쓴 환경(`x86_64-pc-windows-msvc`, rustc 1.96.0)에서 `-C opt-level=0 --emit=asm`으로 얻은 `dense`에는 점프 테이블을 쓰는 명령이 보인다. 아래는 일부 발췌다.

```text
	subl	$5, %ecx
	ja	.LBB10_1
	movq	(%rsp), %rcx
	leaq	.LJTI10_0(%rip), %rax
	movslq	(%rax,%rcx,4), %rcx
	addq	%rcx, %rax
	jmpq	*%rax
```

값이 5보다 크면 기본 갈래로 가고, 아니면 값을 색인으로 주소표(점프 테이블)에서 도착지를 읽어 한 번에 뛴다. 같은 최적화 수준에서 `sparse`는 값이 `1`, `100`, `10000`인지 차례로 비교하는 연쇄가 된다.

```text
	subl	$1, %ecx
	je	.LBB11_2
	jmp	.LBB11_6
.LBB11_6:
	movl	(%rsp), %eax
	subl	$100, %eax
	je	.LBB11_3
```

최적화를 켠(`-C opt-level=3`) 같은 소스에서는 `dense`가 점프 테이블이 아니라 값 테이블을 조회하는 코드로 바뀐다. 갈래가 모두 상수를 돌려주므로 "도착지를 찾아 뛰는" 대신 "상수 표에서 값을 읽는" 쪽이 더 단순하다고 LLVM이 그렇게 바꾼 것으로 보인다. 채점 환경인 Linux 대상에서는 출력이 다를 수 있다.

```text
	cmpl	$5, %ecx
	ja	.LBB5_2
	movl	%ecx, %eax
	leaq	switch.table.dense(%rip), %rcx
	movl	(%rcx,%rax,4), %eax
```

세 출력을 다시 정리한다. 값이 촘촘하면 테이블, 듬성듬성하면 비교 연쇄가 되는 경향이 있지만 이는 컴파일러와 LLVM의 현재 휴리스틱이다. 같은 소스가 대상 CPU, 운영체제, 컴파일러 버전, 최적화 수준에 따라 다른 모양이 될 수 있다. 언어가 보장하는 것은 "첫 일치 갈래의 값이 결과가 된다"는 의미뿐이다.

Java와 비교하면, Java의 `javac`는 `case` 값의 분포를 보고 소스 컴파일 단계에서 `tableswitch`와 `lookupswitch` 바이트코드 중 하나를 고른다([제어 흐름의 내부 동작과 반복 비용](lesson:J03-L04)). Rust에서는 앞쪽 단계의 표현이 하나(`switchInt`)이고, 기계어 수준의 선택은 LLVM이 한다. 두 언어 모두 "소스의 `switch`/`match`가 곧 하나의 기계어 모양"이라고 가정하면 안 된다는 점은 같다.

### 경계 검사는 실행 시점에 일어난다

`for` 반복과 배열 접근을 함께 쓰면 경계 문제가 드러난다. 배열 `data[i]`는 `i`가 유효한 범위(`0`부터 길이 미만)인지를 실행 중에 확인하고, 벗어나면 프로그램이 `panic`으로 중단된다. 다만 상수 인덱스처럼 범위를 벗어남이 확실한 경우에는 rustc가 컴파일 시점에 거부한다. 이것은 언어 규칙이 아니라 rustc의 `unconditional_panic` 린트가 하는 일이다. 이 린트는 기본 수준이 `deny`라서 경고가 아니라 오류로 보고된다. 어떤 식까지 확실하다고 판단할지는 rustc 구현에 달려 있다.

```rust
fn main() {
    let data = [5, 8, 13, 21];
    println!("{}", data[4]);
}
```

```text
error: this operation will panic at runtime
 --> src/main.rs:3:20
  |
3 |     println!("{}", data[4]);
  |                    ^^^^^^^ index out of bounds: the length is 4 but the index is 4
  |
  = note: `#[deny(unconditional_panic)]` on by default
```

반복 변수가 만들어 내는 인덱스는 그렇게 간단히 알 수 없으므로 오류 예제에서 보듯 실행 중에 검사된다. 이 검사가 실행 파일에 남는지, 최적화로 없어지는지는 구현 세부사항이다. 언어가 요구하는 것은 "범위를 벗어난 접근이 정의되지 않은 메모리를 읽게 두지 않고 패닉으로 이어진다"는 동작이며, 컴파일러가 범위 안임을 증명할 수 있을 때는 검사 명령이 사라질 수 있다.

## 실행 예제

{{example:R03-L04-X01}}

`for`와 카운터 `while`은 `1*1 + 2*2 + 3*3 + 4*4 = 30`으로 같은 합을 낸다. `3..7`은 `3, 4, 5, 6`의 4회, `3..=7`은 `7`까지 포함한 5회이고, 시작과 끝이 같은 `5..5`는 값을 내지 않아 본문이 한 번도 실행되지 않는다. 범위의 끝이 포함되지 않는다는 규칙이 `while next < 5`의 조건 `<`에 그대로 대응한다는 점을 확인한다.

{{example:R03-L04-X02}}

`parse_digit('7')`은 `d`가 `7`이 되어 `70`을 돌려주고, `'x'`는 `else` 갈래의 `return 99;`가 함수를 끝내므로 `99`가 된다. `return`으로 끝나는 갈래는 `u32`를 만들지 않아도 `d: u32`의 `if` 식에 놓을 수 있다. 두 번째 장면에서 `break n;`이 있는 `loop`는 `n`의 타입 `u32`를 내고 `3 -> 9 -> 27 -> 81 -> 243`에서 처음으로 100을 넘는 `243`이 나온다. 세 번째 장면의 `_ => continue`는 `u32`를 내는 `match`의 한 갈래다. 숫자가 아닌 `'a'`와 `'?'`는 합산에서 빠지고 `4 + 6 + 9 = 19`가 된다.

{{example:R03-L04-X03}}

`grade`의 `90..=255`, `70..=89`, `40..=69`, `0..=39`는 `u8`의 `0..=255`를 빈틈과 겹침 없이 나눈다. 경계 값 `255`, `90`, `89`, `70`, `69`, `40`, `39`, `0`이 각각 의도한 갈래로 가는지 출력으로 확인한다. `gate`는 `(bool, bool)`의 네 조합을 모두 적었으므로 `_` 없이도 철저하다. 경계가 되는 값은 앞 갈래에 속하는지 뒤 갈래에 속하는지를 이렇게 직접 출력해 보면 가장 확실하다.

## 오류 예제

{{example:R03-L04-X04}}

위 철저성 검사 설명에서 본 `(bool, bool)` 튜플 match다. 오류 메시지의 `(true, false)`가 빠진 조합이다. 갈래가 두 개뿐이니 `(false, _)`가 `switch`가 거짓인 경우를 모두 덮고, 참인 경우에는 `(true, true)`만 있어서 `powered`가 거짓인 조합이 남는다. 수정은 빠진 조합을 명시하는 갈래를 추가하는 것이다. 컴파일러가 제안하는 `todo!()` 갈래는 컴파일을 통과시키기 위한 임시 방편이며, 실제로 그 조합이 들어오면 프로그램이 중단된다. 빠진 조합이 무엇인지 알아낸 뒤 각 조합에 맞는 값을 정해서 쓴다.

{{example:R03-L04-X05}}

컴파일러 출력은 다음과 같다.

```text
error[E0308]: `match` arms have incompatible types
 --> src/main.rs:6:14
  |
4 |       let label = match level {
  |  _________________-
5 | |         0..=2 => 10,
  | |                  -- this is found to be of type `{integer}`
6 | |         _ => false,
  | |              ^^^^^ expected integer, found `bool`
7 | |     };
  | |_____- `match` arms have incompatible types
```

두 갈래가 서로 다른 타입의 값을 낸다. 컴파일러는 먼저 나온 갈래의 `10`에서 타입의 근거를 얻고(`this is found to be of type`), `false`가 맞지 않는다고 지적한다. 왼쪽의 세로줄은 `match` 전체가 하나의 식이라는 것을 표시한다. `{integer}`는 "정수 타입이지만 `i32`인지 `u8`인지는 아직 정해지지 않았다"는 표시다. 철저성은 `_`가 있어서 문제가 없다. 철저성 검사와 타입 검사는 서로 다른 검사이므로 하나를 통과해도 다른 하나에서 거부될 수 있다. 수정은 두 갈래의 타입을 맞추는 것이다. 둘 다 정수로 쓰거나, 결과가 `bool`이어야 한다면 `10` 쪽을 고친다. 어느 쪽이 의도인지는 코드가 하려는 일로 정한다.

{{example:R03-L04-X06}}

`data`의 유효 인덱스는 `0`부터 `3`인데 반복 범위가 `0..=4`라서 마지막 반복의 `data[4]`에서 중단된다. 출력에서 `i=4`가 찍힌 뒤에 `sum += data[i];`가 실행되다가 `index out of bounds: the len is 4 but the index is 4`로 멈추는 것이 보인다. `..=`를 `..`로 바꾸면 `0, 1, 2, 3`만 돌아 오류가 사라진다. 경계 오류는 반복 범위의 끝 값이 `포함`인지 `미포함`인지를 잘못 고르는 데서 가장 흔히 생긴다.

## 흔한 오해와 실패 원인

**"컴파일러가 가드의 조건을 계산해 철저성을 판단한다."** 가드가 붙은 갈래는 철저성 계산에서 값을 덜어 내지 않는다. 사람이 보기에 모든 경우를 덮는 가드들이라도 마지막에 가드 없는 갈래가 필요하다.

**"`_`로 덮으면 철저성 문제는 해결된 것이다."** 컴파일은 통과하지만, 이후에 값 공간이 늘어났을 때(예를 들어 범위를 넓혔을 때) 컴파일러가 알려 줄 기회를 없앤다. 빠진 값이 무엇인지 확인한 뒤에 `_`를 선택하는 것과 확인 없이 쓰는 것은 다르다.

**"`unreachable pattern`은 단순한 경고이니 무시해도 된다."** 경고는 어떤 갈래가 절대 실행되지 않는다는 뜻이고, 거의 항상 순서 실수나 오타가 원인이다. 의도한 코드가 실행되지 않는 것이므로 오류만큼 중요하게 본다.

**"`match`는 항상 점프 테이블이 된다."** 언어는 기계어의 모양을 약속하지 않는다. 위 출력에서 보았듯 같은 소스가 최적화 수준과 갈래 분포에 따라 비교 연쇄, 점프 테이블, 값 테이블로 바뀐다.

**"`panic!`이나 `return`은 값이 없으니 `if`의 갈래에 쓸 수 없다."** 이들의 타입은 `!`이고 어떤 타입 자리에도 놓을 수 있다. 값을 만드는 갈래와 흐름을 끊는 갈래를 섞어도 된다.

**"`for`는 증가하는 카운터 변수가 따로 있다."** 소스에서 보이는 카운터는 없다. 개념적으로 범위가 다음 값을 내주고, 값이 없으면 반복이 끝난다. 정수 카운터와 `while`로 푼 형태는 이해를 돕는 장치다.

**"배열 인덱스 오류는 컴파일할 때 모두 잡힌다."** 상수처럼 확실한 경우만 잡힌다. 반복 변수나 입력으로 만들어지는 인덱스는 실행 중에 검사되고 벗어나면 패닉이다.

## 실무 적용과 한계

- **`_`로 덮기 전에 빠진 값을 먼저 읽는다.** 철저성 오류의 `not covered` 목록은 코드가 놓친 경우를 알려 주는 점검표다. 값 공간이 늘어날 수 있는 코드에서는 가능한 한 `_` 대신 구체적인 갈래를 쓴다.
- **경고를 오류처럼 취급한다.** `unreachable pattern`, 사용하지 않는 변수, 의도하지 않은 바인딩 경고는 실제 버그의 신호인 경우가 많다. 빌드 출력을 깨끗하게 유지한다.
- **가드는 마지막 수단으로 쓴다.** 범위나 `|`로 표현할 수 있는 조건은 패턴으로 쓴다. 패턴으로 표현하면 컴파일러가 철저성과 도달 가능성을 함께 점검한다.
- **성능을 기계어 모양으로 짐작하지 않는다.** `match`가 점프 테이블이 될지는 컴파일러의 결정이다. 실제로 빠른지 알고 싶다면 최적화한 실행 파일을 측정한다. 이 강의의 어셈블리 발췌는 개념을 보이기 위한 한 시점의 결과다.
- **경계 검사 비용을 걱정하기 전에 올바른 범위를 쓴다.** 범위 반복을 쓰되 끝 값이 포함인지 미포함인지를 먼저 확인한다. 검사 비용은 대부분의 코드에서 정확성의 이점보다 작고, 그것이 정말 문제인지는 측정으로 판단한다.
- **한계.** 이 강의의 `for`는 범위 위의 반복만 다룬다. 배열이나 벡터 같은 컬렉션 위의 반복과 반복자 어댑터는 R11에서 다룬다. 사용자 정의 열거형의 철저성은 열거형을 배우는 R06에서 이 강의의 계산이 그대로 적용된다.

## 자기 설명 확인 문제

**Q1.** `match score { 0..=39 => ..., 40..=69 => ..., 70..=99 => ... }`가 `u8` 점수에 대해 컴파일되지 않는 이유와, 컴파일러가 이를 알아내는 방식을 설명하라.

<details><summary>모범 설명 보기</summary>

`u8`의 값 공간은 `0..=255`다. 컴파일러는 이 집합에서 갈래의 범위가 덮는 부분(`0..=99`)을 덜어 내고 남은 `100..=255`가 어떤 갈래에도 속하지 않음을 발견한다. 언어는 처리되지 않는 값이 생길 수 있는 `match`를 허용하지 않기로 했으므로 컴파일 오류(E0004)가 되고, 메시지가 빠진 범위 `100_u8..=u8::MAX`를 알려 준다. 실행해 보지 않고 값 공간의 계산만으로 알아낸다.

</details>

**Q2.** `x if x < 0`과 `x if x >= 0`만으로 `i32`의 모든 값이 덮이는데도 컴파일러가 철저하지 않다고 하는 이유는 무엇인가?

<details><summary>모범 설명 보기</summary>

가드의 조건식은 임의의 코드가 될 수 있어서 컴파일러가 그 식이 참인 값의 집합을 일반적으로 구할 수 없다. 그래서 언어 규칙으로 가드가 붙은 갈래를 철저성 계산에서 값을 덜어 내는 것으로 치지 않는다. 사람에게는 두 조건이 빈틈없어 보여도 컴파일러에게는 가드 없는 갈래가 하나도 없는 셈이다. 마지막 갈래의 가드를 없애 "나머지 전부"로 쓰면 해결된다.

</details>

**Q3.** `unreachable pattern` 경고와 `non-exhaustive patterns` 오류가 같은 계산에서 나온다고 말할 수 있는 이유는 무엇인가?

<details><summary>모범 설명 보기</summary>

둘 다 갈래들이 값 공간을 어떻게 나눠 가지는지를 본다. 모든 갈래를 처리한 뒤에 남는 값이 있는지 묻는 것이 철저성이고, 각 갈래가 앞 갈래들이 덜어 내고 남은 값 중에서 덮는 값이 하나라도 있는지 묻는 것이 도달 가능성이다. 앞의 질문의 답이 "있다"이면 오류이고, 뒤의 질문의 답이 "없다"이면 그 갈래에 경고가 붙는다.

</details>

**Q4.** `let x: u32 = if ok { 1 } else { return; };`는 `else` 갈래가 `u32`를 만들지 않는데도 컴파일되는 이유는 무엇인가?

<details><summary>모범 설명 보기</summary>

`return`은 값을 내지 않고 함수를 끝내는 식이어서 타입이 `!`다. `!`는 어떤 타입이 필요한 자리에도 놓을 수 있다고 언어가 정한다. 그 갈래는 값을 만들지 않고 빠져나가므로 `x`에 잘못된 타입의 값이 들어갈 일이 없기 때문이다. 반면 `else { }`는 값이 `()`가 되어 `u32`와 맞지 않으므로 E0308이 된다.

</details>

**Q5.** `match`가 점프 테이블이 될지 비교 연쇄가 될지는 누가 정하며, 이 사실이 코드 작성에 주는 교훈은 무엇인가?

<details><summary>모범 설명 보기</summary>

소스가 MIR의 `switchInt`와 LLVM의 `switch`로 바뀐 뒤 어떤 기계어가 될지는 LLVM의 최적화가 정한다. 같은 소스도 최적화 수준과 대상, 컴파일러 버전에 따라 다른 모양이 된다. 언어가 보장하는 것은 첫 일치 갈래의 값이 결과가 된다는 의미뿐이다. 그래서 특정 기계어 모양을 전제로 `match`의 속도를 단정하지 않고, 성능이 중요하면 실제로 측정하며, 그 외에는 읽기 쉽고 철저한 `match`를 쓴다.

</details>

## 관련 실습

- [R03-E04 철저하지 않은 match와 분기 타입 불일치 수정](exercise:R03-E04): 이 강의에서 읽은 E0004와 E0308 메시지를 근거로 코드를 고친다. 먼저 컴파일러 메시지의 `not covered` 목록과 `expected ... found ...` 표시를 읽는 연습을 해 두면 도움이 된다.

앞 강의 [패턴 문법과 구조 분해](lesson:R03-L03)의 첫 일치 규칙과 반박 가능성이 이 강의의 계산의 바탕이다. 이 단원의 나머지 문제는 단원 목록의 순서를 따른다.

## 참고 자료

- The Rust Reference, match expressions: https://doc.rust-lang.org/reference/expressions/match-expr.html
- The Rust Reference, Patterns: https://doc.rust-lang.org/reference/patterns.html
- The Rust Reference, Never type: https://doc.rust-lang.org/reference/types/never.html
- The Rust Reference, Loop expressions: https://doc.rust-lang.org/reference/expressions/loop-expr.html
- rustc-dev-guide, Pattern and exhaustiveness checking: https://rustc-dev-guide.rust-lang.org/pat-exhaustive-checking.html
- 오류 코드 설명 E0004: https://doc.rust-lang.org/error_codes/E0004.html
- 오류 코드 설명 E0308: https://doc.rust-lang.org/error_codes/E0308.html

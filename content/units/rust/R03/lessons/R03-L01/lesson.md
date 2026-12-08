---
id: R03-L01
unit: R03
title: if 표현식과 반복문
order: 1
summary: bool만 받는 조건식과 값을 내는 if 표현식, loop·while·for의 용도 구분, 범위 a..b와 a..=b의 경계, rev와 step_by, break와 continue, loop의 break 값 반환과 루프 레이블을 이용한 중첩 반복 탈출을 Java의 if·for·레이블 break와 비교하며 익힌다.
objectives:
  - 조건식이 bool이어야 하는 규칙과 if가 값을 내는 표현식이라는 규칙을 적용하고, 두 갈래의 타입이 다를 때와 else가 없을 때의 오류를 설명한다
  - loop, while, for 중에서 반복의 성격에 맞는 것을 고른다
  - 범위 a..b, a..=b, 빈 범위, rev, step_by가 만드는 반복 횟수와 값의 순서를 예측하고 off-by-one 오류를 찾는다
  - break와 continue의 효과를 설명하고 loop의 break 값이 표현식의 값이 되는 과정을 설명한다
  - 루프 레이블로 중첩 반복을 한 번에 빠져나오거나 바깥 반복으로 넘어가는 코드를 작성하고, break 값과 함께 쓴다
prerequisites: [R02-L04]
estimated_minutes: 55
related_exercises: [R03-E03, R03-E06]
examples: [R03-L01-X01, R03-L01-X02, R03-L01-X03, R03-L01-X04, R03-L01-X05]
references:
  - {title: "The Rust Programming Language, 3.5 Control Flow", url: "https://doc.rust-lang.org/book/ch03-05-control-flow.html"}
  - {title: "The Rust Reference, if and if let expressions", url: "https://doc.rust-lang.org/reference/expressions/if-expr.html"}
  - {title: "The Rust Reference, Loops and other breakable expressions", url: "https://doc.rust-lang.org/reference/expressions/loop-expr.html"}
  - {title: "The Rust Reference, Range expressions", url: "https://doc.rust-lang.org/reference/expressions/range-expr.html"}
  - {title: "std::ops::Range", url: "https://doc.rust-lang.org/std/ops/struct.Range.html"}
  - {title: "Rust 오류 코드 E0308", url: "https://doc.rust-lang.org/error_codes/E0308.html"}
  - {title: "Rust 오류 코드 E0317", url: "https://doc.rust-lang.org/error_codes/E0317.html"}
  - {title: "Rust 오류 코드 E0571", url: "https://doc.rust-lang.org/error_codes/E0571.html"}
version: 1.0.0
status: published
---

## 학습 목표

이 강의를 마치면 다음을 할 수 있다.

- 조건식에는 `bool`만 쓸 수 있다는 규칙과 `if`가 값을 내는 표현식이라는 규칙을 적용하고, 두 갈래의 타입이 다르거나 `else`가 없을 때 왜 오류가 나는지 설명한다.
- `loop`, `while`, `for` 가운데 반복의 성격(끝을 모른다, 조건이 참인 동안, 범위를 훑는다)에 맞는 것을 고른다.
- 범위 `a..b`, `a..=b`, 빈 범위, `rev`, `step_by`가 만드는 반복 횟수와 값의 순서를 예측하고 경계 오류(off-by-one)를 찾는다.
- `loop`가 `break 값`으로 결과를 돌려주는 방식을 쓰고, `while`과 `for`가 값을 돌려주지 못하는 이유를 설명한다.
- 루프 레이블(`'outer:`)로 중첩 반복을 한 번에 빠져나오고, 레이블과 `break 값`을 함께 쓴다.

## 선수 지식

- 블록의 마지막 표현식이 블록의 값이 된다는 규칙, 세미콜론이 값을 `()`로 바꾼다는 규칙: [함수와 표현식](lesson:R02-L04). 이 강의의 `if`와 `loop`가 값을 내는 방식은 모두 이 규칙의 연장이다.
- 정수·`bool`·`char` 타입과 비교 연산자, 고정 길이 배열 `[T; N]`과 2차원 배열: [스칼라와 복합 자료형](lesson:R02-L02). 정수 타입이 자동으로 바뀌지 않는다는 점은 [정수 표현, 오버플로, 형변환](lesson:R02-L03)에서 보았다.
- Java의 조건문과 반복문: [조건문과 switch 식](lesson:J03-L01), [반복문과 반복 불변식](lesson:J03-L02), [break, continue, 중첩 반복](lesson:J03-L03). Java에서 이미 아는 형태와 Rust의 형태를 이 강의에서 하나씩 대응시킨다.

이 강의에는 배열을 `for x in arr`로 훑는 코드가 한 곳 나온다. 이 형태는 배열의 원소가 차례로 `x`에 복사된다는 뜻이다. 원소를 복사하지 않고 참조로 훑는 형태는 R05에서 다룬다. `rev`와 `step_by`는 "범위 뒤에 붙여 쓰는 도구"로만 소개한다. `for x in arr`, `rev`, `step_by`가 동작하는 원리인 반복자는 R11에서 다루므로 여기서는 주어진 형태를 그대로 사용한다.

## 개념과 배경

### 분기와 반복은 흐름을 바꾸는 도구다

프로그램은 위에서 아래로 한 문장씩 실행되는 것이 기본이다. 분기(`if`)는 조건에 따라 어떤 코드를 건너뛰게 하고, 반복(`loop`, `while`, `for`)은 같은 코드를 여러 번 실행하게 한다. 이 두 가지가 Java에서와 같은 역할을 한다는 점은 달라지지 않는다. 달라지는 것은 두 가지다.

첫째, Rust의 `if`는 **문장이 아니라 표현식**이다. `if`가 값을 낼 수 있으므로 "조건에 따라 변수에 다른 값을 넣는" 코드를 `let` 한 줄로 쓸 수 있다. Java에서는 이런 용도로 조건 연산자 `?:`를 따로 두지만, Rust에는 `?:`가 없다. `if` 자체가 그 역할을 한다.

둘째, 반복이 **세 종류로 나뉘고 용도가 분명하다**. 끝을 모르는 반복은 `loop`, 조건이 참인 동안의 반복은 `while`, 범위나 모음을 훑는 반복은 `for`다. Java의 `for (int i = 0; i < n; i++)`처럼 초기화·조건·증가를 한 줄에 쓰는 C 계열의 `for`는 Rust에 없다. 그 자리를 범위를 훑는 `for`가 대신한다.

### 왜 조건은 bool만 받는가

C에서는 0이 아닌 정수를 참으로 보기 때문에 `if (count)`가 "count가 0이 아니면"이라는 뜻으로 쓰인다. 편리하지만 `if (x = 3)`처럼 비교(`==`)를 대입(`=`)으로 잘못 쓴 실수가 오류 없이 통과하는 원인이기도 하다. Java는 이 문제를 이미 막았다. 조건에는 `boolean`만 쓸 수 있고 `int`를 넣으면 컴파일 오류다. Rust도 같은 선택을 했다. 정수, 문자, 튜플은 조건이 될 수 없다. 의도를 비교식으로 직접 쓰게 하는 것이다(`count != 0`). 다만 Java와 같은 규칙이라는 것이지 새로운 제약이 아니다. 정수를 조건으로 쓰던 C의 습관을 가진 사람에게만 낯선 규칙이다.

## 문법과 사용법

### if와 else if

```rust
if score >= 90 {
    println!("A");
} else if score >= 80 {
    println!("B");
} else {
    println!("C 이하");
}
```

Java와 다른 점은 두 가지다. 조건에 **괄호를 쓰지 않는다**. 괄호를 써도 컴파일은 되지만 컴파일러가 "불필요한 괄호"라는 경고(`unused_parens`)를 낸다. 그리고 **중괄호는 필수**다. 본문이 한 문장이어도 생략할 수 없다. `if n > 3 println!("b");`처럼 쓰면 컴파일러가 `` expected `{`, found `println` ``이라는 오류를 낸다. Java의 중괄호 없는 `if`가 만드는 댕글링 else 같은 결함([조건문과 switch 식](lesson:J03-L01) 참고)이 문법 수준에서 불가능하다.

`else if` 사슬은 위에서 아래로 한 번에 하나씩 검사하고, 처음으로 참인 갈래만 실행하는 점이 Java와 같다. 그래서 `score >= 90`을 먼저 두면 뒤의 `score >= 80`은 90 미만에서만 검사된다.

### if는 표현식이다

```rust
let label = if temp >= 30 { "덥다" } else { "서늘하다" };
```

각 갈래 블록의 마지막 표현식(세미콜론이 없는 것)이 `if` 전체의 값이 된다. 블록의 값이 마지막 표현식이라는 규칙은 [함수와 표현식](lesson:R02-L04)에서 본 그대로다. 이 형태는 Java의 `String label = temp >= 30 ? "덥다" : "서늘하다";`와 같은 일을 한다. 차이는 `?:`가 단일 식만 받는 반면 Rust의 `if` 갈래는 블록이라서 문장 여러 개를 쓰고 마지막에 값을 둘 수 있다는 점이다.

값을 쓰려면 규칙이 둘 있다.

1. **모든 갈래의 타입이 같아야 한다.** `let`으로 만든 변수의 타입은 하나여야 하기 때문이다. 한쪽이 `&str`이고 다른 쪽이 정수이면 오류다.
2. **값을 쓰는 `if`에는 `else`가 있어야 한다.** `else`가 없으면 조건이 거짓일 때 만들 값이 없다. 그래서 `else` 없는 `if` 표현식의 타입은 언제나 `()`이고, 갈래 블록도 `()`를 내야 한다. `let x = if n > 3 { 10 };`는 정수를 내는 갈래가 `()` 자리에 놓인 오류가 된다.

```rust
let n = 5;
let x = if n > 3 { 10 };
```

위 두 줄을 `fn main()` 안에 넣어 컴파일하면 다음 오류가 난다.

```text
error[E0317]: `if` may be missing an `else` clause
 --> src/main.rs:3:13
  |
3 |     let x = if n > 3 { 10 };
  |             ^^^^^^^^^^^--^^
  |             |          |
  |             |          found here
  |             expected integer, found `()`
  |
  = note: `if` expressions without `else` evaluate to `()`
  = help: consider adding an `else` block that evaluates to the expected type
```

메시지의 `note`가 핵심이다. `else` 없는 `if`는 `()`의 값을 갖는다. 그래서 갈래 안에서 값을 내지 않는 `println!` 같은 문장만 쓸 때는 `else`가 없어도 된다.

### 범위

`a..b`는 `a`부터 `b` 직전까지(끝 **제외**), `a..=b`는 `a`부터 `b`까지(끝 **포함**)다. 둘 다 값이 있는 표현식이고 `for`에서 반복 범위로 쓴다.

| 범위 | 포함하는 값 | 원소 수 |
|---|---|---|
| `1..5` | 1, 2, 3, 4 | `5 - 1 = 4` |
| `1..=5` | 1, 2, 3, 4, 5 | `5 - 1 + 1 = 5` |
| `5..3` | 없음 | 0 |
| `3..3` | 없음 | 0 |
| `3..=3` | 3 | 1 |

시작이 끝보다 크면(`5..3`) 오류가 아니라 **빈 범위**다. 반복문은 한 번도 실행되지 않는다. 표준 라이브러리 문서는 `start >= end`인 `Range`를 비어 있다고 설명한다. 거꾸로 세려는 의도로 `5..3`이라고 쓰면 아무 일도 일어나지 않으니 주의한다. 거꾸로 훑는 방법은 아래의 `rev`다.

### rev와 step_by

```rust
for i in (0..5).rev() { }         // 4, 3, 2, 1, 0
for i in (0..10).step_by(3) { }   // 0, 3, 6, 9
```

`rev()`는 범위를 거꾸로, `step_by(n)`은 n칸씩 건너뛰며 훑게 한다. 둘 다 **범위에 붙여 쓰는 도구**로 익힌다. 범위를 괄호로 감싸는 것은 `0..5.rev()`로 쓰면 `5.rev()`로 읽히기 때문이다. 이 도구들이 반복자라는 일반적인 개념 위에서 동작한다는 설명은 R11에서 한다. 이어 붙일 수도 있다. `(1..=10).rev().step_by(4)`는 10에서 시작해 4씩 줄여 10, 6, 2를 낸다. 순서는 왼쪽에서 오른쪽으로 적용된다. 먼저 뒤집고 그다음에 건너뛴다.

### loop, while, for

```rust
loop {            // 조건 없이 계속 반복한다. 빠져나오려면 break가 필요하다.
}
while 조건 {      // 조건이 참인 동안 반복한다.
}
for 변수 in 범위 { // 범위의 값을 차례로 변수에 담아 반복한다.
}
```

용도는 다음처럼 가른다.

| 반복 | 쓰는 때 | Java에서 가장 가까운 것 |
|---|---|---|
| `loop` | 끝나는 시점을 반복 본문 안에서 판단한다. 처음 찾은 값을 돌려주고 끝내는 탐색 | `while (true)` |
| `while` | 횟수를 모르고 상태가 바뀌는 조건으로 끝난다 | `while` |
| `for` | 횟수나 범위가 정해져 있다 | `for (int i = a; i < b; i++)` 또는 향상된 for |

범위가 정해진 반복은 `for`를 우선한다. 증가를 빠뜨려서 무한 반복이 되는 실수와 경계를 잘못 쓰는 실수가 한 줄에 드러나기 때문이다.

### 배열 훑기와 usize 인덱스

배열을 훑는 방법은 두 가지다. 인덱스로 훑는 방법은 `for i in 0..arr.len()`이다. `len()`은 `usize`를 돌려주고 배열 인덱스도 `usize`여야 하므로 `i`는 자연스럽게 `usize`가 된다. Java와 달리 `i32` 변수로 배열을 인덱싱하면 컴파일 오류다(E0277, ``slice indices are of type `usize` or ranges of `usize` ``). 정수 변환 규칙은 [정수 표현, 오버플로, 형변환](lesson:R02-L03)을 따른다. 두 번째 방법은 `for x in arr`로, 배열의 원소가 차례로 `x`에 복사된다. 참조로 훑는 형태는 R05에서 다룬다.

### break와 continue

`break`는 가장 안쪽 반복을 끝내고, `continue`는 가장 안쪽 반복의 이번 차례를 건너뛰고 다음 차례로 간다. Java와 같다. 달라지는 점은 아래 두 절, `break`가 값을 가질 수 있다는 것과 레이블로 바깥 반복을 가리킬 수 있다는 것이다.

### loop의 break 값

```rust
let first_over = loop {
    n *= 3;
    if n > 100 {
        break n;       // loop 표현식의 값이 n이 된다
    }
};
```

`break 값;`은 반복을 끝내면서 그 값을 `loop` 표현식의 값으로 만든다. "조건을 만족하는 첫 값을 찾아 돌려준다"는 탐색을 변수 하나를 미리 만들어 두지 않고 쓸 수 있다.

`while`과 `for`에는 이 기능이 없다. `while i < 3 { ... break i; }`처럼 쓰면 컴파일러가 거부한다.

```rust
let mut i = 0;
let r = while i < 3 {
    i += 1;
    if i == 2 { break i; }
};
```

```text
error[E0571]: `break` with value from a `while` loop
 --> src/main.rs:5:21
  |
3 |     let r = while i < 3 {
  |             ----------- you can't `break` with a value in a `while` loop
4 |         i += 1;
5 |         if i == 2 { break i; }
  |                     ^^^^^^^ can only break with a value inside `loop` or breakable block
```

이유는 끝나는 경로가 둘이기 때문이다. `while`은 `break`로도 끝나지만 조건이 거짓이 되어서도 끝난다. 후자의 경우에는 돌려줄 값이 없다. 값이 있는 경로와 없는 경로가 섞이면 하나의 타입으로 정할 수 없으므로 `while`과 `for`의 값은 언제나 `()`다. 반면 `loop`는 `break`로만 끝나므로 모든 끝나는 경로에 값을 줄 수 있다. 이 규칙은 Rust Reference의 loop 표현식 절에 정의되어 있다. 모든 `break`의 값 타입이 같아야 한다는 점은 [컴파일러가 분기와 반복을 다루는 방식](lesson:R03-L04)에서 분기 타입 규칙과 함께 정리한다.

### 루프 레이블

중첩 반복에서 안쪽 `break`는 안쪽 반복만 끝낸다. 바깥까지 한 번에 빠져나오려면 반복 앞에 레이블을 붙이고 `break '레이블`을 쓴다.

```rust
'outer: for r in 0..3 {
    for c in 0..3 {
        if grid[r][c] == 4 {
            found = (r, c);
            break 'outer;     // 안쪽과 바깥쪽 for를 모두 끝낸다
        }
    }
}
```

레이블은 작은따옴표로 시작하는 이름(`'outer`)이고 뒤에 콜론을 붙인다. `char` 리터럴 `'a'`와 달리 닫는 작은따옴표가 없다. `continue '레이블`은 해당 반복의 다음 차례로 넘어간다. Java도 `outer:` 레이블과 `break outer;`, `continue outer;`를 가지고 있으므로 개념은 같다([break, continue, 중첩 반복](lesson:J03-L03)). 다른 점은 Rust에서는 `break '레이블 값`으로 **레이블 붙은 `loop`에 값을 줄 수 있다**는 것이다. 레이블이 붙은 반복이 `for`나 `while`이면 값을 줄 수 없다.

## 동작 원리

### 반복의 흐름과 탈출 지점

다음은 레이블 붙은 중첩 반복에서 `break`가 어디로 가는지 보여 준다. 레이블 없는 `break`는 안쪽 반복만 떠나고, `break 'outer`는 바깥 반복까지 떠난다.

```mermaid
flowchart TD
  S["시작"] --> O["바깥 반복: r 선택"]
  O -->|"r이 남아 있음"| I["안쪽 반복: c 선택"]
  O -->|"r이 소진됨"| E["반복 종료 뒤 코드"]
  I -->|"c가 소진됨"| O
  I -->|"c가 남아 있음"| T{"grid[r][c]가 4인가"}
  T -->|"아니오: 다음 c"| I
  T -->|"예: break outer"| E
```

위 그림에서 `break`만 썼다면 "예" 화살표가 안쪽 반복의 끝으로 가서 `r`의 다음 차례가 이어진다. 바깥 반복을 계속 돌면서 이미 찾은 값을 덮어쓰는 결함이 생길 수 있다. 레이블이 있어야 "찾았으니 모두 끝낸다"를 코드로 표현할 수 있다. `continue 'rows`는 "예" 화살표가 안쪽 반복이 아니라 바깥 반복의 다음 `r` 선택으로 가게 한다.

### 반복 횟수를 구하는 방법

`for i in a..b`가 실행되는 횟수는 `b > a`이면 `b - a`, 아니면 0이다. `a..=b`는 `a <= b`이면 `b - a + 1`, 아니면 0이다. 경계 오류(off-by-one)는 대부분 이 두 식의 `+1`을 잊거나 끝 제외와 끝 포함을 혼동해서 생긴다. 배열을 훑을 때 길이가 5인 배열에 `0..=arr.len()`을 쓰면 마지막 반복에서 `arr[5]`를 읽는다.

```rust
let arr = [4, 8, 15, 16, 23];
let mut sum = 0;
for i in 0..=arr.len() {
    sum += arr[i];
}
```

이 코드를 `fn main()` 안에 넣으면 컴파일은 되지만 실행하면 패닉이 일어난다. 표준 오류의 핵심 두 줄은 다음과 같다(그 앞의 `thread 'main'`과 스레드 번호는 실행 환경에 따라 달라지므로 뺐다).

```text
panicked at src/main.rs:5:16:
index out of bounds: the len is 5 but the index is 5
```

배열 인덱스의 범위 검사는 실행 중에 이루어지고, 범위를 벗어나면 Rust가 프로그램을 중단시킨다. 이 점은 Java의 `ArrayIndexOutOfBoundsException`과 같지만 예외가 아니라 패닉이다. 오류와 패닉의 처리는 R07에서 다룬다.

### 표현식으로서의 반복

`loop`가 값을 내는 방식은 `if`와 같은 원리다. 블록이 마지막 표현식으로 값을 내듯, `loop`는 `break`가 가져가는 값으로 표현식의 값을 정한다. 이 값 하나가 `let first_over = loop { ... };`의 `first_over`가 된다. `loop` 뒤에는 세미콜론이 붙는다. `let` 문이 끝나는 자리이기 때문이다.

## 실행 예제

{{example:R03-L01-X01}}

`temp`가 23이므로 `temp >= 30`은 거짓이고 `temp >= 20`이 참이어서 두 번째 갈래의 `"따뜻하다"`가 `label`이 된다. `abs`의 `if`도 한 줄로 쓴 표현식이다. 정수를 조건으로 쓸 수 없으므로 `items != 0`으로 비교해 `bool`을 만든다. 마지막 줄이 범위의 경계를 보여 준다. `1..5`는 1, 2, 3, 4의 네 번, `1..=5`는 다섯 번, `5..3`은 빈 범위라 0번 실행된다. 반복 변수를 쓰지 않아 `_i`로 이름 지은 것은 사용하지 않는 변수에 대한 컴파일러 경고를 피하는 관례다.

{{example:R03-L01-X02}}

`(0..5).rev()`는 4부터 0까지, `(0..10).step_by(3)`은 0, 3, 6, 9를 낸다. `10`은 끝 제외라서 나오지 않는다. 세 번째 줄에서 `rev`를 먼저 적용해 10, 9, ..., 1의 순서를 만든 뒤 4칸씩 건너뛰므로 10, 6, 2가 된다. 배열 `arr`는 인덱스 `0..arr.len()`으로 합을 구하고, `for x in arr`로 훑어 최댓값을 구한다. 두 번째 방식에서는 원소가 복사되어 `x`에 담긴다. `continue`는 짝수일 때 `odd_sum += n`을 건너뛰어 홀수의 합 25를 만든다(1 + 3 + 5 + 7 + 9).

{{example:R03-L01-X03}}

첫 부분은 `n`이 3, 9, 27, 81, 243으로 커지다가 처음 100을 넘는 243에서 `break n`으로 값을 돌려준다. 두 번째 부분의 `break 'outer;`는 `grid[1][1]`에서 4를 찾는 즉시 두 `for`를 모두 끝낸다. 세 번째 부분에서 `continue 'rows`는 어떤 행에서 8 이상인 값을 하나 찾으면 그 행의 나머지 열을 보지 않고 다음 행으로 간다. 8 이상인 값이 있는 행은 `[9, 4, 6]`의 9와 `[5, 8, 1]`의 8이 있는 두 행이므로 결과는 2개다. 마지막 부분은 레이블 붙은 `loop`가 `break 'search (r, c, count)`로 튜플을 돌려준다. 6은 `grid[1][2]`에 있고, 그 칸까지 `3, 7, 2, 9, 4, 6`의 여섯 칸을 확인했다. 끝에 `break 'search (9, 9, count)`를 둔 이유는 `loop`의 모든 탈출 경로가 같은 타입의 값을 내야 하기 때문이다. 이 예제의 `loop` 안 `for`는 한 번 돌고 끝나므로, 6이 없을 때를 위한 탈출구가 필요하다는 점을 보이기 위한 것이다.

## 오류 예제

{{example:R03-L01-X04}}

컴파일러가 낸 메시지는 다음과 같다.

```text
error[E0308]: mismatched types
 --> src/main.rs:5:8
  |
5 |     if count {
  |        ^^^^^ expected `bool`, found integer
```

`count`는 정수라서 조건 자리의 `bool`과 타입이 맞지 않는다. E0308은 "타입이 일치하지 않는다"는 일반적인 오류 코드이고, 이 경우에는 기대한 타입이 `bool`이라는 점이 메시지에 직접 드러난다. 고치는 방법은 의도를 비교식으로 쓰는 것이다. 항목이 있다는 뜻이라면 `if count != 0`, 양수라는 뜻이라면 `if count > 0`이다. 의도가 비교식에 적히므로 읽는 사람이 "0이 아니면"인지 "0보다 크면"인지 추측하지 않아도 된다.

{{example:R03-L01-X05}}

```text
error[E0308]: `if` and `else` have incompatible types
 --> src/main.rs:5:49
  |
5 |     let result = if score >= 60 { "합격" } else { 0 };
  |                                   ------          ^ expected `&str`, found integer
  |                                   |
  |                                   expected because of this
```

첫 갈래가 `&str`을 냈으므로 컴파일러는 `if` 전체의 타입을 `&str`로 잡고, 두 번째 갈래의 정수 `0`을 오류로 지적한다. 화살표와 밑줄이 어느 갈래가 기준이 되었는지(`expected because of this`)까지 알려 준다. 고치려면 두 갈래가 같은 타입을 내게 한다. 합격과 불합격을 모두 문자열로 쓰거나(`"불합격"`), 모두 숫자 코드로 쓴다(`1`과 `0`). 갈래마다 다른 종류의 값을 내고 싶다면 R06에서 배울 열거형이 필요하다. `&str`은 "문자열 리터럴의 타입"이라는 정도로만 읽으며, 원리는 R05에서 다룬다.

## 흔한 오해와 실패 원인

**"`if (cond) { }`처럼 괄호를 쳐야 한다."** 필요 없다. 괄호는 컴파일되지만 경고가 나온다. 반대로 중괄호는 생략할 수 없다.

**"0은 거짓, 0이 아니면 참이다."** C의 규칙이다. Rust와 Java에서는 정수가 조건이 될 수 없다. `bool`을 만드는 비교식을 쓴다.

**"`if`는 문장이라서 값을 못 낸다."** Rust에서는 표현식이다. 갈래의 마지막 표현식이 값이 된다. 반대로 갈래 안의 마지막 줄에 세미콜론을 붙이면 값이 `()`가 되어 타입 오류가 난다는 점은 [함수와 표현식](lesson:R02-L04)에서 본 것과 같은 원리다.

**"`a..b`는 b를 포함한다."** 포함하지 않는다. 포함하려면 `a..=b`를 쓴다. 반복 횟수가 하나 모자라거나 남는 오류의 가장 흔한 원인이다.

**"`5..3`으로 거꾸로 센다."** 빈 범위가 되어 한 번도 실행되지 않는다. 거꾸로 세려면 범위를 작은 값에서 큰 값으로 쓰고 `rev`를 붙인다. 5, 4를 원하면 `(4..6).rev()`나 `(4..=5).rev()`, 4, 3을 원하면 `(3..5).rev()`다. `rev`는 범위의 값을 뒤집을 뿐 경계를 바꾸지 않으므로 어떤 값이 나오는지는 뒤집기 전의 범위로 따진다.

**"`while`도 `break 값`으로 결과를 돌려줄 수 있다."** 돌려줄 수 없다(E0571). 조건이 거짓이 되어 끝나는 경로에는 줄 값이 없기 때문이다.

**"바깥 반복을 끝내려고 플래그 변수를 만들어야 한다."** Java에서도 레이블로 해결할 수 있었지만 흔히 플래그를 쓴다. Rust에서는 `break '레이블`이나 `loop`의 `break 값`으로 상태 변수 없이 쓰는 편이 읽기 쉽다.

**"레이블 `'outer`는 `char` 리터럴과 같다."** 문법이 다르다. `'a'`는 닫는 따옴표가 있는 문자 리터럴이고 `'outer`는 뒤에 따옴표가 없는 이름이다.

## 실무 적용과 한계

- **처음 찾은 값을 돌려주는 탐색**은 `loop`와 `break 값`, 또는 레이블로 쓴다. 2차원 격자에서 조건을 만족하는 첫 좌표를 찾는 코드가 대표적이다. 찾지 못한 경우를 어떻게 표현할지는 이 단계에서 `(9, 9, count)` 같은 임시 값이나 `bool`을 따로 두는 방법밖에 없다. 값이 없을 수 있음을 타입으로 표현하는 방법은 R07의 `Option`에서 정식으로 다룬다.
- **구간 처리**에서는 끝 제외 `a..b`를 기본으로 쓴다. 길이 n의 구간을 `0..n`으로 쓰면 길이와 반복 횟수가 일치하고, 이어 붙이는 구간(`0..k`, `k..n`)이 겹치지 않는다. 입력 설명이 "1부터 N까지"처럼 양 끝을 포함할 때는 `1..=n`이 입력 설명과 코드를 일치시킨다.
- **체나 격자 같은 배열 알고리즘**에서 `step_by`는 "k의 배수만 방문한다"를 한 줄로 쓰게 해 준다. 시작 값과 끝 값, 끝 포함 여부를 어떻게 정하는지에 따라 결과가 달라지므로 경계값을 직접 손으로 추적해 확인한다.
- **인덱스 반복의 한계.** `0..arr.len()`은 직관적이지만 인덱스를 잘못 계산하면 실행 중에 패닉이 난다. 인덱스 없이 원소를 훑는 방법은 R05의 참조와 R11의 반복자에서 정리한다.
- **무한 반복.** `loop`는 종료 조건이 코드에서 보이지 않으므로 반복마다 상태가 정말 변하는지 확인한다. 실행 시간 제한이 있는 채점 환경에서는 종료하지 않는 코드가 시간 초과로 실패한다.

## 자기 설명 확인 문제

**Q1.** `let result = if score >= 60 { "합격" } else { 0 };`은 왜 컴파일되지 않는가? Java의 `String s = score >= 60 ? "합격" : 0;`과 비교해 설명하라.

<details><summary>모범 설명 보기</summary>

`if`는 표현식이고 `let`으로 만든 변수는 타입이 하나여야 한다. 첫 갈래가 `&str`을 내므로 `if` 전체가 `&str`이어야 하는데 두 번째 갈래는 정수를 낸다. 두 갈래의 타입이 일치하지 않아 E0308이다. Java의 문장도 컴파일 오류지만 이유가 다르다. Java의 조건 연산자는 `"합격"`과 `0`의 공통 상위 타입(`Object` 계열)을 결과 타입으로 정하므로 `var v = score >= 60 ? "합격" : 0;`이나 `Object o = ...`는 컴파일된다. 오류는 그 결과를 `String` 변수에 대입하는 데서 난다(`incompatible types`). Rust의 `if`는 두 갈래가 같은 타입이어야 하고 공통 상위 타입을 찾아 주지 않으므로, 결과를 어디에 담든 `if` 식 자체가 거부된다. 메시지는 어느 갈래를 기준으로 삼았는지까지 알려 준다.

</details>

**Q2.** `for i in 5..3 { println!("{}", i); }`는 무엇을 출력하는가? 거꾸로 5, 4를 출력하려면 어떻게 바꾸는가?

<details><summary>모범 설명 보기</summary>

아무것도 출력하지 않는다. `5..3`은 시작이 끝보다 크므로 빈 범위이고 오류가 아니다. 반복 본문은 한 번도 실행되지 않는다. 5와 4를 이 순서로 출력하려면 범위를 앞에서 뒤로 쓰고 거꾸로 훑게 한다. 끝 제외이므로 `(4..6).rev()`이고, 끝 포함으로 쓰면 `(4..=5).rev()`다. 범위의 방향은 항상 작은 값에서 큰 값이고, 순서를 뒤집는 일은 `rev`가 맡는다.

</details>

**Q3.** `while`과 `for`는 `break 값`으로 결과를 돌려줄 수 없는데 `loop`는 되는 이유는 무엇인가?

<details><summary>모범 설명 보기</summary>

표현식의 값은 끝나는 모든 경로에서 정해져 있어야 한다. `while`은 `break`로도 끝나지만 조건이 거짓이 되어서도 끝난다. 후자 경로에는 돌려줄 값이 없으므로 값을 가진 `break`와 값이 없는 종료가 한 표현식 안에 섞이게 된다. 그래서 `while`과 `for`의 값은 `()`로 고정되고 `break 값`은 E0571이다. `loop`는 조건으로 끝나는 길이 없고 `break`로만 끝나므로 모든 `break`가 같은 타입의 값을 주기만 하면 `loop` 표현식의 타입이 정해진다.

</details>

**Q4.** 2차원 배열에서 처음 만나는 조건 만족 칸을 찾을 때 레이블 없는 `break`만 쓰면 어떤 결함이 생기고 레이블이 어떻게 해결하는가?

<details><summary>모범 설명 보기</summary>

레이블 없는 `break`는 가장 안쪽 반복만 끝낸다. 안쪽 `for c`가 끝나도 바깥 `for r`은 다음 행으로 계속 진행하고, 이후 행에서 조건을 또 만족하는 칸이 있으면 "처음 찾은 값"이 뒤의 값으로 덮어써질 수 있다. 바깥 반복에 `'outer:`를 붙이고 `break 'outer;`로 쓰면 찾는 즉시 두 반복을 한꺼번에 끝낸다. 플래그 변수를 만들어 안쪽과 바깥쪽에서 각각 검사하는 방법보다 의도가 코드에 직접 보인다.

</details>

**Q5.** `for i in 0..=arr.len() { sum += arr[i]; }`는 컴파일은 되는데 실행하면 왜 중단되는가?

<details><summary>모범 설명 보기</summary>

`..=`는 끝을 포함하므로 `i`가 `arr.len()`까지 간다. 길이가 5인 배열의 유효한 인덱스는 0부터 4까지라서 마지막 반복의 `arr[5]`가 범위를 벗어난다. 컴파일러는 `i`의 값을 정적으로 추적하지 않으므로 컴파일은 통과하고, 실행 중의 범위 검사가 `index out of bounds` 패닉을 일으킨다. 길이 n의 배열 전체를 훑는 범위는 끝 제외인 `0..n`이다.

</details>

## 관련 실습

- [R03-E03 loop의 break 값과 레이블로 탐색 결과 반환하기](exercise:R03-E03): 이 강의의 `loop`와 `break 값`, 루프 레이블을 직접 사용한다. 단원의 앞쪽에 있는 문제이므로 이 강의를 마친 뒤 바로 풀 수 있다.
- [R03-E06 에라토스테네스의 체로 구간 소수 세기](exercise:R03-E06): `step_by`와 범위 반복을 쓰고, 누적 합과 표준 입력 처리도 필요하다. 이 강의와 다음 강의 [match 기초](lesson:R03-L02)를 포함해 이 단원의 강의를 모두 마친 뒤에 푸는 것을 권한다.

다음 강의 [match 기초](lesson:R03-L02)에서는 `if`가 하는 일을 여러 갈래로 넓힌 `match`를 다룬다.

## 참고 자료

- The Rust Programming Language, 3.5절 Control Flow: https://doc.rust-lang.org/book/ch03-05-control-flow.html
- The Rust Reference, if 표현식: https://doc.rust-lang.org/reference/expressions/if-expr.html
- The Rust Reference, 반복과 break 가능한 표현식(루프 레이블과 break 값): https://doc.rust-lang.org/reference/expressions/loop-expr.html
- The Rust Reference, 범위 표현식: https://doc.rust-lang.org/reference/expressions/range-expr.html
- `std::ops::Range` 문서: https://doc.rust-lang.org/std/ops/struct.Range.html
- 오류 코드 설명 E0308, E0317, E0571: https://doc.rust-lang.org/error_codes/E0308.html , https://doc.rust-lang.org/error_codes/E0317.html , https://doc.rust-lang.org/error_codes/E0571.html

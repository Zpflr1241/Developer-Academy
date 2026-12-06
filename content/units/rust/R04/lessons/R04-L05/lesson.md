---
id: R04-L05
unit: R04
title: "소유권을 고려한 함수 설계"
order: 5
summary: 값을 소비하는 함수와 되돌려 주는 함수의 차이, 튜플 반환으로 소유권과 계산 결과를 함께 돌려주는 방법, 각 단계가 Vec<String>의 소유권을 받아 넘기는 변환 파이프라인을 설계하고, 소유권만으로 API를 만들 때 생기는 번거로움에서 참조가 필요해지는 지점을 미리 확인한다.
objectives:
  - 함수 시그니처만 보고 호출 뒤 인자로 넘긴 변수를 다시 쓸 수 있는지 판단한다
  - 값을 소비하는 함수와 소유권을 되돌려 주는 함수를 목적에 맞게 설계한다
  - 튜플 반환으로 컬렉션의 소유권과 계산 결과를 함께 돌려주는 함수를 구현한다
  - 각 단계가 소유권을 받아 넘기는 변환 파이프라인을 구성하고 단계별 할당과 이동을 설명한다
  - 소유권 이동만으로 읽기 전용 함수를 만들 때의 번거로움을 설명하고 참조가 필요한 지점을 찾는다
prerequisites: [R04-L04]
estimated_minutes: 55
related_exercises: [R04-E05, R04-E08, R04-E09]
examples: [R04-L05-X01, R04-L05-X02, R04-L05-X03, R04-L05-X04]
references:
  - {title: "The Rust Programming Language, 4.1 What Is Ownership? (Ownership and Functions, Return Values and Scope)", url: "https://doc.rust-lang.org/book/ch04-01-what-is-ownership.html"}
  - {title: "The Rust Programming Language, 4.2 References and Borrowing", url: "https://doc.rust-lang.org/book/ch04-02-references-and-borrowing.html"}
  - {title: "The Rust Reference, Functions", url: "https://doc.rust-lang.org/reference/items/functions.html"}
  - {title: "std::vec::Vec", url: "https://doc.rust-lang.org/std/vec/struct.Vec.html"}
  - {title: "Rust API Guidelines, Flexibility (C-CALLER-CONTROL)", url: "https://rust-lang.github.io/api-guidelines/flexibility.html"}
  - {title: "Rust 오류 코드 E0382", url: "https://doc.rust-lang.org/error_codes/E0382.html"}
version: 1.0.0
status: published
---

## 학습 목표

이 강의를 마치면 다음을 할 수 있다.

- 함수 시그니처의 매개변수 타입과 반환 타입만 보고, 호출 뒤에 인자로 넘긴 변수를 다시 쓸 수 있는지 판단한다.
- 값을 받아 써 버리는 **소비하는 함수**와 받은 값을 다시 넘겨주는 **되돌려 주는 함수**를 목적에 맞게 설계한다.
- `(Vec<String>, usize)` 같은 튜플 반환으로 소유권과 계산 결과를 함께 돌려준다.
- `fn step(v: Vec<String>) -> Vec<String>` 형태의 단계를 이어 변환 파이프라인을 만들고, 각 단계에서 무엇이 이동하고 무엇이 새로 할당되는지 설명한다.
- 소유권만으로 읽기 전용 함수를 만들 때 생기는 번거로움을 설명하고, 참조가 필요해지는 지점을 찾는다.

## 선수 지식

- [Move: 대입, 인자 전달, 반환](lesson:R04-L03): 함수에 값을 넘기면 소유권이 매개변수로 이동하고, 반환하면 호출자에게 돌아온다.
- [Copy와 Clone](lesson:R04-L04): Copy 타입은 넘겨도 원본이 유효하고, clone은 비용이 드는 명시적 복제다.
- 튜플 반환과 구조 분해 `let (a, b) = f();`: R02-L04, R03-L03.
- Java 메서드에서 컬렉션을 인자로 넘기면 참조가 복사되어 호출자와 메서드가 같은 리스트를 공유한다는 점.

예제에서 `for line in lines`는 벡터를 소비하며 원소를 하나씩 꺼내는 반복이다. 이 동작의 원리는 다음 강의 [컬렉션과 제어 흐름 속의 Move](lesson:R04-L06)에서 다룬다. `line.trim()`, `lines.join(" | ")`, `words[i].contains(ch)` 같은 메서드 호출이 소유권을 가져가지 않는 이유는 [R05 단원](unit:R05)에서 다룬다.

## 개념과 배경

### 시그니처는 소유권 계약이다

Java에서 `int total(List<Integer> scores)`라는 시그니처는 호출자에게 소유권에 관한 정보를 주지 않는다. 메서드가 리스트를 수정할지, 어딘가에 저장해 둘지 시그니처만으로는 알 수 없고 문서나 구현을 읽어야 한다.

Rust에서는 매개변수 타입이 곧 계약이다. 이 단원에서 배운 범위에서 정리하면 다음과 같다.

| 매개변수 | 반환 | 호출자 입장에서의 의미 |
|---|---|---|
| `v: Vec<String>` | 결과만(`usize`, `String` 등) | 벡터를 넘기면 돌려받지 못한다. 함수가 **소비**한다 |
| `v: Vec<String>` | `Vec<String>` | 넘긴 벡터(또는 변환된 벡터)를 **돌려받는다** |
| `v: Vec<String>` | `(Vec<String>, usize)` | 벡터를 돌려받으면서 결과도 받는다 |
| `n: usize`, `c: char` 같은 Copy 타입 | 무엇이든 | 복사되어 넘어가므로 호출자 변수는 그대로다 |

R05에서 배울 참조 매개변수(`&T`, `&mut T`)가 이 표에 추가되면 "빌려주기만 한다"는 계약이 생긴다. 이 강의에서는 참조 없이 소유권 이동만으로 설계하면서 각 계약의 장단점을 직접 확인한다.

### 소비하는 함수가 자연스러운 경우

값을 받아 다른 형태로 바꾸고 원래 값은 더 필요 없는 경우에는 소유권을 받는 것이 가장 자연스럽다.

- 줄 목록을 받아 하나의 보고서 문자열로 합친다.
- 작업을 받아 큐에 넣는다(값이 큐 안으로 들어간다).
- 벡터를 받아 두 개의 벡터로 나눈다(원소들이 새 벡터로 옮겨 간다).

이런 함수는 받은 값의 내부 자원(힙 버퍼, 원소)을 복사 없이 재사용할 수 있다는 장점이 있다. 호출자가 원본을 계속 쓰고 싶다면 호출자가 `clone()`을 해서 넘기면 되므로 선택권도 호출자에게 남는다.

### 되돌려 주는 함수가 필요한 경우

받은 값을 수정하거나 조사만 하고 호출자가 계속 써야 하는 경우, 소유권만 쓰는 설계에서는 받은 값을 반환해야 한다. 결과가 따로 있으면 튜플로 묶어 함께 반환한다. 동작은 하지만 호출하는 쪽 코드가 `let (v, n) = f(v);`처럼 매번 값을 다시 받아야 한다는 비용이 있다. 이 비용이 이 강의 끝에서 참조가 필요해지는 이유가 된다.

## 문법과 사용법

### 받은 값을 고쳐서 돌려주기: `mut` 매개변수

```rust
fn add_line(mut lines: Vec<String>, line: String) -> Vec<String> {
    lines.push(line);
    lines
}
```

`mut lines`의 `mut`는 함수 안의 변수 `lines`를 수정 가능하게 만드는 **바인딩 속성**이다. 타입의 일부가 아니므로 호출자는 `mut` 변수를 넘길 필요가 없다. 소유권을 넘겨받은 순간 그 값은 함수의 것이므로, 함수가 자기 변수를 `mut`로 선언해 고치는 것은 호출자와 무관하다. 호출자는 다음처럼 섀도잉으로 돌려받는다.

```rust
let lines = Vec::new();
let lines = add_line(lines, String::from("부팅"));
```

### 결과와 함께 돌려주기: 튜플 반환

```rust
fn longest_len(words: Vec<String>) -> (Vec<String>, usize) {
    let mut max = 0;
    // ... words를 읽어 max 계산 ...
    (words, max)
}

let (words, max) = longest_len(words);
```

반환 튜플의 첫 원소로 소유권을, 두 번째 원소로 결과를 돌려준다. 호출 쪽에서는 구조 분해로 둘을 나누어 받는다.

### 파이프라인: 단계마다 소유권을 받아 넘기기

```rust
fn step_a(v: Vec<String>) -> Vec<String> { /* ... */ v }
fn step_b(v: Vec<String>) -> Vec<String> { /* ... */ v }

let result = step_b(step_a(input)); // input → step_a → step_b → result
```

중첩 호출은 안쪽부터 실행된다. `input`의 소유권은 `step_a`의 매개변수로, `step_a`의 반환값은 바로 `step_b`의 매개변수로, `step_b`의 반환값은 `result`로 이동한다. 중간 결과를 담는 변수가 없으므로 중간 값을 실수로 다시 쓸 수도 없다.

## 동작 원리

### 소유권이 흐르는 경로

예제 `X03`의 파이프라인에서 소유권이 어떻게 흐르는지 그린다.

```mermaid
flowchart LR
  RAW["main의 raw<br/>Vec: 5줄"] -- "이동" --> T["trim_all<br/>lines 소비<br/>새 String 5개 생성"]
  T -- "반환: 이동" --> D["drop_blank<br/>lines 소비<br/>빈 줄 2개 해제<br/>남은 String은 이동만"]
  D -- "반환: 이동" --> N["number<br/>lines 소비<br/>번호 붙인 String 3개 생성"]
  N -- "반환: 이동" --> R["main의 result<br/>Vec: 3줄"]
```

각 단계에서 일어나는 일을 할당 관점으로 나누어 보면 다음과 같다.

- **`trim_all`**: `line.trim()`은 원래 문자열의 일부를 가리키는 결과를 줄 뿐 새 문자열을 만들지 않는다. `.to_string()`이 그 내용으로 새 `String`을 할당한다. 원래 `String`은 반복 한 번이 끝날 때 해제된다. 즉 줄마다 할당 한 번과 해제 한 번이 일어난다.
- **`drop_blank`**: 비지 않은 줄은 `out.push(line)`으로 **이동**만 한다. 힙 버퍼 할당이나 복사가 없다. 빈 줄은 `push`하지 않으므로 그 반복이 끝날 때 해제된다.
- **`number`**: `format!`이 번호를 붙인 새 `String`을 만든다. 원래 줄은 반복이 끝날 때 해제된다.
- 각 단계가 끝나면 입력으로 받은 벡터의 버퍼(원소들을 담던 배열)가 해제된다. 원소는 이미 다른 곳으로 이동했거나 해제되었으므로 버퍼만 반납된다.

어느 단계에서도 같은 데이터를 두 곳이 소유하지 않고, 해제되는 값은 정확히 한 번 해제된다. 각 단계의 시그니처가 `Vec<String> -> Vec<String>`이므로 단계를 빼거나 순서를 바꾸는 것도 타입만 맞추면 된다.

### 튜플 반환의 비용

`(Vec<String>, usize)`를 반환할 때 복사되는 것은 벡터의 손잡이 24바이트와 `usize` 8바이트, 즉 튜플의 스택 부분뿐이다(64비트 대상 기준). 원소 문자열이 몇 개든 힙 데이터는 그대로 있다. 따라서 "되돌려 주는 함수"는 실행 비용 면에서는 거의 공짜다. 문제는 실행 비용이 아니라 **코드의 번거로움**이다.

### Copy 인자는 다르게 흐른다

예제 `X02`의 `count_containing(words, target)`에서 `target`은 `char`이므로 복사되어 넘어간다. 함수가 그 값을 돌려주지 않아도 `main`의 `target`은 그대로 남아 이후 출력에 쓸 수 있다. 같은 호출에서 `words`는 이동하고 `target`은 복사되는 것이다. 매개변수를 설계할 때 Copy 타입은 소유권 문제를 일으키지 않으므로 그냥 값으로 받으면 된다.

## 실행 예제

{{example:R04-L05-X01}}

`add_line`은 벡터를 받아 한 줄을 넣고 돌려준다. `main`은 매번 `let lines = add_line(lines, ...)`로 돌려받은 벡터를 같은 이름에 다시 묶는다. 이 섀도잉은 새 변수를 만들지만 이전 `lines`는 이미 이동됨 상태이므로 해제할 것이 없다. 세 번 호출한 뒤 `lines.len()`이 3이다.

`into_report`는 벡터를 받아 문자열을 만들고 벡터는 돌려주지 않는다. 호출 뒤 `main`에는 `lines`를 쓸 방법이 없고, 벡터와 세 문자열은 `into_report`가 끝날 때 해제된다. 함수 이름의 `into_` 접두사는 "받은 값을 소비해 다른 것으로 바꾼다"는 Rust 표준 라이브러리의 이름 관례(`into_iter`, `into_bytes` 등)를 따른 것이다.

{{example:R04-L05-X02}}

`longest_len`과 `count_containing`은 벡터를 읽기만 하지만 소유권을 받았으므로 튜플로 돌려준다. 호출 쪽은 `let (words, max) = longest_len(words);`처럼 받은 벡터를 다시 `words`에 묶어야 다음 호출에 넘길 수 있다. 마지막 줄에서 벡터를 `{:?}`로 출력할 수 있는 것은 두 함수가 모두 소유권을 돌려주었기 때문이다. `target`은 `char`라서 돌려받지 않았는데도 계속 쓸 수 있다.

결과는 맞지만, 읽기만 하는 함수를 부를 때마다 벡터를 넘기고 다시 받는 코드가 반복된다는 점을 기억해 둔다.

{{example:R04-L05-X03}}

입력 5줄 중 공백뿐인 줄과 빈 줄이 제거되어 3줄이 남고, 앞뒤 공백이 다듬어진 뒤 번호가 붙었다. `"\t셋째 줄"`의 탭도 `trim()`이 공백 문자로 처리해 제거한다. `main`에서 `raw`는 `trim_all`에 넘어간 뒤 다시 쓰이지 않고, 중간 결과는 이름 없이 다음 단계로 바로 넘어간다.

각 단계가 `Vec::with_capacity(lines.len())`로 결과 벡터를 만드는 것은 [R04-L01](lesson:R04-L01)에서 본 재할당 줄이기다. `drop_blank`는 실제 결과가 입력보다 적을 수 있으므로 약간의 여유 공간이 남지만, 재할당이 없다는 이점이 더 크다.

## 오류 예제

{{example:R04-L05-X04}}

```text
error[E0382]: borrow of moved value: `scores`
11 |     let scores = vec![90, 75, 88];
   |         ------ move occurs because `scores` has type `Vec<u32>`, which does not implement the `Copy` trait
12 |     let total = summarize(scores);
   |                           ------ value moved here
13 |     let count = scores.len();
   |                 ^^^^^^ value borrowed here after move
   |
note: consider changing this parameter type in function `summarize` to borrow instead if owning the value isn't necessary
 2 | fn summarize(scores: Vec<u32>) -> u32 {
   |    ---------         ^^^^^^^^ this parameter takes ownership of the value
   |    |
   |    in this function
help: consider cloning the value if the performance cost is acceptable
```

`summarize`는 합계만 계산하면 되는데 시그니처가 벡터의 소유권을 가져간다. 그래서 호출 뒤 `scores.len()`을 쓸 수 없다. 메시지의 note가 정확히 이 설계 문제를 짚는다. "소유할 필요가 없다면 매개변수를 빌리는 형태로 바꾸라"는 것이다.

지금 배운 범위 안에서 고칠 수 있는 방법을 비용과 함께 비교한다.

1. **사용 순서 바꾸기.** `let count = scores.len();`을 `summarize` 호출보다 먼저 실행한다. 이 코드에서는 가장 간단하고 비용이 없다. 하지만 호출 뒤에 벡터가 또 필요해지면 다시 막힌다.
2. **돌려받기.** `fn summarize(scores: Vec<u32>) -> (Vec<u32>, u32)`로 바꾸고 `let (scores, total) = summarize(scores);`로 받는다. 비용은 없지만 호출 코드가 번거로워진다.
3. **복제해서 넘기기.** `summarize(scores.clone())`. 원소 수만큼 복사 비용이 든다. 이 함수에는 맞지 않는 선택이다.
4. **빌리기(R05).** note가 말하는 근본 해결이다.

## 흔한 오해와 실패 원인

**"매개변수에 `mut`가 있으면 호출자의 변수도 `mut`여야 한다."** `mut`는 함수 안 바인딩의 속성이다. 소유권이 넘어온 뒤 함수가 자기 변수를 수정하는 것이므로 호출자 변수의 `mut` 여부와 무관하다. 예제 `X01`의 `main`에는 `mut`가 하나도 없다.

**"되돌려 주는 함수는 값을 복사해서 돌려주므로 느리다."** 반환도 Move다. 손잡이만 옮겨 가고 힙 데이터는 그대로다. 느려지는 것은 함수 안에서 새로 할당할 때(`to_string`, `format!`, `clone`)이다.

**"소유권을 받는 함수는 나쁜 설계다."** 소비가 목적이면 가장 좋은 설계다. 받은 원소를 복사 없이 새 컬렉션으로 옮기거나, 받은 버퍼를 그대로 고쳐서 돌려줄 수 있기 때문이다. 나쁜 것은 **읽기만 하는데** 소유권을 받는 경우다.

**"튜플 반환은 Rust의 일반적인 API 스타일이다."** 결과와 소유권을 함께 돌려주는 튜플 반환은 소유권 흐름을 연습하기에는 좋지만, 실무 코드에서 읽기 전용 함수를 이렇게 만드는 일은 드물다. 그런 함수는 R05의 빌림으로 만든다. 튜플 반환이 실무에서 자연스러운 경우는 벡터를 두 개로 나누어 둘 다 돌려주는 것처럼 반환하는 값들이 모두 새로 만들어진 결과일 때다.

**"파이프라인 단계마다 벡터 전체가 복사된다."** 단계 사이의 전달은 손잡이 이동이다. 원소 문자열이 새로 만들어지는지는 단계의 구현(`to_string`, `format!`을 쓰는지, `push(line)`으로 옮기는지)에 달려 있다.

## 실무 적용과 한계

- **소비가 목적이면 `T`를 받는다.** 받은 값을 저장하거나(구조체 필드, 컬렉션), 다른 타입으로 변환하거나, 쪼개서 옮기는 함수는 소유권을 받는다. 호출자가 원본이 필요하면 호출자가 clone해서 넘기도록 선택권을 남긴다. 함수 안에서 몰래 clone하는 것보다 비용이 드러나서 좋다.
- **변환 단계는 `T -> T`로 만든다.** 텍스트 처리, 데이터 정제처럼 단계가 이어지는 작업은 각 단계가 소유권을 받아 넘기면 중간 결과를 실수로 재사용하는 버그가 구조적으로 사라진다. 실습 [R04-E08](exercise:R04-E08)이 이 구조다.
- **결과를 여러 개 만드는 함수는 튜플로 돌려준다.** 벡터를 조건에 따라 둘로 나누는 함수는 `(Vec<T>, Vec<T>)`를 반환하는 것이 자연스럽다. 원소는 복사 없이 두 벡터로 옮겨 간다.
- **한계: 읽기 전용 함수.** 아래처럼 읽기만 하는 함수가 여러 개면 호출 코드가 소유권을 넘기고 받는 일로 가득 찬다.

```rust
let (words, max) = longest_len(words);
let (words, count) = count_containing(words, 'a');
let (words, has_empty) = any_empty(words);
// words를 쓰려면 함수마다 돌려받아야 한다
```

이것이 **참조가 필요해지는 지점**이다. R05에서 배울 참조를 쓰면 함수가 값을 빌려 읽기만 하고 소유권은 호출자에게 남는다. 시그니처는 대략 다음처럼 바뀐다. 문법은 아직 다루지 않으므로 모양만 본다.

```rust
fn longest_len(words: &Vec<String>) -> usize { /* 읽기만 한다 */ }
let max = longest_len(&words); // words는 여전히 main의 것
```

정리하면 이 강의의 기준은 다음과 같다. **소비하거나 변환해서 넘기는 함수는 소유권을 받는다. 읽기만 하거나 제자리에서 고치기만 하는 함수에는 참조가 필요하다.** 앞의 경우는 지금 배운 것으로 완성되고, 뒤의 경우는 [R05 단원](unit:R05)에서 완성한다.

## 자기 설명 확인 문제

**Q1.** `fn f(v: Vec<String>) -> usize`와 `fn g(v: Vec<String>) -> (Vec<String>, usize)`를 호출한 뒤 호출자가 할 수 있는 일은 어떻게 다른가? 시그니처만 보고 판단할 수 있는 이유는 무엇인가?

<details><summary>모범 설명 보기</summary>

두 함수 모두 매개변수 타입이 `Vec<String>`이므로 호출 시 벡터의 소유권이 함수로 이동한다. `f`는 `usize`만 반환하므로 벡터는 함수 안에서 해제되고 호출자는 다시 쓸 수 없다. `g`는 벡터를 튜플에 담아 반환하므로 호출자가 소유권을 돌려받아 계속 쓸 수 있다. Rust에서는 매개변수와 반환 타입이 소유권의 이동 방향을 정하므로 구현을 읽지 않고도 시그니처에서 이 차이가 드러난다.

</details>

**Q2.** `fn add_line(mut lines: Vec<String>, line: String) -> Vec<String>`을 호출하는 `main`의 변수가 `mut`가 아니어도 되는 이유는 무엇인가?

<details><summary>모범 설명 보기</summary>

호출하면 벡터의 소유권이 함수의 매개변수 `lines`로 이동한다. 이제 벡터는 함수의 것이고, 함수가 자기 변수를 `mut`로 선언해 수정한다. `mut`는 타입이 아니라 변수 바인딩의 속성이므로 호출자 쪽 변수의 선언과 관계가 없다. 호출자는 수정된 벡터를 반환값으로 새로 받을 뿐 자기 변수를 직접 수정하지 않는다.

</details>

**Q3.** 예제 `X03` 파이프라인에서 `drop_blank`는 새 문자열을 만들지 않는데 `trim_all`과 `number`는 만든다. 이 차이는 어디서 오며, 파이프라인 전체에서 힙 할당을 줄이려면 어디를 봐야 하는가?

<details><summary>모범 설명 보기</summary>

`drop_blank`는 받은 `String`을 그대로 `out.push(line)`으로 옮기므로 이동만 일어나고 할당이 없다. `trim_all`은 다듬은 내용으로 `to_string()`을 호출해 새 `String`을 할당하고, `number`는 `format!`으로 번호가 붙은 새 문자열을 만든다. 단계 사이의 전달은 모두 손잡이 이동이라 비용이 거의 없으므로, 할당을 줄이려면 단계 내부에서 새 값을 만드는 지점(`to_string`, `format!`, `clone`)을 찾아 기존 값을 옮기거나 재사용할 수 있는지 검토해야 한다.

</details>

**Q4.** E0382의 note가 "consider changing this parameter type ... to borrow instead if owning the value isn't necessary"라고 말할 때, "owning the value isn't necessary"를 판단하는 기준은 무엇인가?

<details><summary>모범 설명 보기</summary>

함수가 받은 값을 함수가 끝난 뒤에도 남는 곳(반환값, 다른 컬렉션이나 구조체)에 넣거나, 다른 값으로 바꾸어 원래 값을 없애는 경우에는 소유권이 필요하다. 반대로 값을 읽어서 계산 결과만 내고 값 자체는 그대로 두는 경우, 함수가 끝나면 값을 해제하거나 돌려줄 뿐이므로 소유할 필요가 없다. `summarize`는 합계만 내므로 후자에 해당하고, 빌리는 매개변수가 맞다.

</details>

## 관련 실습

권장 순서는 다음과 같다.

1. [R04-E05 튜플로 소유권과 계산 결과 함께 반환하기](exercise:R04-E05): 컬렉션의 소유권을 돌려주면서 계산 결과를 함께 반환한다. 예제 `X02`의 형태와 Copy 인자의 차이를 활용한다.
2. [R04-E08 소유권이 흐르는 텍스트 변환 파이프라인](exercise:R04-E08): 각 단계가 줄 목록의 소유권을 받아 넘기는 파이프라인으로 표준 입력을 가공한다. 예제 `X03`의 구조를 출발점으로 삼는다.
3. [R04-E09 벡터 분할 함수의 테스트 작성](exercise:R04-E09): 벡터를 받아 두 벡터로 나누어 반환하는 함수의 명세에서 경계 입력을 찾아 테스트를 작성한다. 빈 벡터, 한쪽으로만 몰리는 입력처럼 소유권이 아닌 명세의 경계에 집중한다.

## 참고 자료

- The Rust Programming Language, 4.1절 "Ownership and Functions", "Return Values and Scope": https://doc.rust-lang.org/book/ch04-01-what-is-ownership.html
- The Rust Programming Language, 4.2절 참조와 빌림(R05 미리 보기): https://doc.rust-lang.org/book/ch04-02-references-and-borrowing.html
- The Rust Reference, Functions: https://doc.rust-lang.org/reference/items/functions.html
- `Vec` 문서(`with_capacity`, `push`, `join`): https://doc.rust-lang.org/std/vec/struct.Vec.html
- Rust API Guidelines, Flexibility(호출자가 복제 여부를 결정하게 하는 설계): https://rust-lang.github.io/api-guidelines/flexibility.html
- 오류 코드 설명 E0382: https://doc.rust-lang.org/error_codes/E0382.html

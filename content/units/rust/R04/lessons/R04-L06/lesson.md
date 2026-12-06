---
id: R04-L06
unit: R04
title: "컬렉션과 제어 흐름 속의 Move"
order: 6
summary: for 반복이 into_iter로 Vec을 소비하는 이유, 인덱스로 String 원소를 꺼낼 수 없는 이유(E0507)와 remove·swap_remove·pop·into_iter·clone·mem::take 같은 대안, 분기와 반복문에서 컴파일러가 조건부 이동을 판단하는 방식과 이전 반복에서 이동된 값 오류, 이동된 변수에 새 값을 넣어 다시 쓰는 방법을 익힌다.
objectives:
  - for x in v가 벡터를 소비하는 이유를 into_iter 호출로 설명하고 반복 후 벡터를 다시 쓰는 오류를 수정한다
  - 인덱스로 String 원소를 꺼낼 수 없는 이유(E0507)를 설명하고 상황에 맞는 대안(remove, swap_remove, pop, into_iter, clone)을 고른다
  - 분기 안의 이동이 분기 뒤의 사용을 막는 이유와 반복문 안의 이동이 다음 반복에서 오류가 되는 이유를 설명한다
  - 이동된 변수에 새 값을 대입해 다시 사용할 수 있게 만드는 코드를 작성한다
prerequisites: [R04-L05]
estimated_minutes: 60
related_exercises: [R04-E07, R04-E10, R04-E11]
examples: [R04-L06-X01, R04-L06-X02, R04-L06-X03, R04-L06-X04, R04-L06-X05, R04-L06-X06, R04-L06-X07]
references:
  - {title: "The Rust Reference, Loops and other breakable expressions (Iterator loops)", url: "https://doc.rust-lang.org/reference/expressions/loop-expr.html"}
  - {title: "std::iter::IntoIterator", url: "https://doc.rust-lang.org/std/iter/trait.IntoIterator.html"}
  - {title: "std::vec::Vec (remove, swap_remove, pop)", url: "https://doc.rust-lang.org/std/vec/struct.Vec.html"}
  - {title: "std::mem::take", url: "https://doc.rust-lang.org/std/mem/fn.take.html"}
  - {title: "The Rust Programming Language, 8.1 Storing Lists of Values with Vectors", url: "https://doc.rust-lang.org/book/ch08-01-vectors.html"}
  - {title: "Rust 오류 코드 E0507", url: "https://doc.rust-lang.org/error_codes/E0507.html"}
  - {title: "Rust 오류 코드 E0382", url: "https://doc.rust-lang.org/error_codes/E0382.html"}
version: 1.0.0
status: published
---

## 학습 목표

이 강의를 마치면 다음을 할 수 있다.

- `for x in v`가 벡터를 소비하는 이유를 `into_iter` 호출로 설명하고, 반복 뒤에 벡터를 다시 쓰려는 오류를 고친다.
- `let first = names[0];`이 E0507이 되는 이유를 설명하고, 상황에 맞는 대안(`remove`, `swap_remove`, `pop`, `into_iter`, `clone`)을 고른다.
- `if` 안에서 이동한 값을 `if` 뒤에 쓸 수 없는 이유와, 반복문 안에서 이동한 값이 "이전 반복에서 이동됨" 오류를 내는 이유를 설명한다.
- 이동된 변수에 새 값을 대입해 다시 쓸 수 있게 만드는 코드를 작성한다.

## 선수 지식

- [소유권을 고려한 함수 설계](lesson:R04-L05)와 그 이전의 R04 강의 전체: Move, Copy, 해제 시점.
- `for`, `loop`, `while`, `break`와 범위 `0..n`: [R03 단원](unit:R03). R03-L04에서 `for`가 범위 반복자 위에서 동작한다는 것을 미리 보았다.
- Java의 향상된 for 문(`for (String s : list)`)은 리스트를 읽기만 하고 반복 뒤에도 리스트를 쓸 수 있었다는 점.

이 강의의 예제에서 `names.pop()`은 `Option`을 돌려준다. `Option`은 [R07 단원](unit:R07)에서 다루며 여기서는 `{:?}`로 출력한 `Some("dot")`을 "값이 있었고 그 값은 dot"으로 읽는다. `std::mem::take(&mut names[0])`의 `&mut`는 [R05 단원](unit:R05)의 가변 참조이며, 여기서는 "벡터 안의 자리를 함수에 잠시 맡긴다"는 뜻으로 주어진 형태를 그대로 사용한다. 이 강의의 학습 목표와 실습은 `take` 없이 해결할 수 있으며, `take`는 다른 대안과 비교하기 위한 미리 보기다. 반복자 일반은 R11에서 다룬다.

## 개념과 배경

### 컬렉션은 원소들의 소유자다

`Vec<String>`은 각 원소 `String`을 소유한다. 소유권 규칙은 컬렉션 안에서도 그대로 적용된다. 원소의 소유자는 벡터 하나뿐이고, 벡터가 해제되면 아직 안에 있는 원소들도 해제된다. 이 단순한 사실에서 이 강의의 모든 오류가 나온다.

- 벡터 안의 원소를 꺼내 다른 변수의 소유로 만들려면, 벡터가 그 원소에 대한 소유권을 **포기했다는 사실이 기록되어야** 한다. 그렇지 않으면 원소의 소유자가 둘이 된다.
- 벡터 전체를 반복하면서 원소를 하나씩 소유권째 넘겨받으려면, 벡터가 **통째로 소비되어야** 한다.

### 제어 흐름과 이동 추적

[R04-L03](lesson:R04-L03)의 예제들은 위에서 아래로 한 줄씩 실행되는 코드였다. 실제 코드에는 `if`, `match`, 반복문이 있어서 어떤 이동은 실행될 수도 있고 안 될 수도 있다. 컴파일러는 실행해 보지 않고 판단해야 하므로 **가능한 모든 실행 경로**를 따라가며 "이 지점에 도달했을 때 이 변수가 이동되었을 가능성이 있는가"를 계산한다. 하나의 경로라도 이동된 상태로 도달할 수 있다면 그 지점에서 변수를 쓰는 것은 거부된다. 반대로 그 경로에서 변수에 새 값을 대입하면 다시 유효해진다.

## 문법과 사용법

### 벡터를 반복하는 두 방식

```rust
for name in names { /* name: String, 소유권을 넘겨받음 */ }   // names 소비
for i in 0..names.len() { /* names[i]를 읽기만 함 */ }         // names 유지
```

첫 번째 형태는 `names`를 소비하므로 반복 뒤에 `names`를 쓸 수 없다. 원소를 다른 컬렉션으로 옮기거나 다 쓰고 버리는 경우에 알맞다. 두 번째 형태는 인덱스로 원소를 읽기만 하므로 벡터가 남는다. R05에서는 `for name in &names`라는 세 번째 형태(빌려서 반복)를 배운다. 컴파일러 help가 이미 이 형태를 제안하는 것을 오류 예제에서 볼 수 있다.

### 벡터에서 원소를 꺼내는 방법

| 방법 | 결과 | 벡터에 남는 것 | 비용 |
|---|---|---|---|
| `v.remove(i)` | i번째 원소 | 뒤 원소들이 한 칸씩 앞으로 당겨짐 | O(n) |
| `v.swap_remove(i)` | i번째 원소 | 마지막 원소가 i 자리로 옮겨짐(순서 바뀜) | O(1) |
| `v.pop()` | 마지막 원소(`Option`) | 마지막 하나가 빠짐 | O(1) |
| `for x in v` (`into_iter`) | 모든 원소를 차례로 | 벡터 자체가 소비됨 | 원소마다 O(1) |
| `v[i].clone()` | i번째 원소의 사본 | 변화 없음 | 원소 크기만큼 복제 |
| `std::mem::take(&mut v[i])` | i번째 원소 | 그 자리에 빈 값(`String::new()`) | O(1), `&mut` 필요(R05) |

`remove`와 `swap_remove`는 인덱스가 범위를 벗어나면 panic한다. `pop`은 비어 있으면 `None`을 돌려준다.

### 이동된 변수 다시 채우기

```rust
let mut current: Vec<String> = Vec::new();
// ...
groups.push(current);   // current 이동
current = Vec::new();   // 새 값 대입: current는 다시 유효
```

이동된 변수에 대입하려면 변수가 `mut`여야 한다. 대입 시점에 이전 값이 이미 이동되었으므로 해제할 것은 없다.

## 동작 원리

### `for`는 `into_iter`를 부른다

`for pattern in expr { body }`는 언어 명세상 대략 다음과 같이 풀어 쓴 코드와 같다(단순화한 형태).

```rust
let mut iter = IntoIterator::into_iter(expr);
loop {
    // iter에서 다음 값을 하나 꺼내고, 없으면 반복 종료
    // 꺼낸 값을 pattern에 묶어 body 실행
}
```

`IntoIterator::into_iter`는 `self`를 값으로 받는다. `Vec<String>`에 대한 구현은 벡터의 소유권을 받아 원소를 하나씩 **소유권째** 내주는 반복자를 만든다. 그래서 `for name in names`의 `names`는 첫 줄에서 이미 이동되고, `name`의 타입은 `String`이다. 반복이 중간에 `break`로 끝나면 아직 꺼내지 않은 원소들은 반복자가 해제될 때 함께 해제된다.

```mermaid
flowchart LR
  V["names: Vec<br/>원소 4개 소유"] -- "into_iter: 벡터 이동" --> IT["반복자<br/>남은 원소 소유"]
  IT -- "1회차: 원소 0 이동" --> N1["name = ann"]
  IT -- "2회차: 원소 1 이동" --> N2["name = christina"]
  N1 -- "push로 이동" --> S["short"]
  N2 -- "push로 이동" --> L["long"]
  IT -- "반복 끝" --> E["반복자 해제<br/>빈 버퍼 반납"]
```

이 동작은 반복 범위 `0..n`에 대한 `for`와 같은 원리다. 범위는 `Copy`가 아니지만 정수만 담고 있어서 소비되어도 눈에 띄지 않았을 뿐이다. 벡터를 소비하는 것이 기본값인 이유는 "원소의 소유권을 넘겨받는 반복"이 가장 일반적인 형태라서 그렇다. 읽기만 하는 반복은 빌림(R05)으로 명시한다.

### 인덱스는 왜 원소를 꺼낼 수 없는가

`names[0]`은 "벡터 안의 0번 자리"를 가리키는 장소 표현식이다. 언어 수준에서 이 표현식은 `Index` 트레이트의 메서드 호출을 줄여 쓴 것으로, `*names.index(0)`과 같다. `index` 메서드는 원소를 **빌려 보는 참조**(R05)를 돌려주고, `names[0]`은 그 참조가 가리키는 자리다. 빌려 온 자리에서는 값을 읽거나(Copy 타입이면 복사) 다시 빌려 줄 수는 있어도 소유권을 가져올 수는 없다. 그래서 `let first = names[0];`처럼 그 자리에서 값을 이동하려 하면 E0507이 난다. 오류 메시지의 "cannot move out of index of `Vec<String>`"가 바로 이 사실을 말한다.

이 규칙이 왜 필요한지는 이동을 허용했다고 가정해 보면 알 수 있다.

```mermaid
flowchart TB
  subgraph WRONG["허용된다고 가정하면"]
    F["first: String<br/>(ann 버퍼 소유)"]
    VV["names: Vec<br/>0번 자리에 같은 ann 손잡이가 남음"]
    B["힙: a n n"]
    F --> B
    VV --> B
  end
  WRONG --> X["names 해제 시 0번 원소를 다시 해제<br/>이중 해제"]
```

컴파일러는 변수와 필드의 이동은 추적할 수 있지만, 벡터 안의 어느 인덱스가 비었는지는 추적하지 않는다. 인덱스는 실행 중에 정해지는 값이기 때문이다. 벡터는 해제될 때 `0..len`의 모든 원소를 해제하므로, 중간에 구멍이 생기면 이중 해제가 된다. 그래서 인덱스를 통한 이동은 E0507로 금지된다. 앞의 표의 대안들은 모두 "벡터의 길이나 내용을 함께 고쳐서 구멍이 생기지 않게" 하거나(`remove`, `swap_remove`, `pop`, `take`), 벡터 전체를 소비하거나(`into_iter`), 아예 꺼내지 않고 복제하는(`clone`) 방법이다.

Copy 타입은 다르다. `let x = v[0];`(`v: Vec<i32>`)는 복사이므로 벡터에 구멍이 생기지 않고 허용된다.

### 조건부 이동과 반복문 속의 이동

컴파일러는 "변수가 이동되었을 수 있는가"를 경로 단위로 계산한다.

- **분기:** `if urgent { archive(line); }` 뒤의 지점에는 "이동된 경로"와 "이동되지 않은 경로"가 합쳐진다. 하나라도 이동된 경로가 있으므로 `line`은 이동되었을 수 있는 상태다. `urgent`가 실행 중에 늘 거짓이더라도 컴파일러는 값을 보지 않으므로 사용을 거부한다.
- **반복:** 반복문의 본문 끝은 다시 본문 처음으로 이어진다. 1회차에서 `archive(line)`으로 이동하면 2회차 시작 지점에 "이동된 상태"가 흘러 들어온다. 그래서 오류 메시지가 "value moved here, in previous iteration of loop"라고 말한다.
- **다시 채우기와 탈출:** 이동한 뒤 같은 경로에서 새 값을 대입하거나(`current = Vec::new();`), `break`나 `return`으로 그 경로가 반복문을 떠나면 이동된 상태가 다음 반복이나 이후 코드로 흘러가지 않는다. 다음 코드는 모두 컴파일된다.

```rust
for round in 0..3 {
    if round == 1 {
        archive(line);
        break;            // 이동 뒤 곧바로 반복을 떠난다
    }
}

let mut buf = String::from("a");
for i in 0..3 {
    archive(buf);
    buf = format!("next {}", i); // 다음 반복 전에 다시 채운다
}
```

조건부로 이동된 변수가 스코프 끝에서 해제되어야 하는지는 실행해 봐야 안다. 이때 rustc는 숨은 플래그를 두고 실행 중에 확인한다([R04-L02](lesson:R04-L02)의 drop flag). 이동된 값은 해제하지 않는다는 의미는 언어가 보장하고, 플래그를 쓰는 방식은 구현 세부사항이다.

## 실행 예제

{{example:R04-L06-X01}}

`for name in names`가 `names`를 소비하며 원소를 하나씩 `name`에 넘긴다. 각 `name`은 길이에 따라 `short`나 `long`으로 `push`되며 **이동**한다. 문자열 데이터의 복사는 한 번도 일어나지 않는다. 반복 뒤에 `names`는 쓸 수 없지만, 모든 원소가 새 주인을 찾았으므로 필요도 없다.

두 번째 반복은 `0..short.len()` 범위로 인덱스를 돌며 `short[i]`를 읽기만 한다. 이 방식은 벡터를 소비하지 않으므로 반복 뒤에 `short`를 `{:?}`로 다시 출력할 수 있다.

{{example:R04-L06-X02}}

같은 벡터에서 다섯 가지 방법으로 원소를 얻는다. 출력의 "남은 것"을 따라가면 각 방법이 벡터를 어떻게 바꾸는지 보인다.

- `remove(1)`은 `bob`을 꺼내고 `cid, dot, eve`를 한 칸씩 당겼다. 순서가 유지된다.
- `swap_remove(0)`은 `ann`을 꺼내고 마지막 원소 `eve`를 0번 자리로 옮겼다. 순서가 바뀌지만 당기는 작업이 없다.
- `pop()`은 마지막 `dot`을 꺼내 `Some("dot")`으로 돌려주었다. 벡터가 비어 있었다면 `None`이었을 것이다.
- `names[1].clone()`은 `cid`의 사본을 만들 뿐 벡터는 그대로다.
- `std::mem::take(&mut names[0])`은 0번 자리에 빈 문자열을 넣고 원래의 `eve`를 가져왔다. 벡터의 길이는 그대로이며 구멍 대신 "빈 값"이 남는다. `String`처럼 기본값(`Default`)이 있는 타입에만 쓸 수 있다.

{{example:R04-L06-X03}}

단어를 두 개씩 묶는다. `current`를 `groups`에 `push`하면 `current`는 이동되지만, 바로 다음 줄에서 `Vec::new()`를 대입해 다시 유효하게 만든다. 이동과 재대입이 같은 `if` 경로 안에 있으므로, `if` 뒤와 다음 반복 시작 지점에서 `current`는 언제나 유효하다. 컴파일러가 경로별로 이를 확인한다.

반복이 끝난 뒤 `if !current.is_empty() { groups.push(current); }`는 조건부 이동이다. 이 뒤에서 `current`를 쓰지 않으므로 문제가 없다. 마지막 단어 `five`는 이 경로로 세 번째 그룹이 된다.

## 오류 예제

{{example:R04-L06-X04}}

```text
error[E0507]: cannot move out of index of `Vec<String>`
5 |     let first = names[0];
  |                 ^^^^^^^^ move occurs because value has type `String`, which does not implement the `Copy` trait
help: consider borrowing here
5 |     let first = &names[0];
help: consider cloning the value if the performance cost is acceptable
5 |     let first = names[0].clone();
```

인덱스 자리에서 `String`을 이동하려 해서 거부되었다. 메시지의 두 help는 각각 "빌려서 읽기"(R05)와 "복제하기"다. 지금 배운 범위에서는 의도에 따라 고른다. 원소를 벡터에서 **빼내야** 하면 `remove`/`swap_remove`/`pop`을, 벡터를 더 쓰지 않고 모든 원소를 옮겨야 하면 `for ... in names`를, 벡터를 그대로 둔 채 독립 사본이 필요하면 `clone`을 쓴다. 이 예제처럼 출력만 하려는 경우라면 R05의 빌림이 정답이다.

{{example:R04-L06-X05}}

```text
error[E0382]: borrow of moved value: `names`
2 |     let names = vec![String::from("ann"), String::from("bob")];
  |         ----- move occurs because `names` has type `Vec<String>`, which does not implement the `Copy` trait
4 |     for name in names {
  |                 ----- `names` moved due to this implicit call to `.into_iter()`
9 |     println!("원소 수: {}", names.len());
  |                             ^^^^^ value borrowed here after move
note: `into_iter` takes ownership of the receiver `self`, which moves `names`
help: consider iterating over a slice of the `Vec<String>`'s content to avoid moving into the `for` loop
4 |     for name in &names {
```

"value moved here" 대신 "moved due to this implicit call to `.into_iter()`"라고 나온다. 코드에는 `into_iter`가 보이지 않지만 `for`가 그것을 호출한다는 앞의 설명을 컴파일러가 그대로 확인해 준다. 지금 범위에서의 해결은 반복 전에 필요한 정보를 먼저 구해 두거나(`let count = names.len();`를 반복 앞으로), 인덱스 반복으로 바꾸는 것이다. help의 `&names`는 R05에서 배운다.

{{example:R04-L06-X06}}

```text
error[E0382]: use of moved value: `line`
 6 |     let line = String::from("log");
   |         ---- move occurs because `line` has type `String`, which does not implement the `Copy` trait
 8 |     for round in 0..3 {
   |     ----------------- inside of this loop
10 |         archive(line);
   |                 ^^^^ value moved here, in previous iteration of loop
```

이동 지점과 사용 지점이 같은 줄이다. 1회차의 `archive(line)`이 이동 지점이고, 2회차의 같은 `archive(line)`이 사용 지점이다. 메시지는 "inside of this loop"로 반복문 범위를 함께 표시한다. 고치는 방법은 의도에 따라 다르다.

- 한 번만 보관하면 되는 경우: 이동 뒤 `break`로 반복을 떠난다.
- 반복마다 새 값을 보관해야 하는 경우: 반복 안에서 값을 만들거나, 이동 뒤 같은 경로에서 다시 채운다.
- 정말 같은 내용을 매번 독립된 값으로 넘겨야 하는 경우에만 `archive(line.clone())`. 이때 반복 횟수만큼 할당이 일어난다는 점을 받아들여야 한다.
- `archive`가 읽기만 한다면 매개변수를 빌리는 형태로 바꾼다(R05). note도 그렇게 제안한다.

{{example:R04-L06-X07}}

```text
error[E0382]: borrow of moved value: `line`
 6 |     let line = String::from("event");
   |         ---- move occurs because `line` has type `String`, which does not implement the `Copy` trait
10 |         let size = archive(line); // 조건이 참일 때만 이동한다
   |                            ---- value moved here
15 |     println!("원본: {}", line);
   |                          ^^^^ value borrowed here after move
```

`archive(line)`은 `urgent`가 참일 때만 실행되지만, 컴파일러는 `urgent`의 값을 모른다고 가정하고 "이동되었을 수 있다"고 판단한다. 고치는 방법은 분기 뒤의 모든 경로에서 `line`이 유효하도록 만드는 것이다. 예를 들어 출력을 분기 앞으로 옮기거나, `if` 안에서 이동한 뒤 새 값을 대입하거나(`line`을 `mut`로 선언), `if urgent { ... } else { println!(...) }`처럼 이동하지 않은 경로에서만 사용한다.

## 흔한 오해와 실패 원인

**"`for x in v`는 Java의 향상된 for처럼 읽기만 한다."** Rust의 기본 `for`는 `into_iter`로 벡터를 소비한다. 읽기만 하는 반복은 인덱스 반복이나 R05의 `&v` 반복으로 명시해야 한다. Java에 익숙할수록 가장 자주 만나는 오류다.

**"`v[i]`로 원소를 꺼낼 수 없으니 벡터 원소는 옮길 수 없다."** 인덱스 **표현식으로** 옮길 수 없을 뿐이다. `remove`, `swap_remove`, `pop`, `into_iter`는 모두 원소를 복사 없이 옮긴다. 이 메서드들은 벡터의 길이나 내용을 함께 고쳐서 소유자가 둘이 되지 않게 한다.

**"조건이 항상 거짓이면 컴파일러도 알아서 허용한다."** 이동 검사는 값이 아니라 경로를 본다. 조건식이 상수처럼 보여도 "이동될 수 있는 경로"가 코드에 있으면 이동된 것으로 취급한다.

**"반복문 안에서 이동했다면 반복문 안에서는 다시 쓸 수 없다."** 이동 뒤 같은 경로에서 새 값을 대입하면 다음 반복에서 다시 쓸 수 있다. 예제 `X03`과 `buf` 코드 조각이 그 형태다.

**"`swap_remove`는 `remove`보다 항상 좋다."** 빠르지만 순서를 바꾼다. 순서가 의미 있는 목록(정렬된 목록, 입력 순서를 유지해야 하는 줄 목록)에서는 결과를 틀리게 만든다.

**"`mem::take`는 원소를 꺼내고 벡터에서 지운다."** 지우지 않는다. 기본값으로 바꿔 둔다. 길이가 유지되므로 나중에 빈 문자열 원소가 남아 있다는 점을 처리해야 한다.

## 실무 적용과 한계

- **분류와 재배치는 `into_iter`로 한다.** 입력 목록을 조건에 따라 여러 목록으로 나누거나 재배치할 때 `for x in v`로 원소를 옮기면 복제가 전혀 필요 없다. 실습 [R04-E10](exercise:R04-E10)이 이 기술을 요구한다.
- **작업 큐 처리.** 처리할 항목을 `Vec`에 쌓고 `pop`으로 하나씩 꺼내 처리하는 패턴은 깊이 우선 탐색이나 작업 목록 처리에서 흔하다. `pop`이 `Option`을 돌려주는 이유는 비어 있는 경우를 타입으로 강제하기 위해서이며 R07에서 `while let`과 함께 완성한다.
- **순서가 중요하지 않은 집합에서는 `swap_remove`.** 예를 들어 활성 연결 목록에서 끊긴 연결을 제거할 때 O(1)로 제거할 수 있다.
- **반복 중에 벡터 자체를 바꾸는 것은 별도 문제다.** 벡터를 빌려서 반복하면서(`for x in &v`, R05) 같은 벡터에 `push`하거나 `remove`하는 코드는 이 강의의 이동 규칙이 아니라 R05의 빌림 규칙에 걸린다. Java의 `ConcurrentModificationException`이 실행 중에 잡는 문제를 Rust는 컴파일 단계에서 잡는다. 반면 인덱스 반복 `for i in 0..v.len()`은 범위를 반복 시작 때 한 번 계산하므로 본문에서 벡터를 바꿔도 컴파일되며, 이때 길이가 줄면 인덱스 범위 초과 panic이 날 수 있다.
- **한계: 원소를 읽기만 할 때.** 이 강의의 많은 오류는 "읽기만 하고 싶은데 소유권이 움직인다"에서 나온다. 인덱스 반복과 순서 조정으로 대부분 피할 수 있지만, 자연스러운 해결은 R05의 빌림이다.

## 자기 설명 확인 문제

**Q1.** `for name in names` 뒤에 `names.len()`을 쓰면 E0382가 나는 이유를, 코드에 보이지 않는 함수 호출을 들어 설명하라.

<details><summary>모범 설명 보기</summary>

`for` 반복은 반복할 값에 대해 `IntoIterator::into_iter`를 호출한다. 이 함수는 `self`를 값으로 받으므로 `names`의 소유권이 반복자로 이동한다. `Vec<String>`의 반복자는 원소를 하나씩 소유권째 `name`에 넘겨준다. 반복이 끝나면 벡터는 이미 반복자에 의해 소비되었으므로 `names`는 이동됨 상태이고, 그 뒤 `names.len()`은 이동된 값을 사용하는 것이 된다. 컴파일러 메시지가 "moved due to this implicit call to `.into_iter()`"라고 표시하는 이유다.

</details>

**Q2.** `Vec<i32>`에서는 `let x = v[0];`이 되는데 `Vec<String>`에서는 E0507이 나는 이유는 무엇인가? `remove(0)`은 왜 허용되는가?

<details><summary>모범 설명 보기</summary>

`i32`는 Copy이므로 `v[0]`의 값을 복사할 뿐 벡터의 원소는 그대로 남는다. `String`은 Copy가 아니므로 `v[0]`을 값으로 쓰면 이동이 되는데, 컴파일러는 벡터 안의 어느 인덱스가 비었는지 추적하지 않는다. 이동을 허용하면 벡터는 그 원소를 여전히 소유한다고 여기고 해제할 때 다시 해제하므로 이중 해제가 된다. `remove(0)`은 원소를 꺼내면서 뒤 원소들을 당기고 길이를 줄여 벡터의 내용을 함께 고치므로, 꺼낸 원소의 소유자는 반환값 하나뿐이 된다.

</details>

**Q3.** 반복문 안의 `archive(line)`에서 오류 메시지가 "in previous iteration of loop"라고 말하는 이유는 무엇이며, `break`를 이동 바로 뒤에 넣으면 왜 오류가 사라지는가?

<details><summary>모범 설명 보기</summary>

반복문의 본문 끝은 다음 반복의 시작으로 이어지는 경로다. 1회차에서 `line`이 이동되면 그 상태가 2회차 시작으로 흘러 들어가고, 2회차의 같은 `archive(line)`은 이미 이동된 값을 다시 이동하려는 것이 된다. 이동 지점과 사용 지점이 같은 줄이라서 메시지가 "이전 반복에서 이동되었다"고 설명한다. 이동 직후 `break`하면 이동된 상태로 반복 시작에 돌아가는 경로가 사라진다. 반복문 뒤에서 `line`을 쓰지 않는다면 어떤 경로에서도 이동된 값을 다시 쓰지 않으므로 허용된다.

</details>

**Q4.** 예제 `X03`에서 `groups.push(current);` 다음 줄의 `current = Vec::new();`를 지우면 어떤 오류가 어디에서 나겠는가? 그 이유를 경로로 설명하라.

<details><summary>모범 설명 보기</summary>

`current`가 두 개를 모아 `groups`로 이동한 뒤 다시 채워지지 않으므로, 그 경로는 이동된 상태로 다음 반복의 시작과 반복문 뒤에 도달한다. 그러면 다음 반복의 `current.push(word)`와 반복문 뒤의 `current.is_empty()`가 모두 이동된 값을 사용하는 코드가 되어 E0382가 난다. 실제 rustc 1.96은 같은 이동 지점에서 생긴 오류를 하나로 묶어, 반복문 뒤의 `current.is_empty()`를 "value borrowed here after move"로, `groups.push(current)`를 "value moved here, in previous iteration of loop"로 표시한다. 재대입이 있으면 이동이 일어나는 경로에서도 `current`가 다시 유효해진 상태로 다음 반복과 반복문 뒤로 이어지므로 오류가 없다.

</details>

## 관련 실습

권장 순서는 다음과 같다.

1. [R04-E07 반복문과 인덱스 접근의 이동 오류 수정](exercise:R04-E07): `for` 반복이 컬렉션을 소비하는 문제와 인덱스로 원소를 꺼내려는 E0507을 원인에 맞는 방법으로 고친다. 오류 예제 `X04`, `X05`의 메시지 분석을 먼저 복습한다.
2. [R04-E10 복제 없이 문자열 벡터 재배치하기](exercise:R04-E10): `clone` 없이 원소의 소유권을 옮겨 벡터를 분할하고 교차 병합한다. 예제 `X01`, `X02`의 기법이 핵심이다.
3. [R04-E11 부분 이동과 조건부 이동 오류 수정](exercise:R04-E11): 튜플·구조체의 부분 이동([R04-L03](lesson:R04-L03))과 분기·반복 속 조건부 이동이 섞인 오류를 소유권 흐름을 다시 설계해 고친다. 이 단원의 마지막 문제로 푼다.

## 참고 자료

- The Rust Reference, 반복 표현식과 `for`의 풀어 쓴 형태: https://doc.rust-lang.org/reference/expressions/loop-expr.html
- `std::iter::IntoIterator` 문서: https://doc.rust-lang.org/std/iter/trait.IntoIterator.html
- `Vec` 문서(`remove`, `swap_remove`, `pop`, `into_iter`): https://doc.rust-lang.org/std/vec/struct.Vec.html
- `std::mem::take` 문서: https://doc.rust-lang.org/std/mem/fn.take.html
- The Rust Programming Language, 8.1절 벡터: https://doc.rust-lang.org/book/ch08-01-vectors.html
- 오류 코드 설명 E0507, E0382: https://doc.rust-lang.org/error_codes/E0507.html , https://doc.rust-lang.org/error_codes/E0382.html

---
id: R04-L03
unit: R04
title: "Move: 대입, 인자 전달, 반환"
order: 3
summary: Move가 스택에 있는 값의 바이트만 복사하고 원본 변수를 사용할 수 없게 만드는 방식을 메모리 그림으로 이해하고, 대입·함수 인자·반환에서 소유권과 해제 책임이 함께 옮겨 가는 흐름과 E0382 메시지를 줄 단위로 읽는 법, 튜플과 구조체의 부분 이동을 익힌다.
objectives:
  - Move가 일어날 때 복사되는 것(스택의 바이트)과 복사되지 않는 것(힙 버퍼)을 그림으로 설명한다
  - 대입, 함수 인자 전달, 반환, 컬렉션에 넣기에서 Move가 일어나는 지점을 코드에서 찾는다
  - E0382 메시지의 각 줄(move occurs because, value moved here, used/borrowed here after move)이 가리키는 위치를 찾아 원인을 설명한다
  - 튜플과 구조체의 부분 이동 후 사용할 수 있는 부분과 없는 부분을 판별한다
prerequisites: [R04-L02]
estimated_minutes: 60
related_exercises: [R04-E02, R04-E03, R04-E04]
examples: [R04-L03-X01, R04-L03-X02, R04-L03-X03, R04-L03-X04, R04-L03-X05]
references:
  - {title: "The Rust Programming Language, 4.1 What Is Ownership? (Variables and Data Interacting with Move)", url: "https://doc.rust-lang.org/book/ch04-01-what-is-ownership.html"}
  - {title: "The Rust Reference, Expressions: Moved and copied types", url: "https://doc.rust-lang.org/reference/expressions.html"}
  - {title: "The Rust Reference, Destructors", url: "https://doc.rust-lang.org/reference/destructors.html"}
  - {title: "Rust By Example, Ownership and moves", url: "https://doc.rust-lang.org/rust-by-example/scope/move.html"}
  - {title: "std::string::String::as_ptr", url: "https://doc.rust-lang.org/std/string/struct.String.html"}
  - {title: "Rust 오류 코드 E0382", url: "https://doc.rust-lang.org/error_codes/E0382.html"}
  - {title: "Rust 오류 코드 E0509", url: "https://doc.rust-lang.org/error_codes/E0509.html"}
version: 1.0.0
status: published
---

## 학습 목표

이 강의를 마치면 다음을 할 수 있다.

- `let b = a;`가 실행될 때 복사되는 것(스택의 24바이트)과 복사되지 않는 것(힙 버퍼)을 그림으로 설명한다.
- 대입, 함수 인자 전달, 반환, `push`처럼 값을 넘기는 모든 지점에서 소유권이 이동한다는 것을 알고 코드에서 그 지점을 찾는다.
- E0382 메시지의 각 줄이 무엇을 가리키는지 읽고, 이동 지점과 재사용 지점을 근거로 원인을 설명한다.
- 튜플 원소나 구조체 필드 하나만 옮긴 뒤 남은 부분은 쓸 수 있고 전체는 쓸 수 없는 이유를 설명한다.

## 선수 지식

- [스택과 힙: 값이 놓이는 자리](lesson:R04-L01): `String`은 스택의 (포인터, 길이, 용량)과 힙 버퍼로 이루어진다.
- [소유권 규칙과 스코프, Drop](lesson:R04-L02): 소유자는 하나이고, 소유자가 스코프를 벗어나면 해제된다.
- Java의 대입이 참조를 복사해 별칭을 만든다는 것: [참조와 메모리 구조: 별칭과 복사](lesson:J04-L02).
- 함수의 매개변수와 반환 타입, 튜플 필드 접근 `t.0`: [R02 단원](unit:R02).

이 강의의 일부 예제는 구조체를 쓴다. 구조체 문법은 [R06 단원](unit:R06)에서 자세히 다루며 여기서는 "이름 붙은 필드를 가진 묶음"으로 주어진 형태를 그대로 읽는다. `println!`과 `s.len()` 같은 메서드 호출이 값을 이동시키지 않는 이유(빌림)는 [R05 단원](unit:R05)에서 다룬다.

## 개념과 배경

### 대입하면 무엇이 생기는가

Java에서 `int[] b = a;`를 실행하면 참조가 복사되어 `a`와 `b`가 같은 배열을 가리키는 별칭이 된다. 둘 다 계속 쓸 수 있고, 배열 회수는 GC가 맡는다.

Rust에서 같은 일을 허용하면 어떻게 될까. `let b = a;`로 `String`의 (포인터, 길이, 용량)을 복사하면 두 변수가 같은 힙 버퍼를 가리킨다. 소유권 규칙 3에 따라 두 변수가 스코프를 벗어날 때 각각 버퍼를 해제하므로 이중 해제가 된다. 이를 피하는 방법은 세 가지가 있다.

1. 힙 버퍼까지 통째로 복사한다(깊은 복사). 안전하지만 대입할 때마다 비용이 숨어서 든다.
2. 참조 카운트를 두어 마지막 변수만 해제한다. 실행 중 비용과 공유 상태가 생긴다.
3. 스택 부분만 복사하고 **원래 변수는 더 이상 소유자가 아니라고 선언한다.**

Rust의 기본 동작은 3번이며 이를 **Move(이동)**라고 부른다. 대입 한 번의 비용은 스택 부분을 복사하는 비용뿐이고, 해제 책임은 새 변수 하나에만 있다. 1번이 필요하면 `clone()`을 명시적으로 호출한다([R04-L04](lesson:R04-L04)). 2번은 `Rc` 같은 별도 타입으로 후반 단원에서 다룬다.

### 이동은 어디에서 일어나는가

값이 한 자리에서 다른 자리로 옮겨 가는 모든 곳에서 이동이 일어난다. `Copy`가 아닌 타입(이 강의에서는 `String`, `Vec`, `Box`, `Drop`을 구현한 타입)에 대해 다음은 모두 Move다.

- 변수 대입: `let b = a;`
- 함수 인자 전달: `f(a)`는 `a`의 값을 매개변수로 옮긴다.
- 함수 반환: `return s;` 또는 마지막 표현식 `s`는 값을 호출자에게 옮긴다.
- 다른 값 안에 넣기: `v.push(s)`, `(s, 1)`, 구조체 필드 초기화.
- 패턴으로 꺼내기: `let (x, y) = pair;`, `let left = pair.0;`

언어 명세는 이를 "값 표현식 자리에서 장소(place) 표현식을 평가하면, 그 타입이 Copy면 복사하고 아니면 이동한다"고 정의한다. Copy 타입은 다음 강의의 주제다.

## 문법과 사용법

Move에는 별도 문법이 없다. 값을 넘기는 평범한 코드가 곧 Move다. 중요한 것은 이동 **후**의 규칙이다.

```rust
let a = String::from("hi");
let b = a;            // a의 값이 b로 이동. 이제 a는 "이동됨" 상태
println!("{}", b);    // 가능
// println!("{}", a); // E0382: 이동된 값을 사용
```

함수를 통한 이동은 다음 두 모양이 기본이다.

```rust
fn take(s: String) { /* s가 소유자. 함수 끝에서 해제 */ }
fn give_back(s: String) -> String { s } // 받은 것을 반환하여 소유권을 돌려준다

let s = String::from("x");
take(s);                      // 이후 s는 사용 불가
let t = String::from("y");
let t = give_back(t);         // 돌려받은 값을 다시 t라는 이름에 묶는다
```

튜플과 구조체에서는 일부만 꺼낼 수 있다.

```rust
let pair = (String::from("l"), String::from("r"));
let left = pair.0;      // pair.0만 이동 (부분 이동)
println!("{}", pair.1); // 이동하지 않은 원소는 사용 가능
// let all = pair;      // E0382: 부분적으로 이동된 값 전체를 사용
```

## 동작 원리

### 이동 전후의 메모리

`let moved = original;` 전후를 그림으로 비교한다.

```mermaid
flowchart LR
  subgraph BEFORE["이동 전"]
    O1["original: String<br/>ptr / len = 9 / cap = 9<br/>(소유자)"]
    H1["힙: 소유권 (UTF-8 9바이트)"]
    O1 -- "ptr" --> H1
  end
  subgraph AFTER["이동 후"]
    O2["original<br/>이동됨: 읽기 금지, 해제 안 함"]
    M2["moved: String<br/>ptr / len = 9 / cap = 9<br/>(새 소유자)"]
    H2["같은 힙 버퍼<br/>복사되지 않음"]
    M2 -- "ptr" --> H2
  end
  BEFORE -- "let moved = original" --> AFTER
```

이동 때 일어나는 일은 다음과 같다.

1. `original`의 스택 바이트(64비트 대상에서 24바이트)가 `moved`의 자리로 복사된다. 의미상으로는 비트 단위 복사(memcpy)다.
2. 힙 버퍼는 건드리지 않는다. 할당도, 내용 복사도 없다. `moved`의 포인터는 원래 버퍼를 그대로 가리킨다.
3. 컴파일러는 `original`을 이동됨 상태로 기록한다. 이후 `original`을 읽는 코드는 E0382로 거부하고, 스코프 끝에서 `original`을 해제하는 코드도 넣지 않는다.

3번은 이 예처럼 이동이 무조건 일어나는 코드에서는 **컴파일 시점의 기록**일 뿐이다(이동이 `if` 안에서만 일어나는 경우의 숨은 플래그는 [R04-L02](lesson:R04-L02)와 [R04-L06](lesson:R04-L06)에서 다룬다). 실행 중에 `original`의 바이트를 0으로 지우거나 표시하는 일은 일반적으로 하지 않는다. 또 1번의 바이트 복사도 최적화 과정에서 사라질 수 있다. 예를 들어 컴파일러가 처음부터 `moved`의 자리에 값을 만들거나 두 변수에 같은 스택 자리를 쓰기로 하면 복사 명령 자체가 없어진다. 이런 복사 제거는 **구현 세부사항**이고 언어가 보장하는 것은 "이동 후 원본은 쓸 수 없고, 해제는 새 소유자에서 한 번 일어난다"는 의미다.

### 함수 호출에서의 이동과 해제 책임

함수 인자도 같은 방식이다. `consume(a)`를 호출하면 `a`의 스택 바이트가 `consume`의 매개변수 자리로 옮겨 가고, `a`는 이동됨 상태가 된다. 이제 해제 책임은 매개변수에 있다. 함수가 값을 반환하지 않으면 매개변수의 스코프인 함수 본문이 끝날 때 해제된다. 값을 반환하면 해제 책임이 다시 호출자 쪽 변수로 넘어온다.

```mermaid
flowchart LR
  A["main의 a<br/>(소유자)"] -- "consume(a): 이동" --> P["consume의 매개변수 t<br/>(새 소유자)"]
  P -- "함수 끝: 반환하지 않음" --> D["t 해제<br/>힙 버퍼 반납"]
  B["main의 b"] -- "pass_through(b): 이동" --> Q["매개변수 t"]
  Q -- "t를 반환: 이동" --> C["main의 c<br/>(새 소유자)"]
```

Java에서는 메서드에 객체를 넘겨도 호출자의 참조가 그대로 남아 있었다. Rust에서는 넘기는 순간 호출자는 그 값의 소유자가 아니다. 그래서 함수 시그니처의 매개변수 타입이 `String`인지(소유권을 가져감), 나중에 배울 `&String`인지(빌려 감)가 호출자에게 중요한 정보가 된다.

### 부분 이동

튜플이나 구조체는 각 필드가 별도의 소유 대상이다. 컴파일러는 이동 상태를 변수 단위가 아니라 **필드 경로 단위**(`pair.0`, `account.owner`)로 추적한다. 그래서 필드 하나를 꺼내도 나머지 필드는 계속 쓸 수 있다. 다만 값 전체는 일부가 비었으므로 통째로 넘기거나 출력할 수 없다. 스코프가 끝나면 아직 이동되지 않은 필드만 해제된다.

한 가지 예외가 있다. `Drop`을 구현한 구조체에서는 필드를 꺼낼 수 없다. 그 구조체의 `drop` 메서드는 모든 필드가 그대로 있다고 가정하고 실행되기 때문이다. 이 경우 컴파일러는 다음과 같은 E0509를 낸다.

```text
error[E0509]: cannot move out of type `Guard`, which implements the `Drop` trait
5 |     let n = g.name;
  |             ^^^^^^
  |             |
  |             cannot move out of here
  |             move occurs because `g.name` has type `String`, which does not implement the `Copy` trait
```

## 실행 예제

{{example:R04-L03-X01}}

이동 전에 `as_ptr()`로 힙 버퍼의 시작 주소를 기록하고, 이동 후 `moved`의 주소와 비교했다. 주소 값 자체는 실행할 때마다 다를 수 있으므로 출력하지 않고 "같은가"라는 결정적인 결과만 출력한다. 결과는 `true`다. 이동은 힙 버퍼를 새로 만들지 않고 같은 버퍼의 소유권만 넘긴다는 뜻이다. 길이와 용량이 같다는 것도 스택의 세 값이 그대로 옮겨졌음을 보여 준다. "소유권"은 한글 세 글자로 UTF-8 9바이트다.

`as_ptr()`이 돌려주는 원시 포인터(`*const u8`)는 이 과정에서 직접 다루지 않는다. 여기서는 비교에만 썼다.

{{example:R04-L03-X02}}

[R04-L02](lesson:R04-L02)의 `Tracer`를 다시 써서 해제 책임이 어디로 가는지 본다. `consume(a)`를 호출하면 `a`의 소유권이 매개변수 `t`로 이동하고, `consume`이 반환할 때 `t`의 스코프가 끝나므로 `drop: a`가 "consume 호출 뒤"보다 먼저 출력된다. `main`의 `a`는 이동됨 상태이므로 `main`이 끝날 때 다시 해제되지 않는다. 출력 어디에도 `a`의 해제가 두 번 나오지 않는다.

`pass_through(b)`는 받은 값을 반환한다. 소유권은 `b`에서 매개변수로, 다시 반환값을 받은 `c`로 이동한다. 함수 안에서는 해제가 일어나지 않고, `b`의 값은 `main`이 끝날 때 `c`의 이름으로 해제된다. 같은 값이 세 개의 이름(`b`, `t`, `c`)을 거쳤지만 해제는 한 번뿐이다.

{{example:R04-L03-X03}}

`pair.0`을 `left`로 옮긴 뒤에도 `pair.1`은 쓸 수 있다. 구조체도 마찬가지로 `account.owner`만 옮기고 `account.memo`와 `account.balance`는 계속 쓴다. `balance`는 `i64`라서 `let balance = account.balance;`가 이동이 아니라 복사로 처리된다. 그래서 복사한 뒤에도 `account.balance`를 다시 읽을 수 있다. 이 차이의 원리는 다음 강의에서 다룬다.

## 오류 예제

{{example:R04-L03-X04}}

실제 rustc 1.96 출력의 핵심 줄이다.

```text
error[E0382]: borrow of moved value: `title`
 --> src/main.rs:9:28
  |
7 |     let title = String::from("rust");
  |         ----- move occurs because `title` has type `String`, which does not implement the `Copy` trait
8 |     let size = register(title);
  |                         ----- value moved here
9 |     println!("{}의 길이는 {}", title, size);
  |                                ^^^^^ value borrowed here after move
  |
note: consider changing this parameter type in function `register` to borrow instead if owning the value isn't necessary
help: consider cloning the value if the performance cost is acceptable
  |
8 |     let size = register(title.clone());
```

이 메시지는 위에서 아래로 사건의 순서대로 읽는다.

| 줄 | 의미 | 확인할 것 |
|---|---|---|
| `error[E0382]: borrow of moved value` | 이동된 값을 사용하려 했다 | 콜론 뒤에 적힌 변수 이름 |
| `move occurs because ... does not implement the Copy trait` | 이 타입은 복사가 아니라 이동된다 | 변수의 선언 위치와 타입 |
| `value moved here` | 소유권이 넘어간 지점 | 대입, 함수 호출, push 등 |
| `value borrowed here after move` | 이동 뒤에 다시 쓰려 한 지점 | 실제로 오류가 표시된 위치 |
| `note: consider changing this parameter type ...` | 함수가 소유권까지 가져갈 필요가 있는지 다시 생각하라는 제안 | 함수 시그니처 |
| `help: consider cloning ...` | 사본을 넘기는 해결책 | 비용을 감수할 만한가 |

첫 줄의 동사는 두 가지로 나온다. 이동 후 값을 **읽기만** 하는 사용(여기서는 `println!`)은 "borrow of moved value ... value borrowed here after move"로, 값을 **다시 옮기는** 사용은 "use of moved value ... value used here after move"로 표시된다. 예를 들어 `let b = a; let c = a;`는 다음처럼 나온다.

```text
error[E0382]: use of moved value: `a`
3 |     let b = a;
  |             - value moved here
4 |     let c = a;
  |             ^ value used here after move
```

해결 방법은 상황마다 다르다. `register`가 이름의 길이만 필요하다면 소유권을 가져갈 이유가 없으므로 note가 말하는 대로 빌리는 매개변수가 맞다(R05). 지금 배운 범위에서는 `register`가 이름을 돌려주게 하거나(`fn register(name: String) -> (String, usize)`), 호출 전에 필요한 정보를 먼저 계산해 두거나, 정말 독립된 사본이 필요할 때만 `clone()`을 쓴다. help가 제안한다는 이유만으로 `clone()`을 붙이는 습관은 [R04-L04](lesson:R04-L04)에서 설계 냄새로 다룬다.

{{example:R04-L03-X05}}

```text
error[E0382]: use of partially moved value: `pair`
3 |     let left = pair.0; // pair.0만 이동
  |                ------ value partially moved here
6 |     let whole = pair;
  |                 ^^^^ value used here after partial move
  = note: partial move occurs because `pair.0` has type `String`, which does not implement the `Copy` trait
```

`pair.0`은 이미 `left`가 소유하고 있다. `pair` 전체를 `whole`로 옮기면 `whole.0`과 `left`가 같은 힙 버퍼를 소유하게 되므로 규칙 2가 깨진다. 그래서 부분 이동된 값은 전체로 쓸 수 없다. 필요한 것이 `pair.1`뿐이라면 `let right = pair.1;`처럼 남은 부분만 꺼내면 된다.

## 흔한 오해와 실패 원인

**"Move는 값을 새 메모리로 깊이 옮긴다."** 옮겨지는 것은 스택에 있는 고정 크기 부분이다. `String`이 수 MB짜리 텍스트를 담고 있어도 이동 비용은 24바이트 복사와 같다. 힙 데이터는 그 자리에 있다.

**"이동 후 원본 변수의 메모리는 지워진다."** 이동됨 상태는 컴파일러의 기록일 뿐이다. 실행 중에 원본 자리를 지우지 않는 것이 일반적이다. 원본을 읽는 코드를 컴파일러가 아예 허용하지 않으므로 지울 필요가 없다.

**"`println!("{}", s)`나 `s.len()`도 s를 이동시킨다."** 이들은 값을 빌려서 읽기만 하므로 소유권이 이동하지 않는다. 그래서 이동 뒤에 이들을 쓰면 메시지가 "borrow of moved value"로 나온다. 빌림의 정체는 R05에서 다룬다.

**"함수에 넘긴 값은 함수가 끝나면 호출자에게 돌아온다."** Java의 참조 전달에 익숙하면 이렇게 생각하기 쉽다. Rust에서는 함수가 **반환하지 않는 한** 돌아오지 않는다. 매개변수의 스코프가 끝나면 값은 해제된다.

**"E0382가 나면 `.clone()`을 붙이면 된다."** 컴파일은 되지만 매번 힙 복사가 일어나고, 두 사본이 독립적으로 바뀌므로 의도와 다른 동작이 될 수 있다. 먼저 "이 함수가 정말 소유권이 필요한가", "이동 지점과 사용 지점의 순서를 바꿀 수 있는가"를 확인한다.

**"부분 이동하면 구조체 전체가 쓸 수 없게 된다."** 이동되지 않은 필드는 계속 쓸 수 있다. 쓸 수 없는 것은 값 전체를 한 번에 사용하는 경우와 이동된 필드다.

## 실무 적용과 한계

- **소유권을 넘기는 API는 "이 값은 이제 내 것"이라는 계약이다.** 예를 들어 작업 큐에 작업을 넣는 `queue.push(job)` 이후 호출자는 `job`을 수정할 수 없다. Java에서는 큐에 넣은 객체를 호출자가 몰래 수정해 생기는 버그가 있지만 Rust에서는 컴파일 단계에서 막힌다.
- **큰 값을 넘기는 비용.** 이동 비용은 스택 부분의 크기에 비례한다. `String`, `Vec`, `Box`는 작은 손잡이만 옮기므로 싸다. 반면 `[u8; 100000]` 같은 큰 배열을 값으로 넘기면 그만큼의 바이트 복사가 일어날 수 있다(최적화로 사라지기도 하지만 보장되지 않는다). 큰 데이터는 `Vec`이나 `Box`에 두고 손잡이를 옮긴다.
- **생성자와 빌더.** 값을 만들어 반환하는 함수는 반환으로 소유권을 호출자에게 넘긴다. `String::from`, `Vec::new` 모두 이 형태다. 반환은 Move이므로 큰 결과를 반환하는 것을 두려워할 필요가 없다.
- **한계: 모든 함수가 소유권을 받으면 불편하다.** 읽기만 하는 함수마다 값을 받고 돌려주는 코드는 금방 장황해진다. 이 번거로움을 [R04-L05](lesson:R04-L05)에서 직접 경험하고, R05의 빌림으로 해결한다.

## 자기 설명 확인 문제

**Q1.** `let b = a;`(a는 `String`) 이후 `a`를 쓸 수 없게 만든 설계는 어떤 문제를 피하기 위한 것인가? 스택과 힙 그림으로 설명하라.

<details><summary>모범 설명 보기</summary>

대입은 `a`의 스택 부분(포인터, 길이, 용량)을 `b`로 복사한다. 그 결과 두 변수의 포인터가 같은 힙 버퍼를 가리킨다. 두 변수를 모두 유효하게 두면 스코프가 끝날 때 둘 다 버퍼를 해제하려 하므로 이중 해제가 되고, 한쪽이 먼저 해제한 뒤 다른 쪽이 읽으면 해제 후 사용이 된다. `a`를 이동됨 상태로 만들면 버퍼의 소유자는 `b` 하나뿐이므로 해제가 정확히 한 번 일어나고, `a`를 통한 접근은 컴파일 단계에서 막힌다.

</details>

**Q2.** 수 MB짜리 텍스트를 담은 `String`을 함수에 넘기는 비용이 작은 이유는 무엇인가? 반대로 이동 비용이 클 수 있는 타입의 예를 들어라.

<details><summary>모범 설명 보기</summary>

이동은 값의 스택 부분만 복사한다. `String`의 스택 부분은 텍스트 길이와 무관하게 세 워드(64비트 대상에서 24바이트)이고 힙 버퍼는 복사하지 않는다. 반면 `[u8; 100000]`처럼 데이터를 값 안에 직접 품은 고정 길이 배열은 스택 부분 자체가 100000바이트라서, 최적화로 제거되지 않는 한 그만큼 복사된다. 큰 데이터를 자주 옮겨야 하면 `Vec`이나 `Box`에 두어 손잡이만 옮기게 만든다.

</details>

**Q3.** E0382 메시지에서 "value moved here"와 "value borrowed here after move"가 가리키는 위치는 각각 무엇이며, 수정할 때 어느 쪽을 먼저 봐야 하는가?

<details><summary>모범 설명 보기</summary>

"value moved here"는 소유권이 다른 곳으로 넘어간 지점(대입, 함수 인자, push 등)이고, "value borrowed/used here after move"는 그 뒤에 원래 변수를 다시 쓰려 한 지점이다. 오류 표시(`^^^`)는 뒤쪽에 붙지만 원인은 대개 앞쪽이다. 먼저 이동 지점에서 "이 함수나 변수가 정말 소유권을 가져가야 하는가", "이동과 사용의 순서를 바꿀 수 있는가", "받은 쪽이 돌려줄 수 있는가"를 판단하고, 그래도 독립 사본이 필요할 때만 `clone`을 고려한다.

</details>

**Q4.** 구조체에서 필드 하나만 꺼낸 뒤 다른 필드는 쓸 수 있지만 구조체 전체는 넘길 수 없는 이유는 무엇인가? Drop을 구현한 구조체에서는 왜 필드 하나도 꺼낼 수 없는가?

<details><summary>모범 설명 보기</summary>

컴파일러는 이동 상태를 필드 경로 단위로 추적한다. 꺼낸 필드는 새 변수가 소유하고, 나머지 필드는 여전히 원래 변수가 소유한다. 전체를 넘기면 이미 다른 소유자가 있는 필드까지 함께 넘기게 되어 소유자가 둘이 되므로 금지된다. Drop을 구현한 구조체는 해제될 때 `drop` 메서드가 모든 필드가 그대로 있다는 전제로 실행된다. 필드 하나가 빠진 상태로 `drop`을 실행할 수도, `drop`을 건너뛸 수도 없으므로 필드를 꺼내는 것 자체가 금지된다(E0509).

</details>

## 관련 실습

권장 순서는 다음과 같다.

1. [R04-E02 Move 이후 사용 가능 여부 예측](exercise:R04-E02): 대입과 함수 호출 뒤 어떤 변수가 유효한지 예측하는 개념 문제. 이 강의의 이동 지점 목록을 떠올리며 푼다.
2. [R04-E03 소유권을 받고 돌려주는 함수 구현](exercise:R04-E03): `String`과 `Vec`의 소유권을 받아 변환한 뒤 반환하는 함수를 직접 작성한다. `pass_through` 예제의 형태가 출발점이다.
3. [R04-E04 이동된 값 사용 오류 수정](exercise:R04-E04): E0382 메시지에서 이동 지점과 사용 지점을 찾아 함수 설계를 바꾸거나 필요한 곳에만 복제해 고친다. 위의 메시지 읽기 표를 옆에 두고 푼다.

## 참고 자료

- The Rust Programming Language, 4.1절 Move와 함수 호출: https://doc.rust-lang.org/book/ch04-01-what-is-ownership.html
- The Rust Reference, Expressions의 "Moved and copied types": https://doc.rust-lang.org/reference/expressions.html
- The Rust Reference, Destructors(부분 이동된 변수의 해제): https://doc.rust-lang.org/reference/destructors.html
- Rust By Example, Ownership and moves: https://doc.rust-lang.org/rust-by-example/scope/move.html
- `String` 문서(`as_ptr`, `len`, `capacity`): https://doc.rust-lang.org/std/string/struct.String.html
- 오류 코드 설명 E0382, E0509: https://doc.rust-lang.org/error_codes/E0382.html , https://doc.rust-lang.org/error_codes/E0509.html

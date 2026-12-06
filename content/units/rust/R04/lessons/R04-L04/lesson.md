---
id: R04-L04
unit: R04
title: "Copy와 Clone"
order: 4
summary: 대입 후에도 원본을 쓸 수 있는 Copy 타입의 조건과 암묵적 비트 복사, 힙 데이터까지 복제하는 Clone의 명시적 호출과 비용을 비교하고, derive로 두 트레이트를 구현하는 방법, Copy와 Drop이 함께 있을 수 없는 이유, clone이 타당한 경우와 설계 냄새인 경우를 구분한다.
objectives:
  - 어떤 타입이 Copy인지 판별하고 Copy가 될 수 있는 조건(모든 필드가 Copy, Drop 미구현)을 설명한다
  - Copy의 암묵적 비트 복사와 Clone의 명시적 복제를 실행 비용과 의미의 관점에서 비교한다
  - derive(Clone, Copy)와 derive(Clone)을 상황에 맞게 붙이고 E0204, E0184 오류의 원인을 설명한다
  - 주어진 clone 호출이 타당한 복제인지 소유권 설계로 없앨 수 있는 설계 냄새인지 판단한다
prerequisites: [R04-L03]
estimated_minutes: 55
related_exercises: [R04-E06, R04-E12]
examples: [R04-L04-X01, R04-L04-X02, R04-L04-X03, R04-L04-X04, R04-L04-X05]
references:
  - {title: "The Rust Programming Language, 4.1 What Is Ownership? (Stack-Only Data: Copy, Variables and Data Interacting with Clone)", url: "https://doc.rust-lang.org/book/ch04-01-what-is-ownership.html"}
  - {title: "std::marker::Copy", url: "https://doc.rust-lang.org/std/marker/trait.Copy.html"}
  - {title: "std::clone::Clone", url: "https://doc.rust-lang.org/std/clone/trait.Clone.html"}
  - {title: "The Rust Reference, Special types and traits", url: "https://doc.rust-lang.org/reference/special-types-and-traits.html"}
  - {title: "The Rust Reference, Derive", url: "https://doc.rust-lang.org/reference/attributes/derive.html"}
  - {title: "Rust 오류 코드 E0184", url: "https://doc.rust-lang.org/error_codes/E0184.html"}
  - {title: "Rust 오류 코드 E0204", url: "https://doc.rust-lang.org/error_codes/E0204.html"}
version: 1.0.0
status: published
---

## 학습 목표

이 강의를 마치면 다음을 할 수 있다.

- 주어진 타입이 Copy인지 판별하고, Copy가 되려면 모든 구성 요소가 Copy이고 Drop을 구현하지 않아야 한다는 조건을 설명한다.
- Copy의 암묵적 비트 복사와 Clone의 명시적 복제가 실행 비용과 의미에서 어떻게 다른지 비교한다.
- `#[derive(Clone, Copy)]`와 `#[derive(Clone)]`을 알맞게 선택하고, E0204와 E0184가 나는 이유를 설명한다.
- 코드의 `clone()` 호출을 보고 꼭 필요한 복제인지, 소유권 흐름을 바꿔 없앨 수 있는 설계 냄새인지 판단한다.

## 선수 지식

- [Move: 대입, 인자 전달, 반환](lesson:R04-L03): 값을 넘기면 스택 부분이 복사되고 원본이 무효화된다.
- [소유권 규칙과 스코프, Drop](lesson:R04-L02): Drop을 구현한 타입은 해제될 때 정리 코드를 실행한다.
- Java의 얕은 복사와 깊은 복사, 배열의 `clone()`과 `Arrays.copyOf`: [참조와 메모리 구조: 별칭과 복사](lesson:J04-L02).

예제의 `#[derive(...)]`와 구조체, `impl Clone for ...`는 [R06 단원](unit:R06)에서 자세히 다룬다. `clone` 메서드 시그니처의 `&self`는 [R05 단원](unit:R05)의 빌림이다. 여기서는 주어진 형태를 그대로 읽는다. 트레이트 일반은 [R08 단원](unit:R08)에서 다룬다.

## 개념과 배경

### 정수는 왜 이동하지 않는가

지난 강의의 `X03` 예제에서 `let balance = account.balance;` 뒤에도 `account.balance`를 다시 읽을 수 있었다. 그리고 R02~R03에서 정수 변수를 대입한 뒤 원본을 계속 쓰는 코드를 수없이 썼다. `i64`는 왜 `String`처럼 이동하지 않을까.

Move가 원본을 무효화하는 이유는 "스택 바이트를 복사하면 힙 버퍼의 소유자가 둘이 된다"는 문제 때문이었다. `i64`는 힙 버퍼가 없다. 8바이트가 값의 전부이고, 그 8바이트를 복사하면 완전히 독립된 값이 하나 더 생긴다. 해제할 것도 없으므로 둘 다 살아 있어도 아무 문제가 없다. 이런 타입에는 원본을 무효화할 이유가 없다. Rust는 이런 타입에 **Copy**라는 표시를 붙여, 이동 대신 복사가 일어나고 원본이 계속 유효하게 한다.

### Copy: 바이트 복사만으로 독립된 사본이 되는 타입

`Copy`는 "이 타입의 값은 바이트를 그대로 복사하기만 하면 원본과 독립된 올바른 사본이 된다"는 약속이다. Copy 타입의 값을 대입하거나 함수에 넘기면 언어는 이동 대신 복사를 한다. 기계 수준에서 일어나는 일(바이트 복사)은 Move와 같고, 다른 점은 **원본이 계속 유효하다**는 것 하나다.

Copy인 대표 타입은 다음과 같다.

- 모든 정수 타입, `f32`, `f64`, `bool`, `char`
- 모든 원소가 Copy인 튜플과 고정 길이 배열: `(i32, char)`, `[u8; 16]`
- 나중에 배울 공유 참조 `&T`(R05)

Copy가 **아닌** 대표 타입은 `String`, `Vec<T>`, `Box<T>`, 그리고 Drop을 구현한 모든 타입이다. 이 타입들은 바이트 복사만으로는 올바른 사본이 되지 않는다. 힙 버퍼를 공유하게 되기 때문이다.

### Clone: 사본을 만드는 방법을 타입이 정의한다

힙 데이터를 가진 값도 독립된 사본이 필요할 때가 있다. 그때는 **Clone** 트레이트의 `clone()` 메서드를 명시적으로 호출한다. `String`의 `clone()`은 같은 크기의 힙 버퍼를 새로 할당하고 내용을 복사한 뒤, 새 버퍼를 가리키는 새 `String`을 돌려준다. 비용은 내용 길이에 비례한다. `Vec<String>`의 `clone()`은 벡터 버퍼를 새로 만들고 각 원소 `String`도 하나씩 `clone()`한다.

Copy와 Clone의 관계는 다음과 같다.

- Copy인 타입은 반드시 Clone도 구현해야 한다(Clone이 Copy의 상위 트레이트다). Copy 타입의 `clone()`은 바이트 복사와 같은 결과를 내야 한다. `derive`로 만든 구현은 그렇게 되며, 직접 구현할 때도 이 약속을 지켜야 한다고 `Copy` 문서가 요구한다.
- Clone은 Copy가 아니어도 구현할 수 있다. `String`, `Vec<T>`는 Clone이지만 Copy가 아니다.
- Copy는 메서드가 없는 표시용 트레이트라서 복사 동작을 사용자가 바꿀 수 없다. 언제나 바이트 복사다. Clone은 `clone()` 안에 임의의 코드를 쓸 수 있다.

## 문법과 사용법

### derive로 구현하기

```rust
#[derive(Clone, Copy)]   // 모든 필드가 Copy일 때만 가능
struct Point { x: i32, y: i32 }

#[derive(Clone)]         // 필드마다 clone()을 호출하는 구현이 생성된다
struct Label { text: String }
```

`derive(Copy)`는 언제나 `Clone`과 함께 쓴다. `derive(Clone)`이 만드는 구현은 "각 필드를 `clone()`해서 새 값을 만든다"이다. `Label`의 경우 `text.clone()`이 호출되어 새 힙 버퍼가 생긴다.

### 직접 구현하기

복제할 때 특별한 처리가 필요하면 Clone을 직접 구현한다. 아래 형태는 예제 `X03`에서 쓴다.

```rust
impl Clone for Buffer {
    fn clone(&self) -> Buffer {
        Buffer { label: self.label, data: self.data.clone() }
    }
}
```

Copy는 직접 동작을 정의할 수 없으므로 `impl Copy for Point {}`처럼 빈 구현만 가능하며 보통은 derive를 쓴다.

### Copy가 될 수 없는 경우

1. **Copy가 아닌 필드가 하나라도 있다.** 필드 하나를 바이트 복사하는 것이 안전하지 않으면 전체도 안전하지 않다. E0204가 난다.
2. **타입이 Drop을 구현했다.** E0184가 난다. 이유는 `동작 원리`에서 설명한다.

## 동작 원리

### Move, Copy, Clone의 메모리 비교

세 동작을 같은 그림 위에서 비교한다.

```mermaid
flowchart TB
  subgraph MOVE["let b = a (String, Move)"]
    MA["a: 이동됨"]
    MB["b: ptr / len / cap"]
    MH["힙 버퍼 1개"]
    MB -- "ptr" --> MH
  end
  subgraph COPY["let q = p (Point, Copy)"]
    CP["p: x = 1, y = 2 (유효)"]
    CQ["q: x = 1, y = 2 (독립된 사본)"]
  end
  subgraph CLONE["let b = a.clone() (String, Clone)"]
    LA["a: ptr / len / cap (유효)"]
    LB["b: ptr / len / cap"]
    LH1["힙 버퍼 A"]
    LH2["힙 버퍼 B: 새로 할당 후 내용 복사"]
    LA -- "ptr" --> LH1
    LB -- "ptr" --> LH2
  end
```

| | Move | Copy | Clone |
|---|---|---|---|
| 코드 모양 | `let b = a;` | `let b = a;` | `let b = a.clone();` |
| 무엇이 복사되는가 | 스택 부분의 바이트 | 값 전체의 바이트(힙 없음) | 타입이 정한 방식(보통 힙까지) |
| 원본 | 이동됨, 사용 불가 | 유효 | 유효 |
| 사용자 코드 실행 | 없음 | 없음 | `clone()` 본문 실행 |
| 비용 | 스택 크기에 비례, 작음 | 스택 크기에 비례 | 힙 할당 + 데이터 크기에 비례할 수 있음 |
| 결정 주체 | 타입이 Copy가 아니면 자동 | 타입이 Copy면 자동 | 프로그래머가 명시 |

Move와 Copy는 코드 모양이 똑같다. 어느 쪽이 일어날지는 **타입이 결정한다.** 그래서 `let b = a;` 한 줄만 보고는 판단할 수 없고 `a`의 타입을 확인해야 한다. 반면 Clone은 언제나 `.clone()`이 코드에 드러나므로, 비싼 복제가 숨어서 일어나는 일이 없다. "비용이 드는 복제는 눈에 보여야 한다"는 것이 이 설계의 핵심이다.

### Copy와 Drop이 함께 있을 수 없는 이유

Drop을 구현한 타입은 "값 하나가 사라질 때 정리 작업을 정확히 한 번 해야 하는" 타입이다. 파일 핸들이라면 닫기, 버퍼라면 메모리 반납이다. 이 타입이 Copy라면 대입과 인자 전달마다 사본이 암묵적으로 생기고, 각 사본이 스코프를 벗어날 때마다 `drop`이 실행된다. 같은 파일을 여러 번 닫거나 같은 메모리를 여러 번 반납하게 된다. 또 "바이트 복사만으로 올바른 사본이 된다"는 Copy의 약속 자체가 "정리해야 할 자원을 가지고 있다"는 Drop의 전제와 모순된다. 그래서 언어는 둘을 함께 구현하는 것을 금지한다(E0184).

이 규칙은 필드를 통해서도 적용된다. `String`은 힙 버퍼를 소유하는 `Vec<u8>`을 필드로 가지고, 그 `Vec`이 Drop을 구현해 버퍼를 반납한다. 그래서 `String`은 Copy가 될 수 없고, `String` 필드를 가진 구조체도 Copy가 될 수 없다(E0204).

### 무엇이 보장이고 무엇이 구현인가

- **언어가 보장하는 것:** Copy 타입은 대입·인자 전달·반환 후에도 원본이 유효하다. Copy 타입의 복사는 사용자 코드를 실행하지 않는다. `clone()`은 명시적으로 호출해야만 실행된다.
- **구현 세부사항:** Copy나 Move의 바이트 복사가 실제 기계어로 남는지는 최적화에 달려 있다. 작은 값은 레지스터로만 오가기도 하고, 복사가 아예 사라지기도 한다. `String::clone`이 만든 사본의 용량이 원본의 용량과 같은지도 정해져 있지 않다(현재 구현은 길이만큼만 확보하는 경향이 있다).

## 실행 예제

{{example:R04-L04-X01}}

`i32` 값 `a`를 `b`에 대입하고 `double(a)`에 넘긴 뒤에도 `a`는 21 그대로 유효하다. 튜플 `(3, 4.5, 'z', true)`는 원소가 모두 Copy이므로 튜플 전체가 Copy다. 배열 `[1, 2, 3]`을 `changed`에 대입하고 `changed[0]`을 바꿔도 `original`은 변하지 않는다. Java에서 `int[] b = a;` 후 `b[0] = 100;`을 하면 `a[0]`도 100이 되었던 것과 정반대다. Java의 배열 대입은 참조 복사이고, Rust의 Copy 배열 대입은 원소 전체의 복사다.

{{example:R04-L04-X02}}

`Point`는 `derive(Clone, Copy)`이므로 `let mut q = p;`가 복사가 되고, `q.x`를 바꿔도 `p`는 그대로다. `Label`은 `String` 필드를 가지므로 Clone만 구현했다. 사본이 필요해서 `a.clone()`을 명시했고, `b.text`에 문자열을 덧붙여도 `a.text`는 바뀌지 않는다. 마지막 줄은 두 `String`의 힙 버퍼 주소가 다르다는 것을 보여 준다(주소 값은 실행마다 다를 수 있으므로 비교 결과만 출력한다). `clone()`이 새 힙 버퍼를 만들었다는 증거다.

{{example:R04-L04-X03}}

`Buffer`의 Clone을 직접 구현해 `clone()`이 호출되는 순간을 출력했다. 1번에서 `a.clone()`을 호출하자 "clone 실행" 줄이 출력된다. 사용자 코드가 실행되고, 4096바이트짜리 `Vec<u8>`도 `self.data.clone()`으로 새로 할당되어 복사된다. 2번의 `let c = a;`는 Move이므로 아무것도 출력되지 않는다.

`main`이 끝날 때 해제 순서도 확인한다. 변수는 `a`, `b`, `c` 세 개지만 `drop`은 두 번만 출력된다. `a`의 값은 `c`로 이동했으므로 `a` 자리에서는 해제되지 않는다. 선언 역순에 따라 `c`(라벨 `a`)가 먼저, `b`(라벨 `A`)가 나중에 해제된다. "값의 개수만큼 해제된다"는 것, 그리고 clone은 값의 개수를 늘리고 Move는 늘리지 않는다는 것을 볼 수 있다.

## 오류 예제

{{example:R04-L04-X04}}

```text
error[E0184]: the trait `Copy` cannot be implemented for this type; the type has a destructor
2 | #[derive(Clone, Copy)]
  |                 ---- in this derive macro expansion
3 | struct FileHandle {
  |        ^^^^^^^^^^ `Copy` not allowed on types with destructors
note: destructor declared here
8 |     fn drop(&mut self) {
```

`FileHandle`이 Copy라면 `let h2 = h;`로 사본이 생기고 `h`와 `h2`가 각각 스코프를 벗어날 때 `drop`이 두 번 실행되어 같은 id의 파일을 두 번 닫게 된다. 메시지의 note가 문제의 원인인 `drop` 선언 위치를 함께 짚어 준다. 해결은 둘 중 하나를 포기하는 것이다. 정리 작업이 필요하면 Copy를 빼고, 사본이 필요할 때 Clone으로 명시적으로 만들되 그 의미(사본도 파일을 닫는가?)를 설계한다.

{{example:R04-L04-X05}}

```text
error[E0204]: the trait `Copy` cannot be implemented for this type
3 | struct User {
  |        ^^^^
4 |     id: u32,
5 |     name: String,
  |     ------------ this field does not implement `Copy`
```

`User`를 바이트 복사하면 `name`의 힙 버퍼를 두 `User`가 공유하게 된다. 컴파일러는 문제의 필드를 정확히 가리킨다. 해결 방법은 `derive(Clone)`만 남기고 사본이 필요할 때 `u.clone()`을 호출하는 것이다. 이때 `id`는 바이트 복사로, `name`은 새 힙 버퍼로 복제된다.

## 흔한 오해와 실패 원인

**"Copy는 얕은 복사, Clone은 깊은 복사다."** 대체로 맞지만 정의는 아니다. Copy는 "바이트 복사만으로 충분한 타입"이라 얕고 깊음을 따질 힙 데이터가 없다. Clone의 깊이는 타입이 정한다. 예를 들어 나중에 배울 참조 카운트 포인터 `Rc`의 `clone()`은 데이터를 복사하지 않고 카운트만 늘린다.

**"작은 구조체는 자동으로 Copy다."** 크기와 무관하게 `derive(Copy)`를 붙여야 Copy가 된다. 붙이지 않은 `Point { x: i32, y: i32 }`는 이동한다. 반대로 `[u8; 4096]`처럼 큰 배열도 원소가 Copy이므로 Copy이며, 넘길 때마다 4096바이트가 복사될 수 있다.

**"Copy 타입의 대입은 Move보다 비싸다."** 기계 수준에서 둘 다 같은 크기의 바이트 복사다. 차이는 원본의 유효성뿐이다.

**"`.clone()`을 붙이면 E0382가 해결되니 좋은 습관이다."** 컴파일 오류는 사라지지만 매번 힙 할당이 생기고, 두 사본이 갈라져 한쪽의 변경이 다른 쪽에 반영되지 않는다. 원래 의도가 "같은 데이터를 계속 다루는 것"이었다면 동작이 틀린 코드가 된다.

**"Drop을 구현한 타입도 Clone은 할 수 있다."** 이것은 맞다. Clone은 명시적이라 사본의 수와 그 정리를 프로그래머가 인지하고 있다. 예제 `X03`의 `Buffer`가 바로 Drop과 Clone을 함께 구현한 타입이다. 금지되는 것은 암묵적 복사인 Copy와 Drop의 조합이다.

## 실무 적용과 한계

### clone이 타당한 경우

- **원본을 보존한 채 수정본이 필요할 때.** 설정의 기본값을 유지하면서 사용자별 설정을 만드는 경우, 변경 전 스냅숏을 남겨 비교하는 경우가 그렇다. 두 값이 정말 독립적으로 바뀌어야 한다.
- **값이 둘 이상의 독립된 소유자에게 각각 필요할 때.** 같은 이름 문자열을 두 개의 서로 다른 컬렉션에 각각 저장해야 하고 둘의 수명이 다르면 사본이 자연스럽다.
- **비용이 무시할 만하고 코드가 훨씬 단순해질 때.** 프로그램 시작 시 한 번 실행되는 짧은 문자열 복제는 성능에 영향이 없다. 단, 그 판단을 의식적으로 내려야 한다.

### clone이 설계 냄새인 경우

- **읽기만 하는 함수에 넘기려고 clone한다.** 함수가 소유권을 가져갈 필요가 없다는 신호다. 함수가 값을 돌려주게 하거나([R04-L05](lesson:R04-L05)), R05에서 배울 빌림으로 바꾼다.
- **clone 직후 원본을 다시 쓰지 않는다.** `let b = a.clone();` 뒤에 `a`를 더 쓰지 않는다면 그냥 `let b = a;`로 이동하면 된다.
- **반복문 안에서 같은 값을 매 반복 clone한다.** 반복 횟수만큼 힙 할당이 일어난다. 반복 밖으로 빼거나 소유권 흐름을 다시 설계한다.
- **컴파일러 help를 보고 기계적으로 붙였다.** help의 "if the performance cost is acceptable"이라는 조건을 판단하지 않았다면 냄새다.

### 한계와 주의

- 큰 Copy 타입(큰 배열, 필드가 많은 구조체)은 넘길 때마다 복사 비용이 숨어서 든다. Copy를 붙일지는 "작고 값처럼 다루는 타입인가"를 기준으로 정한다. 좌표, 색상, 식별자 같은 작은 값 타입이 전형적이다.
- 공개 라이브러리 타입에 Copy를 붙였다가 나중에 `String` 필드를 추가하면 Copy를 뺄 수밖에 없고, 이는 그 타입을 쓰는 모든 코드를 깨뜨린다. Copy는 신중히 약속한다.

## 자기 설명 확인 문제

**Q1.** `let b = a;` 한 줄이 어떤 때는 Move이고 어떤 때는 Copy이다. 무엇이 이를 결정하며, 기계 수준에서 둘의 차이는 무엇인가?

<details><summary>모범 설명 보기</summary>

`a`의 타입이 Copy를 구현했는지가 결정한다. 기계 수준에서는 둘 다 스택에 있는 값의 바이트를 복사하는 같은 동작이다(최적화로 생략될 수도 있다). 차이는 컴파일러가 원본을 어떻게 취급하느냐다. Copy면 원본이 계속 유효하고 각자 독립된 값이 된다. Move면 원본은 이동됨 상태가 되어 사용과 해제 대상에서 빠진다. 바이트 복사만으로 독립된 사본이 되는 타입만 Copy가 될 수 있으므로, 힙 버퍼를 소유하는 타입은 Move가 된다.

</details>

**Q2.** Drop을 구현한 타입이 Copy가 될 수 없는 이유를 "파일 핸들" 예로 설명하라. 같은 타입이 Clone은 될 수 있는 이유는 무엇인가?

<details><summary>모범 설명 보기</summary>

파일 핸들 타입의 `drop`은 파일을 닫는다. Copy라면 대입이나 인자 전달마다 사본이 암묵적으로 생기고, 각 사본이 스코프를 벗어날 때마다 같은 파일을 닫으려 한다. 몇 번 닫히는지 코드에서 보이지도 않는다. Clone은 `clone()`을 명시적으로 호출해야만 사본이 생기고, 그 동작도 타입이 직접 정의한다. 예를 들어 사본을 만들 때 파일을 새로 열도록 구현하면 사본마다 자기 자원을 갖게 되어 각자 한 번씩 닫아도 안전하다.

</details>

**Q3.** `struct Pixel { r: u8, g: u8, b: u8 }`에는 Copy를 붙일 수 있고 `struct Tag { id: u32, name: String }`에는 붙일 수 없다. 컴파일러가 이 판단에 쓰는 규칙은 무엇인가?

<details><summary>모범 설명 보기</summary>

타입이 Copy가 되려면 모든 필드가 Copy여야 하고 그 타입이 Drop을 구현하지 않아야 한다. `Pixel`의 필드는 모두 `u8`이라 Copy이므로 조건을 만족한다. `Tag`의 `name`은 `String`이고, `String`은 힙 버퍼를 소유해 바이트 복사만으로는 독립된 사본이 되지 않으므로 Copy가 아니다. 필드 하나가 Copy가 아니면 전체도 Copy가 될 수 없어 E0204가 난다.

</details>

**Q4.** 다음 코드의 clone이 왜 불필요한지 설명하고 고친 코드를 말하라: `let report = make_report(lines.clone());` 이후 `lines`를 다시 쓰지 않는다.

<details><summary>모범 설명 보기</summary>

`lines.clone()`은 벡터와 모든 원소 문자열의 힙 버퍼를 새로 할당해 복사한다. 그런데 원본 `lines`를 이후에 쓰지 않으므로 원본을 보존할 이유가 없다. 원본은 스코프 끝에서 해제될 뿐이다. `make_report(lines)`로 소유권을 그대로 넘기면 스택의 24바이트만 이동하고 힙 복사는 없다. 결과는 같고 할당과 복사 비용만 사라진다.

</details>

## 관련 실습

1. [R04-E06 Copy 여부와 Drop 순서 예측](exercise:R04-E06): 여러 타입이 Copy인지 판별하고 이동·복사에 따른 drop 순서를 예측한다. 예제 `X03`의 "변수 셋, 해제 둘" 결과를 설명할 수 있으면 시작한다.
2. [R04-E12 불필요한 clone 제거 리팩터링](exercise:R04-E12): 동작은 하지만 clone으로 오류를 덮은 코드를 소유권 흐름을 분석해 복제 없이 재구성하는 리뷰 문제다. 난도가 높으므로 [R04-L05](lesson:R04-L05)의 함수 설계까지 학습한 뒤 푸는 것을 권한다.

## 참고 자료

- The Rust Programming Language, 4.1절의 Clone과 Copy 설명: https://doc.rust-lang.org/book/ch04-01-what-is-ownership.html
- `std::marker::Copy` 문서(Copy가 될 수 있는 조건, Copy와 Clone의 관계): https://doc.rust-lang.org/std/marker/trait.Copy.html
- `std::clone::Clone` 문서: https://doc.rust-lang.org/std/clone/trait.Clone.html
- The Rust Reference, Special types and traits(Copy, Clone, Drop): https://doc.rust-lang.org/reference/special-types-and-traits.html
- The Rust Reference, Derive: https://doc.rust-lang.org/reference/attributes/derive.html
- 오류 코드 설명 E0184, E0204: https://doc.rust-lang.org/error_codes/E0184.html , https://doc.rust-lang.org/error_codes/E0204.html

---
id: R01-L03
unit: R01
title: 소스 코드가 실행 파일이 되기까지
order: 3
summary: rustc가 소스를 파싱, 매크로 확장과 이름 해석, HIR, 타입 검사, MIR과 빌림 검사, LLVM 코드 생성, 링크의 단계로 처리하며 각 단계가 무엇을 만들고 어떤 오류를 내는지 익히고, 결과물인 네이티브 실행 파일을 Java의 바이트코드·JVM·JIT 모델과 비교한다. 런타임과 GC가 없다는 말의 정확한 의미, 컴파일 시점 오류와 실행 시점 panic의 구분을 실제 메시지로 확인한다.
objectives:
  - rustc의 처리 단계를 순서대로 말하고 각 단계의 입력, 산출물, 대표 오류를 짝지어 설명한다
  - 여러 단계의 오류가 섞인 소스에서 rustc가 어떤 순서로 오류를 보고할지 예측한다
  - rustc --emit=mir, llvm-ir, asm 출력에서 dev 프로필이 넣은 오버플로 검사와 최적화로 계산이 사라진 흔적을 찾는다
  - 네이티브 실행 파일과 Java의 바이트코드·JVM·JIT 실행 모델을 시작 시간, 워밍업, 배포 단위, 플랫폼별 빌드의 관점에서 비교한다
  - 런타임과 GC가 없다는 말이 정확히 무엇을 뜻하고 무엇을 뜻하지 않는지 설명한다
  - 인덱스 범위 초과, 0으로 나누기, 정수 오버플로가 컴파일 오류가 되는 경우와 실행 시점 panic이 되는 경우를 구분하고 그 근거를 말한다
prerequisites: [R01-L02]
estimated_minutes: 60
related_exercises: [R01-E02]
examples: [R01-L03-X01, R01-L03-X02, R01-L03-X03, R01-L03-X04, R01-L03-X05, R01-L03-X06]
references:
  - {title: "Rust Compiler Development Guide, Overview of the compiler", url: "https://rustc-dev-guide.rust-lang.org/overview.html"}
  - {title: "Rust Compiler Development Guide, The HIR", url: "https://rustc-dev-guide.rust-lang.org/hir.html"}
  - {title: "Rust Compiler Development Guide, The MIR (Mid-level IR)", url: "https://rustc-dev-guide.rust-lang.org/mir/index.html"}
  - {title: "Rust Compiler Development Guide, MIR borrow check", url: "https://rustc-dev-guide.rust-lang.org/borrow_check.html"}
  - {title: "The rustc book, Command-line Arguments (--emit)", url: "https://doc.rust-lang.org/rustc/command-line-arguments.html"}
  - {title: "The rustc book, Codegen Options", url: "https://doc.rust-lang.org/rustc/codegen-options/index.html"}
  - {title: "The Rust Reference, Operator expressions (Overflow)", url: "https://doc.rust-lang.org/reference/expressions/operator-expr.html"}
  - {title: "The Rust Reference, Array and index expressions", url: "https://doc.rust-lang.org/reference/expressions/array-expr.html"}
  - {title: "The Rust Reference, Behavior not considered unsafe (Integer overflow)", url: "https://doc.rust-lang.org/reference/behavior-not-considered-unsafe.html"}
  - {title: "The Rust Programming Language, 9.1 Unrecoverable Errors with panic!", url: "https://doc.rust-lang.org/book/ch09-01-unrecoverable-errors-with-panic.html"}
  - {title: "The Rust Programming Language, 3.2 Data Types (Integer Overflow)", url: "https://doc.rust-lang.org/book/ch03-02-data-types.html"}
  - {title: "std::env::args", url: "https://doc.rust-lang.org/std/env/fn.args.html"}
  - {title: "Rust 오류 코드 E0425", url: "https://doc.rust-lang.org/error_codes/E0425.html"}
  - {title: "Rust 오류 코드 E0308", url: "https://doc.rust-lang.org/error_codes/E0308.html"}
version: 1.0.0
status: published
---

## 학습 목표

이 강의를 마치면 다음을 할 수 있다.

- `rustc`가 소스를 처리하는 단계(파싱 → 매크로 확장과 이름 해석 → HIR → 타입 검사 → MIR과 빌림 검사 → LLVM 코드 생성 → 링크)를 순서대로 말하고, 각 단계가 무엇을 받아 무엇을 만들며 어떤 종류의 오류를 내는지 짝지어 설명한다.
- 여러 단계의 오류가 섞인 소스를 보고 `rustc`가 어떤 오류를 어떤 순서로 보고할지 예측한다.
- `rustc --emit=mir`, `--emit=llvm-ir`, `--emit=asm`의 출력에서 dev 프로필이 넣은 오버플로 검사와, 최적화가 계산을 컴파일 시점으로 옮긴 흔적을 찾는다.
- Rust의 네이티브 실행 파일과 Java의 바이트코드·JVM·JIT 모델을 시작 시간, 워밍업, 배포 단위, 플랫폼별 빌드의 관점에서 비교한다.
- "Rust에는 런타임과 GC가 없다"는 말이 무엇을 뜻하고 무엇을 뜻하지 않는지 정확히 말한다.
- 인덱스 범위 초과, 0으로 나누기, 정수 오버플로가 어떤 경우에 컴파일 오류가 되고 어떤 경우에 실행 중 panic이 되는지 구분하고, panic이 Java 예외와 어떻게 다른지 개요를 설명한다.

## 선수 지식

- [Cargo 프로젝트 구조와 명령](lesson:R01-L02): `cargo build`가 `rustc`를 호출한다는 것, `cargo check`가 기계어 생성과 링크를 생략한다는 것, dev와 release 프로필의 차이(특히 `overflow-checks`).
- [Rust의 설계 목표와 툴체인](lesson:R01-L01): 컴파일 시점 검사로 안전성을 얻는다는 큰 그림, 대상 삼중항.
- [javac와 바이트코드](lesson:J01-L02): `javac`의 단계(구문 분석 → 이름과 타입 검사 → 바이트코드 생성)와 오류 보고 순서. 이 강의는 `rustc`의 단계를 그것과 비교한다.
- [클래스 로딩과 프로그램 실행](lesson:J01-L03): JVM이 class 파일을 적재하고 인터프리터와 JIT 컴파일러로 실행하는 과정.
- 예제는 `std::env::args().count()`(실행할 때 넘긴 명령행 인자의 개수)와 고정 길이 배열 `[70, 85, 90]`, 인덱스 접근 `scores[index]`, `usize::MAX`를 쓴다. 배열과 정수 타입은 R02, 함수 호출의 자세한 문법은 R02에서 다룬다. 여기서는 주어진 형태를 그대로 사용한다.

## 개념과 배경

### 미리 번역하는 컴파일러

Java는 번역을 두 번에 나눈다. `javac`가 소스를 플랫폼 독립적인 바이트코드로 바꾸고, 실행할 때 JVM이 그 바이트코드를 해석하거나 JIT 컴파일러로 기계어로 바꾼다. Rust는 번역을 **실행 전에 한 번에** 끝낸다. `rustc`는 소스를 받아 대상 플랫폼의 기계어가 든 실행 파일을 만들고, 실행할 때는 운영체제가 그 기계어를 바로 CPU에 올린다. 실행 전에(ahead of time) 기계어까지 만든다는 뜻에서 이런 방식을 **AOT 컴파일**이라고 부른다.

`javac`처럼 `rustc`도 **검사기이자 번역기**다. 차이는 검사의 범위다. `rustc`는 문법과 타입뿐 아니라 값의 초기화, 소유권, 빌림 규칙까지 검사한다. 검사가 많을수록 오류를 보고할 단계도 많아진다. 오류 메시지를 읽을 때 "이 오류는 어느 단계에서 나왔는가"를 알면 원인을 찾는 방향이 정해진다.

### 단계라는 그림의 한계

이 강의는 `rustc`의 처리를 순서 있는 단계로 설명한다. rustc 개발 가이드도 개요를 이런 순서로 설명하지만, 동시에 실제 컴파일러는 "이 함수의 타입 검사 결과가 필요하다"처럼 필요한 정보를 그때그때 계산하는 **질의(query) 기반 구조**라고 밝힌다. 그래서 단계는 정확한 실행 순서라기보다 "어떤 정보가 어떤 정보를 바탕으로 만들어지는가"를 보여 주는 개념적 그림이다. 각 단계의 이름과 중간 표현의 모양은 **rustc 구현의 세부사항**이며 언어가 보장하는 것이 아니다. 언어가 정하는 것은 어떤 프로그램이 올바른지, 그리고 올바른 프로그램이 어떻게 동작하는지다.

## 문법과 사용법

### 중간 표현을 꺼내 보는 옵션

`rustc`의 `--emit` 옵션은 컴파일 과정의 산출물 중 무엇을 파일로 내보낼지 정한다. 모두 stable 툴체인에서 쓸 수 있다.

```text
rustc --edition 2024 --emit=mir area.rs       # area.mir: MIR
rustc --edition 2024 --emit=llvm-ir area.rs   # area.ll: LLVM IR
rustc --edition 2024 --emit=asm area.rs       # area.s: 어셈블리
rustc --edition 2024 -O --emit=asm area.rs    # -O: 최적화를 켜고 컴파일
```

Cargo 패키지에서는 `cargo rustc -- --emit=mir`처럼 `--` 뒤에 옵션을 넘긴다. 이 교재를 쓴 컴퓨터에서 실행하면 결과가 `target/debug/deps/exercise.mir`에 생겼다.

`-O`를 주지 않은 `rustc`는 dev 프로필처럼 최적화 없이, 오버플로 검사를 켠 채 컴파일한다. `-O`를 주면 최적화가 켜지고, 따로 지정하지 않는 한 오버플로 검사가 꺼진다. rustc book은 디버그 단언(debug assertions)이 최적화 수준 0일 때만 자동으로 켜지고, 오버플로 검사는 따로 지정하지 않으면 디버그 단언을 따른다고 설명한다.

이 강의의 MIR, LLVM IR, 어셈블리는 R01-L03-X01의 `main.rs`를 `area.rs`라는 이름으로 저장하고 이 교재를 쓴 컴퓨터(Windows, x86_64, rustc 1.96.0)에서 위 명령으로 만든 것을 발췌했다. MIR 출력의 첫머리에는 "This output format is intended for human consumers only and is subject to change without notice"라는 경고가 붙어 있다. 사람이 읽으라고 만든 형식이고 예고 없이 바뀔 수 있다는 뜻이다. 컴파일러 버전이 다르면 출력의 모양이 달라질 수 있으며, 여기서 볼 것은 정확한 글자가 아니라 각 단계가 무엇을 하는가다.

### panic 메시지의 형식

실행 중 검사에 걸리면 Rust 프로그램은 **panic**한다. 플랫폼에서 보는 panic 출력은 다음 형식이다.

```text
thread 'main' (77) panicked at src/main.rs:10:40:
index out of bounds: the len is 3 but the index is 3
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
```

- `thread 'main'`: panic이 일어난 스레드의 이름. 프로그램이 시작한 스레드는 `main`이다. 괄호 안의 수는 스레드를 구분하는 번호로 실행할 때마다 달라질 수 있으므로 의미를 두지 않는다.
- `src/main.rs:10:40`: panic이 일어난 파일, 줄, 열.
- 두 번째 줄: 무엇이 잘못되었는지.
- `note:` 줄: 환경 변수 `RUST_BACKTRACE=1`을 설정하고 실행하면 panic에 이르기까지의 함수 호출 경로를 볼 수 있다는 안내.

panic 메시지는 표준 출력이 아니라 **표준 오류**에 쓰인다. 플랫폼에서 main 스레드가 panic으로 끝난 프로그램의 종료 코드는 101이었다(이 교재를 쓴 Windows 컴퓨터에서도 같았다). 종료 코드 101은 표준 라이브러리의 현재 동작이다.

## 동작 원리

### rustc의 단계

```mermaid
flowchart LR
  SRC["main.rs (소스 텍스트)"] --> PARSE["파싱: 토큰과 AST"]
  PARSE --> EXPAND["매크로 확장과 이름 해석"]
  EXPAND --> HIR["HIR로 낮추기"]
  HIR --> TYPECK["타입 검사"]
  TYPECK --> MIR["MIR 생성"]
  MIR --> BORROWCK["빌림 검사와 MIR 검사"]
  BORROWCK --> LLVM["LLVM IR 생성과 최적화"]
  LLVM --> OBJ["목적 파일 .o"]
  OBJ --> LINK["링크: std와 시스템 라이브러리 결합"]
  LINK --> EXE["네이티브 실행 파일"]
  PARSE -. "구문 오류" .-> ERR["오류 보고"]
  EXPAND -. "E0425, E0432" .-> ERR
  TYPECK -. "E0308" .-> ERR
  BORROWCK -. "E0381, E0382" .-> ERR
  LINK -. "링커 오류" .-> ERR
```

| 단계 | 입력 → 산출물 | 하는 일 | 대표 오류 |
|---|---|---|---|
| 파싱 | 소스 텍스트 → 토큰 → AST(추상 구문 트리) | 글자를 토큰(키워드, 이름, 리터럴, 기호)으로 나누고 문법에 맞는 구조인지 확인한다 | ``expected `;` ``, 짝이 맞지 않는 괄호, 예약어를 이름으로 쓴 경우(R01-L01-X03) |
| 매크로 확장과 이름 해석 | AST → 매크로가 펼쳐진 AST | `println!` 같은 매크로를 일반 코드로 펼치고, 각 이름이 어느 변수·함수·크레이트를 가리키는지 정한다 | E0425(찾을 수 없는 이름), E0432(해석되지 않은 `use`, R01-L02-X03) |
| HIR로 낮추기 | AST → HIR(상위 중간 표현) | 컴파일러가 다루기 쉬운 형태로 바꾼다. 예를 들어 `for` 반복은 더 기본적인 반복과 분기로 풀어 쓴다 | 사용자가 마주치는 오류는 드물다 |
| 타입 검사 | HIR → 모든 식의 타입 정보 | 타입을 추론하고 규칙에 맞는지 확인한다 | E0308(타입 불일치) |
| MIR 생성과 빌림 검사 | 타입이 정해진 코드 → MIR(중간 중간 표현) | 함수 본문을 기본 블록과 분기로 이루어진 제어 흐름 그래프로 바꾼다. 실행 중 검사(오버플로, 인덱스 범위)를 이때 코드로 넣는다. 그 위에서 초기화, 이동, 빌림 규칙을 검사한다 | E0381(초기화 전 사용, R01-L01-X04), E0382(이동된 값 사용, R04), E0499·E0502(빌림 충돌, R05) |
| 코드 생성 | MIR → LLVM IR → 목적 파일 | LLVM이라는 컴파일러 기반 도구에 넘길 표현을 만들고, LLVM이 최적화한 뒤 대상 CPU의 기계어로 바꾼다 | 사용자 코드 때문에 생기는 오류는 드물다 |
| 링크 | 목적 파일 + 표준 라이브러리 + 시스템 라이브러리 → 실행 파일 | 시스템 링커(Linux에서는 보통 `cc`, Windows MSVC 대상에서는 `link.exe`)를 불러 조각들을 하나의 실행 파일로 묶는다 | 링커를 찾을 수 없음, 정의되지 않은 심볼 |

표에서 HIR 다음과 MIR 사이에는 타입 정보가 붙은 THIR라는 표현도 있다. 패턴이 모든 경우를 다루는지 확인하는 검사(R03의 `match`)가 이 표현 위에서 이루어진다. 이런 세부 구분은 rustc 개발 가이드가 설명하는 현재 구현의 구조다.

Java와 비교하면 `javac`의 "구문 분석 → 이름과 타입 검사 → 바이트코드 생성"이 `rustc`의 앞쪽 네 단계에 해당하고, `javac`에는 MIR의 빌림 검사에 해당하는 단계가 없다. 반대로 `javac`가 하지 않는 기계어 생성과 링크를 `rustc`는 컴파일 시점에 모두 한다. Java에서 기계어 생성은 실행 중에 JIT 컴파일러가 하고, 링크에 해당하는 일(다른 클래스의 메서드를 이름으로 찾아 연결하기)은 JVM이 클래스를 적재하면서 한다.

### MIR에서 보는 실행 중 검사

R01-L03-X01의 `let area = width * height;`는 최적화 없이 컴파일한 MIR에서 다음과 같다(`main`의 첫 기본 블록 발췌).

```text
    bb0: {
        _2 = const 6_i32;
        _3 = const 7_i32;
        _4 = MulWithOverflow(copy _2, copy _3);
        assert(!move (_4.1: bool), "attempt to compute `{} * {}`, which would overflow", move _2, move _3) -> [success: bb1, unwind continue];
    }
```

MIR은 함수를 **기본 블록**(`bb0`, `bb1`, ...)으로 나눈다. 기본 블록은 중간에 분기가 없는 문장의 묶음이고, 마지막 줄에서 다음 블록으로 넘어가거나 갈라진다. `_2`, `_3`, `_4`는 컴파일러가 붙인 지역 저장소의 번호다. Java 바이트코드의 지역 변수 슬롯 번호와 비슷한 역할이다.

소스에는 곱셈 하나만 있었는데 MIR에는 두 가지가 들어 있다. `MulWithOverflow`는 곱셈 결과와 "넘쳤는가"를 나타내는 `bool`을 함께 만든다. 다음 줄의 `assert`는 넘침 표시가 `false`이면 `bb1`로 계속 가고, `true`이면 `attempt to compute ... which would overflow`라는 메시지로 panic한다. 이것이 dev 프로필의 **오버플로 검사**의 정체다. 검사는 실행 중에 일어나지만, 검사 코드를 넣기로 한 것은 컴파일러가 MIR을 만들 때다.

같은 소스를 `-O`로 컴파일한 MIR에서는 이 부분이 다음 한 줄로 바뀐다(발췌).

```text
        _1 = const 42_i32;
```

곱셈도 검사도 사라지고 결과 `42`만 남았다. 6과 7이 상수라는 것을 컴파일러가 알기 때문에 곱셈을 컴파일 시점에 끝내 버린 것이다. `-O`에서는 오버플로 검사도 꺼져 있다. 이처럼 최적화는 MIR 단계에서도 일어나고, LLVM 단계에서 다시 한 번 크게 일어난다.

### LLVM IR과 어셈블리

최적화 없이 만든 LLVM IR의 `main` 본문은 MIR과 같은 구조를 LLVM의 언어로 다시 쓴 것이다(발췌).

```text
  %0 = call { i32, i1 } @llvm.smul.with.overflow.i32(i32 6, i32 7)
  %_4.0 = extractvalue { i32, i1 } %0, 0
  %_4.1 = extractvalue { i32, i1 } %0, 1
  br i1 %_4.1, label %panic, label %bb1
  ...
panic:
; call core::panicking::panic_const::panic_const_mul_overflow
```

`smul.with.overflow`는 부호 있는 곱셈과 넘침 여부를 함께 계산하는 LLVM의 내장 연산이고, `br i1`은 넘침 여부에 따라 `panic` 블록이나 다음 블록으로 가는 분기다. `-O`로 만든 IR에서는 곱셈 대신 `store i32 42, ptr %area`가 남는다. 최종 어셈블리(`-O`, x86_64 Windows 대상, AT&T 문법)의 해당 부분은 다음과 같다.

```text
	movl	$42, 36(%rsp)
	...
	callq	_RNvNtNtCslk5dvTldH8g_3std2io5stdio6__print
```

스택의 한 자리에 42를 직접 써 넣고 표준 라이브러리의 출력 함수를 호출하는 것이 전부다. 6과 7, 곱셈은 실행 파일 어디에도 없다. 함수 이름이 알아보기 어려운 이유는 서로 다른 모듈과 크레이트의 같은 이름이 충돌하지 않도록 컴파일러가 경로 정보를 섞어 기호 이름을 만들기 때문이다(name mangling). Linux 대상이면 같은 일을 하는 다른 모양의 어셈블리가 나온다. 대상 삼중항이 바뀌면 기계어가 바뀐다는 것이 네이티브 컴파일의 성질이다.

### 실행 파일 안에 들어 있는 것: "런타임이 없다"의 정확한 의미

`-O`로 만든 LLVM IR에는 우리가 쓰지 않은 `main` 함수가 하나 더 있다(발췌).

```text
define noundef i32 @main(i32 %0, ptr %1) unnamed_addr #5 {
  ...
  store ptr @_ZN4area4main17h630cbb2eb4c10c37E, ptr %_7.i, align 8
; call std::rt::lang_start_internal
  %_0.i = call noundef i64 @_RNvNtCslk5dvTldH8g_3std2rt19lang_start_internal(...)
```

운영체제가 실행 파일을 시작하면 C 런타임의 시작 코드가 먼저 실행되고, 이것이 C 방식의 `main` 심볼을 호출한다. 그 `main`은 `rustc`가 만들어 넣은 것으로, 우리가 쓴 `area::main`의 주소를 표준 라이브러리의 `lang_start_internal`에 넘긴다. 표준 라이브러리는 여기서 짧은 초기화를 한 뒤 우리의 `main`을 호출하고, `main`이 끝나면 정리를 하고 종료 코드를 돌려준다. `main` 안에서 panic이 일어나 빠져나오면 그것을 받아 종료 코드 101로 끝내는 것도 이 경계의 일이다.

그러므로 "Rust에는 런타임이 없다"는 말은 정확히는 다음을 뜻한다.

- **없는 것**: 가상 머신, 인터프리터, JIT 컴파일러, 가비지 컬렉터. 실행 파일의 코드는 처음부터 기계어이고, 실행 중에 다시 번역되거나 객체를 추적·회수하는 백그라운드 작업이 없다.
- **있는 것**: `main` 전후의 작은 초기화·정리 코드, panic이 일어났을 때 메시지를 출력하고 스택을 되감는(unwinding) 처리 코드, 힙 할당을 시스템 할당자에게 넘기는 코드. C 프로그램이 C 런타임의 시작 코드를 가지는 것과 같은 수준이다. 이 코드들은 표준 라이브러리의 일부로 실행 파일에 링크된다.

표준 라이브러리가 실행 파일 안에 정적으로 링크되므로 Rust의 실행 파일은 같은 일을 하는 C 프로그램보다 큰 편이다. 이 컴퓨터에서 R01-L03-X01을 최적화 없이 `rustc`로 컴파일한 Windows 실행 파일은 129,024바이트였다. 대신 실행하는 컴퓨터에는 JVM 같은 별도 실행 환경이 필요 없다(Linux GNU 대상에서는 C 라이브러리를 동적으로 링크하므로 대상 시스템의 C 라이브러리는 필요하다).

### Java 실행 모델과의 대비

```mermaid
flowchart LR
  subgraph JAVA["Java: 번역을 실행 중으로 미룬다"]
    J1["Main.java"] --> J2["javac"]
    J2 --> J3["Main.class: 바이트코드"]
    J3 --> J4["java 실행: JVM 시작"]
    J4 --> J5["클래스 적재와 검증"]
    J5 --> J6["인터프리터로 실행"]
    J6 --> J7["자주 쓰는 코드를 JIT가 기계어로"]
  end
  subgraph RUST["Rust: 실행 전에 기계어까지 만든다"]
    R1["main.rs"] --> R2["rustc: 검사와 최적화"]
    R2 --> R3["링크"]
    R3 --> R4["네이티브 실행 파일"]
    R4 --> R5["운영체제가 적재해 바로 실행"]
  end
```

| 관점 | Java (HotSpot 기준) | Rust |
|---|---|---|
| 시작 시간 | JVM을 띄우고 클래스를 적재·검증한 뒤에 `main`이 실행된다 | 운영체제가 실행 파일을 적재하면 짧은 초기화 뒤 바로 `main`이 실행된다 |
| 워밍업 | 처음에는 인터프리터로 실행되고, 자주 쓰이는 코드가 JIT로 컴파일된 뒤에야 최고 속도에 가까워진다 | 기계어가 이미 최적화되어 있어 첫 실행부터 같은 속도다 |
| 최적화 근거 | JIT는 실제 실행에서 관찰한 정보(자주 가는 분기 등)를 활용할 수 있다 | 컴파일 시점에 소스에서 알 수 있는 정보로 최적화한다. 실행 정보를 쓰려면 별도의 프로파일 기반 최적화 절차가 필요하다 |
| 배포 단위 | class 파일이나 jar. 대상 컴퓨터에 맞는 JVM이 있어야 한다 | 대상 플랫폼용 실행 파일 하나. JVM 같은 실행 환경이 필요 없다 |
| 플랫폼 | 같은 jar가 JVM이 있는 모든 플랫폼에서 실행된다 | 대상 삼중항마다 따로 컴파일해야 한다 |
| 메모리 회수 | GC가 실행 중에 한다 | 컴파일러가 정한 지점에서 해제 코드가 실행된다 |
| 실행 중 검사 | 배열 범위, null, 0으로 나누기 등을 JVM이 검사하고 예외를 던진다 | 컴파일 시점에 증명할 수 없는 것(배열 범위, 0으로 나누기, dev의 오버플로)만 실행 중에 검사하고 panic한다 |

인터프리터와 JIT의 사용은 HotSpot의 구현 선택이고 JVM 명세의 요구가 아니라는 점은 [클래스 로딩과 프로그램 실행](lesson:J01-L03)에서 보았다. 마찬가지로 위 표의 Rust 쪽 내용 중 표준 라이브러리의 초기화 방식과 링커 선택은 rustc와 표준 라이브러리의 현재 구현이다.

### 컴파일 시점 오류와 실행 시점 panic을 가르는 기준

기준은 하나다. **컴파일러가 소스만 보고 판정할 수 있는가.**

- 문법, 이름, 타입, 초기화, 소유권과 빌림 규칙 위반은 언어 규칙상 컴파일 오류다. 값을 실행해 보지 않아도 소스의 구조만으로 판정할 수 있기 때문이다.
- 배열 인덱스가 범위 안인지, 제수가 0인지, 덧셈 결과가 표현 범위를 넘는지는 일반적으로 **값**에 달려 있다. 값은 대개 실행해 봐야 정해진다. Rust Reference와 표준 라이브러리 문서는 범위를 벗어난 배열·슬라이스 인덱스 접근과 정수 0으로 나누기가 panic을 일으킨다고 정한다. 정수 오버플로에 대해서는 Rust Reference가 디버그 단언이 켜진 빌드에서는 panic하는 검사를 넣어야 한다고 정하고, 그 밖의 빌드에서는 panic할지 값이 한 바퀴 돌게(wrapping) 할지를 구현이 고르게 하되 한 바퀴 돌 때의 결과는 2의 보수 규칙대로 정해져 있어야 한다고 정한다. rustc는 오버플로 검사가 꺼진 빌드(release 프로필의 기본값)에서 값을 한 바퀴 돌린다. 어느 쪽이든 미정의 동작은 아니다.
- 단, 값이 소스에 상수로 적혀 있어 컴파일러가 추적할 수 있으면, 반드시 panic할 연산을 rustc가 미리 찾아 **기본으로 오류로 처리되는 lint**(`unconditional_panic`, `arithmetic_overflow`)로 거부한다. 이것은 언어가 보장하는 검사가 아니라 rustc가 확실히 증명할 수 있는 경우에만 해 주는 추가 검사다. 어디까지 찾아내는지는 구현에 달려 있다.

오류 예제에서 이 세 경우를 모두 실제 메시지로 본다.

### panic은 Java 예외와 무엇이 다른가

Java에서 예외는 일상적인 오류 처리 수단이다. 파일이 없거나 입력 형식이 틀린 상황도 예외로 알리고, 호출하는 쪽이 `try`/`catch`로 잡아 처리한다. Rust의 panic은 성격이 다르다.

- **panic은 "프로그램에 버그가 있다"는 신호다.** 범위를 벗어난 인덱스처럼 일어나서는 안 되는 상황에 쓴다. 파일이 없는 것처럼 정상적으로 일어날 수 있는 실패는 panic이 아니라 반환값(`Result` 타입)으로 알리는 것이 Rust의 관례다. 이 구분은 R07에서 다룬다.
- **기본 동작은 그 스레드의 종료다.** panic이 일어나면 기본적으로 그 스레드의 호출 스택을 거슬러 올라가며(unwinding) 각 함수의 값을 정리하고 스레드를 끝낸다. main 스레드가 panic하면 프로그램이 끝난다. `Cargo.toml`의 프로필에 `panic = "abort"`를 설정하면 되감기 없이 즉시 프로세스를 중단하게 할 수도 있다.
- **`catch`로 처리하는 흐름이 아니다.** 표준 라이브러리에 panic을 붙잡는 함수가 있기는 하지만, 다른 언어와의 경계(FFI)나 작업 스레드 풀처럼 panic이 경계를 넘어 퍼지지 않게 막아야 하는 특수한 용도를 위한 것이고 Java의 `try`/`catch`처럼 일반적인 오류 처리에 쓰라고 만든 것이 아니다.

## 실행 예제

{{example:R01-L03-X01}}

출력은 `area = 42` 한 줄이다. 이 예제의 요점은 출력이 아니라 앞의 "동작 원리"에서 본 변환 과정이다. 플랫폼은 dev 프로필(최적화 수준 0)로 빌드하므로, 플랫폼이 만드는 실행 파일에는 최적화 없는 MIR에서 본 것처럼 곱셈과 오버플로 검사가 들어간다. 이 교재를 쓴 컴퓨터에서 `-O` 없이 만든 어셈블리를 보면 실제로 곱셈 명령 `imull` 다음에 넘침이 생기면 panic 쪽으로 분기하는 `jo` 명령이 있었다. 6 × 7은 넘치지 않으니 검사는 통과하고 42가 출력된다. release 프로필이었다면 앞에서 본 것처럼 곱셈 자체가 사라지고 42가 바로 쓰였을 것이다. 두 실행 파일의 출력은 같지만 그 안의 기계어는 전혀 다르다.

{{example:R01-L03-X02}}

`std::env::args().count()`는 실행할 때 넘긴 명령행 인자의 개수(프로그램 이름 포함)다. 플랫폼은 인자 없이 실행하므로 1이 된다. 그러나 컴파일러가 보기에 이 값은 실행할 때마다 달라질 수 있는 값이다. 따라서 `scores[index]`가 범위 안인지, `100 / divisor`의 `divisor`가 0이 아닌지를 컴파일 시점에 판정할 수 없다. 이런 코드는 컴파일을 통과하고, 대신 실행 파일에 범위 검사와 0 검사가 들어간다. 이번 실행에서는 `index = 2`, `divisor = 2`라 두 검사가 모두 통과했고 `90`과 `50`이 출력되었다.

같은 실행 파일을 `cargo run -- a b c`처럼 인자 셋을 넘겨 실행하면 `count`는 4가 되고 `index`는 5가 되어 범위 검사에 걸린다. 같은 프로그램이 입력에 따라 정상 종료하기도 하고 panic하기도 한다. 이것이 실행 시점 오류의 본질이다.

## 오류 예제

{{example:R01-L03-X03}}

플랫폼의 컴파일러 출력은 다음과 같다.

```text
error: expected `;`, found `println`
 --> src/main.rs:6:26
  |
6 |     println!("{}", total) // 구문 분석: 문장 끝의 세미콜론이 없다
  |                          ^ help: add `;` here
7 |     println!("{}", count);
  |     ------- unexpected token

error[E0425]: cannot find value `cnt` in this scope
 --> src/main.rs:5:17
  |
5 |     let total = cnt + 1; // 이름 해석: cnt라는 이름은 선언된 적이 없다
  |                 ^^^ not found in this scope

error[E0308]: mismatched types
 --> src/main.rs:4:22
  |
4 |     let count: i32 = "three"; // 타입 검사: 문자열을 i32 변수에 넣는다
  |                ---   ^^^^^^^ expected `i32`, found `&str`
  |                |
  |                expected due to this

Some errors have detailed explanations: E0308, E0425.

For more information about an error, try `rustc --explain E0308`.
```

오류의 보고 순서는 6번 줄, 5번 줄, 4번 줄이다. 소스의 줄 순서와 정반대이고, 단계의 순서(파싱 → 이름 해석 → 타입 검사)와 정확히 일치한다. 보고 순서를 정하는 것은 줄의 위치가 아니라 처리 단계다.

[javac와 바이트코드](lesson:J01-L02)에서 `javac`는 구문 오류가 하나라도 있으면 이름·타입 검사로 넘어가지 않았다. 이번 출력에서 `rustc`는 세미콜론이 빠진 자리에 세미콜론이 있다고 보고 구문 분석을 이어 간 뒤(이것을 오류 **회복**이라고 한다) 다음 단계의 오류까지 보고했다. 어떤 구문 오류에서 회복할 수 있는지는 rustc 구현이 정한다. 짝이 맞지 않는 중괄호처럼 구조가 크게 무너진 경우에는 구문 오류만 보고될 수도 있다.

단계 사이의 경계는 여전히 있다. 다음 코드 조각은 타입 오류(3번 줄)와 초기화 전 사용(4번 줄의 `total`)을 함께 가지고 있다.

```rust
    let total: i32;
    let count: i32 = "three";
    println!("{} {}", total, count);
```

이 코드를 `fn main`에 넣어 플랫폼에서 실행하면 `error[E0308]: mismatched types` 하나만 보고된다. 초기화 검사는 MIR 위에서 하는데, 현재 rustc 구현에서는 타입 오류가 있는 함수에 대해 그 뒤의 MIR 검사를 진행하지 않기 때문이다. 타입 오류를 고치면 그때 ``error[E0381]: used binding `total` isn't initialized``가 나타난다. 오류 하나를 고쳤더니 새 오류가 나타나는 것은 수정이 잘못되어서가 아니라 다음 단계의 검사가 처음으로 실행되었기 때문이다.

{{example:R01-L03-X04}}

```text
index = 3

thread 'main' (77) panicked at src/main.rs:10:40:
index out of bounds: the len is 3 but the index is 3
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
```

첫 줄은 표준 출력, 나머지는 표준 오류다. 컴파일은 성공했고 `index = 3`까지는 출력되었다. 10번 줄 40열, 즉 `scores[index]`를 계산하는 순간 범위 검사에 걸렸다. 메시지는 길이(3)와 시도한 인덱스(3)를 모두 알려 준다. 유효한 인덱스는 0부터 길이 − 1까지이므로 3은 범위 밖이다. 다음 줄의 `이 줄은 출력되지 않는다`는 실제로 출력되지 않았다. panic이 일어난 지점에서 main 스레드가 끝났기 때문이다. 플랫폼이 보고한 종료 코드는 101이다.

Java였다면 `ArrayIndexOutOfBoundsException`이 던져지고, 잡는 코드가 없으면 스택 트레이스와 함께 프로그램이 끝났을 것이다. 결과는 비슷해 보이지만, Rust에서 이것은 "잡아서 처리할 예외"가 아니라 "고쳐야 할 버그"로 취급된다. 이 프로그램을 고치는 방법은 panic을 잡는 것이 아니라 인덱스가 범위 안에 있도록 코드를 고치는 것이다.

0으로 나누기도 같은 방식으로 드러난다. 제수를 `count - 1`(인자 없이 실행하면 0)로 정한 다음 코드 조각을 `fn main` 안에 넣어 플랫폼에서 실행했다.

```rust
    let count = std::env::args().count();
    let divisor = count - 1; // 인자 없이 실행하면 0
    println!("100 / {} = {}", divisor, 100 / divisor);
```

```text
thread 'main' (77) panicked at src/main.rs:4:40:
attempt to divide by zero
```

Java에서 정수를 0으로 나누면 `ArithmeticException`이 던져지는 것과 같은 상황이다. 정수 0으로 나누기는 dev와 release 프로필 모두에서 panic한다. 오버플로 검사와 달리 끌 수 있는 검사가 아니다.

{{example:R01-L03-X05}}

```text
max = 18446744073709551615

thread 'main' (78) panicked at src/main.rs:9:16:
attempt to add with overflow
```

`usize::MAX`는 64비트 대상에서 18446744073709551615(2^64 − 1)다. 여기에 1을 더하면 표현 범위를 넘는다. 플랫폼은 dev 프로필로 빌드하므로 `overflow-checks`가 켜져 있고, 앞에서 MIR로 본 것과 같은 검사가 덧셈에 붙어 panic했다.

같은 소스를 이 교재를 쓴 컴퓨터에서 `cargo run --release`로 실행한 결과는 다음과 같다.

```text
max = 18446744073709551615
next = 0
```

release 프로필에서는 오버플로 검사가 빠져 값이 한 바퀴 돌아 0이 되었고, 프로그램은 정상 종료했다. 검사가 꺼진 빌드에서 panic할지 한 바퀴 돌지는 구현이 고르는 것이고 rustc는 한 바퀴 돌린다. Rust Reference는 한 바퀴 돌 때의 결과가 2의 보수 규칙대로 정해져 있어야 한다고 요구하므로 이것은 미정의 동작이 아니다. 그러나 의도한 계산이 아니라면 release 빌드에서 **조용히 틀린 값**이 나오는 셈이다. 정확성은 dev 빌드로 먼저 확인하고, 오버플로가 가능한 계산은 명시적으로 처리해야 한다. 오버플로를 다루는 방법은 R02-L03에서 배운다.

{{example:R01-L03-X06}}

```text
error: this operation will panic at runtime
 --> src/main.rs:7:17
  |
7 |     let value = scores[index]; // 유효한 인덱스는 0, 1, 2뿐이다
  |                 ^^^^^^^^^^^^^ index out of bounds: the length is 3 but the index is 3
  |
  = note: `#[deny(unconditional_panic)]` on by default
```

R01-L03-X04와 같은 범위 초과인데 이번에는 컴파일 단계에서 거부되었다. 인덱스가 상수 3이라서 rustc가 "이 접근은 실행하면 반드시 panic한다"는 것을 증명할 수 있었기 때문이다. `note` 줄이 이것이 `unconditional_panic`이라는 lint이고 기본 설정이 `deny`(오류로 처리)라는 것을 알려 준다. 오류 코드가 없는 것도 lint에서 나온 오류의 특징이다. 같은 원리로 `let big: i32 = 2147483647 + 1;`은 플랫폼에서 다음과 같이 거부된다.

```text
error: this arithmetic operation will overflow
 --> src/main.rs:2:20
  |
2 |     let big: i32 = 2147483647 + 1;
  |                    ^^^^^^^^^^^^^^ attempt to compute `i32::MAX + 1_i32`, which would overflow
  |
  = note: `#[deny(arithmetic_overflow)]` on by default
```

이 검사가 언어의 보장이 아니라는 것은 다음 실험에서 드러난다. X06에 `println!("index = {}", index);` 한 줄만 더한 다음 코드 조각을 플랫폼에서 실행했다.

```rust
    let scores = [70, 85, 90];
    let index = 3;
    println!("index = {}", index); // X06에 이 한 줄만 더했다
    let value = scores[index];
    println!("value = {}", value);
```

```text
index = 3

thread 'main' (77) panicked at src/main.rs:5:17:
index out of bounds: the len is 3 but the index is 3
```

인덱스는 여전히 상수 3인데 이번에는 컴파일을 통과했고 실행 중에 panic했다. rustc 1.96의 이 lint가 이 코드에서는 `index`의 값을 추적하지 않았기 때문이다. 어떤 코드에서 추적을 포기하는지는 컴파일러 내부 구현에 달려 있다. 따라서 "상수 인덱스의 범위 초과는 항상 컴파일 오류"라고 외우면 틀린다. 정확한 이해는 이렇다. **범위를 벗어난 인덱스 접근은 언어 규칙상 실행 중 panic이고, rustc는 그중 확실히 증명할 수 있는 일부를 컴파일 단계에서 미리 거부해 준다.** 또 [Cargo 프로젝트 구조와 명령](lesson:R01-L02)에서 본 것처럼 rustc 1.96에서는 이 lint가 `cargo check`에서는 보고되지 않고 `cargo build`에서 보고되었다.

## 흔한 오해와 실패 원인

**오해 1. "Rust는 컴파일 시점에 모든 오류를 잡는다."**
문법, 타입, 소유권 같은 규칙 위반은 컴파일 시점에 잡지만, 값에 달린 문제(인덱스 범위, 0으로 나누기, dev의 오버플로)는 일반적으로 실행 중에 panic으로 드러난다. 논리 오류는 둘 중 어디에서도 잡히지 않을 수 있다. 그래서 R01-L05의 테스트가 필요하다.

**오해 2. "상수로 쓰면 범위 초과는 항상 컴파일 오류다."**
그것은 rustc의 lint가 증명할 수 있는 경우에 한정된다. R01-L03-X06에 출력문 한 줄을 더하자 같은 상수 인덱스가 실행 중 panic이 되었다. 언어 규칙상 범위 초과는 실행 중 panic이다.

**오해 3. "release 빌드에서 오버플로가 나면 미정의 동작이다."**
미정의 동작이 아니다. Rust Reference는 검사가 켜진 빌드에서는 panic을, 그 밖의 빌드에서는 panic 또는 2의 보수 규칙에 따른 래핑을 요구하고, rustc의 release 프로필은 래핑을 택한다. 미정의 동작은 아니지만 틀린 값이 조용히 계속 쓰일 수 있으므로 더 위험할 수 있다.

**오해 4. "Rust 프로그램에는 런타임 코드가 전혀 없다."**
가상 머신, JIT, GC가 없다는 뜻이다. `main` 전후의 초기화·정리, panic 처리 코드는 표준 라이브러리의 일부로 실행 파일에 들어 있다. LLVM IR에서 `lang_start_internal` 호출을 직접 볼 수 있다.

**오해 5. "오류 하나를 고쳤더니 새 오류가 늘었으니 수정이 틀렸다."**
앞 단계의 오류가 있으면 뒤 단계(예: MIR 위의 초기화·빌림 검사)가 실행되지 않는다. 앞 단계를 통과하면 숨어 있던 오류가 처음으로 보고된다. 메시지의 종류가 바뀌었는지를 본다.

**오해 6. "panic은 Rust의 예외이니 잡아서 처리하면 된다."**
panic은 버그의 신호이고 기본 동작은 스레드 종료다. 정상적으로 일어날 수 있는 실패는 `Result`로 다룬다(R07). panic이 났다면 원인이 된 값이 왜 그 범위에 들어왔는지를 고친다.

**실패 원인 점검 순서.** 프로그램이 기대대로 동작하지 않으면 (1) 컴파일 출력이 있는가(`error[...]` 또는 `error:`), (2) 있다면 첫 오류가 어느 단계의 것인가(구문, 이름, 타입, 초기화·소유권), (3) 컴파일은 됐는데 종료 코드가 0이 아니고 표준 오류에 `panicked at`이 있는가, (4) 있다면 `파일:줄:열`의 연산과 메시지(`index out of bounds`, `attempt to divide by zero`, `attempt to add with overflow`)를 읽고 그 값이 어디서 왔는지 거슬러 올라간다.

## 실무 적용과 한계

- **성능 의문은 중간 표현으로 확인한다.** "이 계산은 컴파일 시점에 끝나는가", "반복문 안의 범위 검사가 사라졌는가" 같은 질문은 추측 대신 `--emit=asm`이나 `--emit=llvm-ir`로 확인할 수 있다. 반드시 최적화를 켠 빌드(`-O`나 `--release`)의 출력을 봐야 한다. 최적화 없는 출력은 실제 배포되는 코드와 다르다.
- **release에서도 오버플로 검사를 켤 수 있다.** 금액이나 수량처럼 조용히 틀린 값이 치명적인 계산이 있는 서비스는 `[profile.release]`에 `overflow-checks = true`를 설정해 release에서도 panic으로 알리게 한다. 성능 비용은 대개 작지만 측정해서 판단한다.
- **panic은 운영 환경에서도 일어난다.** 서버 프로그램에서는 panic이 나면 스레드나 프로세스가 끝나므로, 로그를 남기고 프로세스를 다시 띄우는 운영 체계를 함께 설계한다. 근본 대책은 panic이 날 수 있는 지점(인덱스, 나눗셈, 오버플로)을 코드에서 줄이는 것이다.
- **플랫폼별 빌드와 배포.** 실행 파일 하나로 배포할 수 있다는 장점은 대상 플랫폼마다 따로 빌드해야 한다는 부담과 짝을 이룬다. 실무에서는 CI에서 대상별로 빌드한다.
- **한계: 긴 컴파일 시간.** 검사와 최적화를 모두 컴파일 시점에 하므로 대규모 프로젝트의 release 빌드는 오래 걸린다. 개발 중에는 `cargo check`와 dev 빌드로 반복하고, release 빌드는 필요할 때만 한다.
- **한계: 중간 표현은 공개 인터페이스가 아니다.** MIR과 LLVM IR의 모양, 단계의 경계, lint가 무엇을 찾아내는지는 컴파일러 버전에 따라 바뀐다. 이것들을 근거로 코드의 정확성을 주장하지 않는다. 정확성의 근거는 Rust Reference가 정한 동작과 테스트다.

## 자기 설명 확인 문제

**Q1.** R01-L03-X03에서 오류가 6번 줄, 5번 줄, 4번 줄 순서로 보고되었다. 소스의 순서와 반대인 이유를 rustc의 단계로 설명하고, `javac`와 달리 구문 오류가 있는데도 이름·타입 오류까지 보고된 이유를 말하라.

<details><summary>모범 설명 보기</summary>

rustc는 파싱, 이름 해석, 타입 검사의 순서로 처리하고, 각 단계에서 발견한 오류를 그 단계에서 보고한다. 6번 줄의 세미콜론 누락은 파싱 단계, 5번 줄의 `cnt`는 이름 해석 단계, 4번 줄의 문자열 대입은 타입 검사 단계에서 발견되므로 단계 순서대로 보고되었다. 보고 순서를 정하는 것은 줄 번호가 아니라 단계다. `javac`는 구문 오류가 있으면 다음 단계로 넘어가지 않았지만, rustc는 이 경우 빠진 세미콜론을 있는 것으로 보고 구문 분석을 이어 가는 오류 회복을 했기 때문에 다음 단계까지 진행했다. 어떤 구문 오류에서 회복하는지는 rustc 구현이 정하는 것이다.

</details>

**Q2.** 최적화 없이 만든 MIR에는 `MulWithOverflow`와 `assert`가 있었는데, `-O`로 만든 MIR에는 `_1 = const 42_i32;`만 남았다. 두 출력의 차이를 만든 두 가지 요인은 무엇인가?

<details><summary>모범 설명 보기</summary>

첫째는 오버플로 검사의 설정이다. 최적화 수준 0에서는 디버그 단언이 켜지고 오버플로 검사가 그것을 따르므로, 컴파일러가 MIR을 만들 때 곱셈에 넘침 여부 계산(`MulWithOverflow`)과 넘치면 panic하는 `assert`를 넣는다. `-O`에서는 오버플로 검사가 기본으로 꺼진다. 둘째는 최적화다. `width`와 `height`가 상수 6과 7이라는 것을 컴파일러가 알기 때문에 곱셈을 컴파일 시점에 계산해 42로 바꿨다. 그래서 최종 어셈블리에도 곱셈 없이 42를 써 넣는 명령만 남았다.

</details>

**Q3.** R01-L03-X04는 실행 중에 panic하고 R01-L03-X06은 컴파일 오류가 된다. 둘 다 크기 3인 배열에 인덱스 3으로 접근하는데 결과가 다른 이유는 무엇인가? 그리고 "상수 인덱스면 항상 컴파일 오류"라는 규칙이 틀린 이유를 근거와 함께 설명하라.

<details><summary>모범 설명 보기</summary>

X04의 인덱스는 `std::env::args().count() + 2`로, 실행할 때 넘긴 인자 수에 따라 달라지는 값이다. 컴파일러는 이 값을 알 수 없으므로 실행 파일에 범위 검사를 넣고, 실행 중 3이 되었을 때 panic한다. X06의 인덱스는 상수 3이라서 rustc가 이 접근이 반드시 실패한다는 것을 증명했고, 기본으로 오류 처리되는 `unconditional_panic` lint로 거부했다. 그러나 이것은 언어가 보장하는 검사가 아니라 rustc가 증명할 수 있는 경우에만 해 주는 추가 검사다. 실제로 X06에 `index`를 출력하는 줄 하나를 더하자 rustc 1.96은 값을 추적하지 않았고 같은 상수 인덱스가 실행 중 panic이 되었다. 언어 규칙상 범위 초과는 실행 중 panic이며, 컴파일 오류가 되는 것은 그중 일부다.

</details>

**Q4.** "Rust에는 런타임이 없다"는 말을 들은 동료가 "그러면 panic 메시지는 누가 출력하는가?"라고 묻는다. 이 말이 정확히 무엇을 뜻하는지, 실행 파일 안에 실제로 무엇이 있는지 설명하라.

<details><summary>모범 설명 보기</summary>

이 말은 가상 머신, 인터프리터, JIT 컴파일러, 가비지 컬렉터가 없다는 뜻이다. 실행 파일의 코드는 처음부터 기계어이고, 실행 중에 코드를 다시 번역하거나 객체를 추적해 회수하는 작업이 없다. 그러나 표준 라이브러리의 작은 실행 지원 코드는 있다. 운영체제가 프로그램을 시작하면 rustc가 만든 C 방식의 `main`이 표준 라이브러리의 `lang_start_internal`을 거쳐 사용자의 `main`을 호출하고, 그 전후로 짧은 초기화와 정리를 한다. panic 메시지 출력, 스택 되감기, main이 panic으로 끝났을 때 종료 코드 101을 돌려주는 일도 표준 라이브러리의 코드가 한다. 이 코드는 실행 파일에 정적으로 링크되어 있어 별도의 실행 환경이 필요 없다.

</details>

**Q5.** 같은 Rust 서버 프로그램과 Java 서버 프로그램이 있다. 시작 직후 첫 요청의 처리 속도와 한참 실행된 뒤의 처리 속도가 두 프로그램에서 어떻게 다를 것으로 예상되는지 실행 모델로 설명하라. 배포할 때의 차이도 함께 말하라.

<details><summary>모범 설명 보기</summary>

Rust 프로그램은 컴파일 시점에 최적화된 기계어로 이미 번역되어 있으므로 시작하자마자 최종 속도로 실행되고, 시간이 지나도 실행 코드가 바뀌지 않는다. HotSpot 위의 Java 프로그램은 JVM 시작과 클래스 적재를 거친 뒤 처음에는 인터프리터로 실행되고, 자주 실행되는 코드가 JIT로 컴파일된 뒤에야 빨라진다. 그래서 초기 요청은 상대적으로 느리고 워밍업 이후 빨라진다. JIT는 실행 중 관찰한 정보를 최적화에 쓸 수 있다는 장점도 있다. 배포할 때 Java는 jar 하나를 JVM이 있는 여러 플랫폼에 그대로 쓸 수 있지만 대상에 JVM이 필요하고, Rust는 JVM 없이 실행 파일 하나로 배포하지만 대상 플랫폼마다 따로 컴파일해야 한다.

</details>

## 관련 실습

- [R01-E02 컴파일 시점 오류와 실행 시점 panic 구분](exercise:R01-E02): 여러 코드 조각이 컴파일 단계에서 거부되는지 실행 중 panic으로 드러나는지 판단하고, Java의 바이트코드·JVM 실행 모델과 비교해 설명하는 개념 문제다. 이 강의의 "컴파일 시점 오류와 실행 시점 panic을 가르는 기준"이 판단의 근거다. 각 코드 조각마다 "컴파일러가 소스만 보고 판정할 수 있는가, 아니면 값이 실행해 봐야 정해지는가"를 먼저 말로 적은 뒤 답을 고른다. 상수가 보이는 경우에는 lint가 미리 잡아 주는 경우와 그렇지 않은 경우가 있다는 점도 떠올린다.

다음 강의 [서식 출력, 표준 입력, 컴파일러 진단 읽기](lesson:R01-L04)에서는 이 강의에서 본 컴파일러 메시지의 구조(오류 코드, 위치, `help` 제안)를 더 자세히 읽는 법과 `rustc --explain`을 다룬다.

## 참고 자료

- [Rust Compiler Development Guide, Overview of the compiler](https://rustc-dev-guide.rust-lang.org/overview.html): rustc의 처리 단계와 질의 기반 구조의 개요.
- [Rust Compiler Development Guide, The HIR](https://rustc-dev-guide.rust-lang.org/hir.html), [The MIR](https://rustc-dev-guide.rust-lang.org/mir/index.html), [MIR borrow check](https://rustc-dev-guide.rust-lang.org/borrow_check.html): 각 중간 표현과 빌림 검사가 MIR 위에서 이루어진다는 설명.
- [The rustc book, Command-line Arguments](https://doc.rust-lang.org/rustc/command-line-arguments.html): `--emit`, `--edition`, `-O` 옵션.
- [The rustc book, Codegen Options](https://doc.rust-lang.org/rustc/codegen-options/index.html): `opt-level`, `debug-assertions`, `overflow-checks`, `panic`의 기본값과 관계.
- [The Rust Reference, Operator expressions](https://doc.rust-lang.org/reference/expressions/operator-expr.html): 정수 오버플로와 0으로 나누기의 동작.
- [The Rust Reference, Array and index expressions](https://doc.rust-lang.org/reference/expressions/array-expr.html): 범위를 벗어난 인덱스 접근의 동작.
- [The Rust Reference, Behavior not considered unsafe](https://doc.rust-lang.org/reference/behavior-not-considered-unsafe.html): 정수 오버플로를 빌드 종류에 따라 panic 또는 2의 보수 래핑으로 처리하도록 정한 부분.
- [The Rust Programming Language, 9.1 Unrecoverable Errors with panic!](https://doc.rust-lang.org/book/ch09-01-unrecoverable-errors-with-panic.html): panic, 되감기와 중단, 백트레이스.
- [The Rust Programming Language, 3.2 Data Types](https://doc.rust-lang.org/book/ch03-02-data-types.html): 정수 오버플로가 dev와 release에서 다르게 처리되는 이유.
- [std::env::args](https://doc.rust-lang.org/std/env/fn.args.html): 명령행 인자를 얻는 함수.
- [오류 코드 E0425](https://doc.rust-lang.org/error_codes/E0425.html), [E0308](https://doc.rust-lang.org/error_codes/E0308.html): 해석되지 않은 이름, 타입 불일치.

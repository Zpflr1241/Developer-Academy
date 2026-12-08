---
id: R01-L01
unit: R01
title: Rust의 설계 목표와 툴체인
order: 1
summary: 메모리 안전성·성능·동시성을 함께 노리는 Rust의 설계 목표가 가비지 컬렉터 대신 컴파일 시점 검사로 달성된다는 큰 그림을 잡고, rustup이 관리하는 툴체인(채널, 버전, 구성 요소)과 에디션의 의미, rustc와 cargo의 관계를 JDK·JVM 구성과 비교한다.
objectives:
  - 메모리 안전성, 성능, 동시성이 기존 언어에서 서로 충돌하던 이유와 Rust가 컴파일 시점 검사로 셋을 함께 노리는 방식을 설명한다
  - rustup, rustc, cargo, 표준 라이브러리, rustfmt, clippy의 역할을 구분하고 rustup show 출력에서 활성 툴체인과 대상 플랫폼을 찾는다
  - stable·beta·nightly 채널과 버전 번호의 관계를 설명하고 툴체인 버전을 고정하는 이유를 말한다
  - 에디션이 언어 버전이 아니라 크레이트마다 선택하는 호환성 장치라는 점을 설명하고 에디션 차이로 생기는 오류를 고친다
  - javac·JVM·빌드 도구로 이루어진 Java 개발 환경과 rustc·cargo·네이티브 실행 파일로 이루어진 Rust 개발 환경을 대응시킨다
prerequisites: []
estimated_minutes: 45
related_exercises: [R01-E02]
examples: [R01-L01-X01, R01-L01-X02, R01-L01-X03, R01-L01-X04]
references:
  - {title: "The Rust Programming Language, Introduction", url: "https://doc.rust-lang.org/book/ch00-00-introduction.html"}
  - {title: "The Rust Programming Language, 1.1 Installation", url: "https://doc.rust-lang.org/book/ch01-01-installation.html"}
  - {title: "The Rust Programming Language, Appendix E: Editions", url: "https://doc.rust-lang.org/book/appendix-05-editions.html"}
  - {title: "The Rust Programming Language, Appendix G: How Rust is Made and Nightly Rust", url: "https://doc.rust-lang.org/book/appendix-07-nightly-rust.html"}
  - {title: "The Rust Edition Guide, What are editions?", url: "https://doc.rust-lang.org/edition-guide/editions/index.html"}
  - {title: "The rustc book, What is rustc?", url: "https://doc.rust-lang.org/rustc/what-is-rustc.html"}
  - {title: "The rustc book, Command-line Arguments", url: "https://doc.rust-lang.org/rustc/command-line-arguments.html"}
  - {title: "The Cargo Book", url: "https://doc.rust-lang.org/cargo/index.html"}
  - {title: "The Rust Reference, Behavior considered undefined", url: "https://doc.rust-lang.org/reference/behavior-considered-undefined.html"}
  - {title: "The Rust Reference, Keywords", url: "https://doc.rust-lang.org/reference/keywords.html"}
  - {title: "The Rust Reference, Identifiers (raw identifiers)", url: "https://doc.rust-lang.org/reference/identifiers.html"}
  - {title: "Rust 오류 코드 E0381", url: "https://doc.rust-lang.org/error_codes/E0381.html"}
version: 1.0.0
status: published
---

## 학습 목표

이 강의를 마치면 다음을 할 수 있다.

- C 계열 언어와 Java가 메모리 안전성과 성능 사이에서 각각 무엇을 포기했는지 말하고, Rust가 가비지 컬렉터 없이 컴파일 시점 검사로 두 가지를 함께 얻으려 한다는 큰 그림을 설명한다.
- `rustup`, `rustc`, `cargo`, 표준 라이브러리, `rustfmt`, `clippy`가 각각 무슨 일을 하는지 구분하고, `rustup show` 출력에서 지금 쓰는 툴체인과 대상 플랫폼을 찾는다.
- stable, beta, nightly 채널과 `1.96.0` 같은 버전 번호의 관계를 설명하고, 이 과정과 실무 프로젝트가 툴체인 버전을 고정하는 이유를 말한다.
- 에디션(2015, 2018, 2021, 2024)이 언어의 버전이 아니라 크레이트마다 고르는 호환성 장치라는 점을 설명하고, 에디션 차이 때문에 생기는 컴파일 오류를 고친다.
- Java에서 쓰던 `javac`, JVM, 빌드 도구가 Rust에서는 무엇에 대응하는지, 그리고 대응하는 것이 없는 부분은 무엇인지 표로 정리한다.

## 선수 지식

- [Java 플랫폼과 JDK의 구성](lesson:J01-L01): JDK가 컴파일러(`javac`), 실행기(`java`), JVM, 클래스 라이브러리로 이루어져 있다는 그림. 이 강의는 그 그림을 Rust 툴체인과 나란히 놓고 비교한다.
- [javac와 바이트코드](lesson:J01-L02), [클래스 로딩과 프로그램 실행](lesson:J01-L03): 소스가 바이트코드가 되고, JVM이 그것을 인터프리터와 JIT 컴파일러로 실행한다는 흐름. Rust의 컴파일 단계는 [소스 코드가 실행 파일이 되기까지](lesson:R01-L03)에서 같은 흐름과 비교한다.
- J02~J06에서 익힌 변수, 제어문, 메서드, 클래스의 개념. Rust 문법은 이 단원에서 처음 본다. 이 강의의 예제는 `fn main() { ... }` 틀, `println!`, `let`, 정수 산술만 쓴다. `let`과 타입은 R02에서, `println!`의 서식은 [서식 출력, 표준 입력, 컴파일러 진단 읽기](lesson:R01-L04)에서 정식으로 다룬다. 여기서는 주어진 형태를 그대로 사용한다.

## 개념과 배경

### 세 가지 목표가 서로 부딪히던 이유

시스템 프로그래밍 언어에 대한 요구는 오래전부터 세 가지였다. 빠를 것(성능), 잘못된 메모리 접근으로 프로그램이 오염되지 않을 것(메모리 안전성), 여러 스레드가 함께 일해도 결과가 망가지지 않을 것(동시성). 문제는 기존 언어에서 이 목표들이 서로를 밀어냈다는 점이다.

C와 C++은 성능을 택했다. 프로그래머가 메모리를 직접 할당하고 해제하며, 컴파일러는 그 사용이 올바른지 대부분 검사하지 않는다. 덕분에 실행 중에 추가 비용이 거의 없지만, 해제한 메모리를 다시 쓰거나(use-after-free), 같은 메모리를 두 번 해제하거나, 배열 끝을 넘어 쓰는 실수가 그대로 기계어가 된다. 이런 실수는 언어 규칙상 **미정의 동작**(undefined behavior)이라서 프로그램이 무엇을 할지 아무것도 보장되지 않는다. 운이 좋으면 바로 죽고, 운이 나쁘면 조용히 다른 데이터를 망가뜨린다.

Java는 안전성을 택했다. J04에서 본 것처럼 배열 접근마다 범위를 검사하고, 객체 해제는 가비지 컬렉터(GC)가 맡는다. 프로그래머가 해제를 잘못할 기회 자체가 없다. 대신 실행하려면 JVM이라는 큰 실행 환경이 있어야 하고, GC가 언제 얼마 동안 일할지를 프로그램이 정확히 통제하기 어렵다.

### Rust의 선택: 실행 중의 관리 대신 컴파일 시점의 검사

Rust는 두 길 사이에서 다른 방법을 택했다. **메모리를 언제 해제할지를 컴파일러가 코드에서 정적으로 결정하고, 그 결정을 깨뜨릴 수 있는 프로그램은 컴파일 단계에서 거부한다.** 그 규칙이 소유권(R04)과 빌림(R05)이다. 값마다 주인이 하나이고, 주인이 사라지는 지점에서 해제 코드가 실행되며, 다른 곳에서 그 값을 빌려 쓰는 동안에는 해제나 변경이 일어나지 않도록 컴파일러가 확인한다. 규칙을 지키는 프로그램만 실행 파일이 되므로 실행 중에 메모리를 추적하는 GC가 필요 없다.

이 방식이 세 목표를 함께 노릴 수 있는 이유는 다음과 같다.

- **메모리 안전성**: `unsafe` 키워드를 쓰지 않은 코드(안전한 Rust)에서는 해제된 메모리 사용, 이중 해제, 데이터 경쟁 같은 미정의 동작이 일어나지 않도록 언어가 설계되었다. Rust Reference는 미정의 동작으로 간주하는 동작의 목록을 정해 두고, 그런 동작이 일어나지 않게 할 책임을 `unsafe` 코드를 쓴 쪽에 둔다. 안전한 Rust만으로는 그 목록의 동작이 일어나지 않게 하는 것이 언어 설계의 목표다. 이 약속은 표준 라이브러리와 외부 라이브러리 안의 `unsafe` 코드가 올바르게 작성되었다는 전제 위에 서 있다(`unsafe`는 R20에서 다룬다).
- **성능**: 검사의 대부분이 컴파일할 때 끝나므로 실행 중에 추가로 할 일이 적다. GC가 없으니 GC가 일하는 시간도 없다. 다만 배열 인덱스처럼 값이 실행해 봐야 정해지는 검사는 실행 중에 남는다. 이 구분은 [소스 코드가 실행 파일이 되기까지](lesson:R01-L03)에서 실제 메시지로 본다.
- **동시성**: 같은 데이터를 두 스레드가 동시에 쓰는 데이터 경쟁은 "공유하면서 동시에 수정하는" 상황에서 생긴다. Rust의 빌림 규칙은 바로 그 상황을 컴파일 단계에서 금지하므로, 메모리 안전성을 위해 만든 규칙이 동시성 오류도 함께 막는다. 스레드는 R15에서 다룬다.

반대로 Rust가 막아 주지 않는 것도 분명히 알아야 한다. 메모리 누수, 교착 상태(deadlock), 잘못된 계산 같은 논리 오류, 실행 중의 panic은 안전한 Rust에서도 일어날 수 있다. "안전하다"는 말은 "버그가 없다"가 아니라 "미정의 동작이 없다"는 뜻이다.

### Rust의 버전과 릴리스 방식

Rust 1.0은 2015년 5월에 나왔다. 그 뒤로 Rust 프로젝트는 **6주마다** 새 stable 버전을 내는 기차 방식의 릴리스를 운영한다. 기능은 매일 빌드되는 **nightly** 채널에 먼저 들어가고, 6주마다 nightly가 **beta**로, beta가 **stable**로 한 칸씩 이동한다. 그래서 1.0에서 1.96까지 부 버전이 96번 올라간 시간은 약 96 × 6주, 대략 11년이다. 실행 예제 R01-L01-X01이 이 계산을 한다.

stable에서 컴파일되던 코드는 이후의 stable 버전에서도 컴파일되도록 한다는 것이 Rust 프로젝트의 호환성 약속이다(건전성 버그를 고치는 변경 같은 예외는 있다). 그래서 버전 번호가 2.0으로 올라가지 않고 1.x로 계속 늘어난다. 이 과정은 **stable 1.96**을 기준으로 하며, 플랫폼의 채점 환경도 Rust 1.96.0 이미지에 고정되어 있다. 1.96이 지금 나와 있는 가장 새로운 버전이라는 뜻은 아니다. 새 버전이 나와도 교재의 출력과 채점 결과가 바뀌지 않도록 버전을 고정한 것이다.

## 문법과 사용법

### rustup: 툴체인을 설치하고 고르는 도구

Rust를 설치하는 표준 방법은 `rustup`이다. `rustup`은 컴파일러 자체가 아니라 **툴체인**(컴파일러, 빌드 도구, 표준 라이브러리 등을 한 벌로 묶은 것)을 내려받고, 여러 벌을 나란히 두고, 그중 하나를 골라 쓰게 해 주는 관리자다.

```text
rustup show                         # 설치된 툴체인과 지금 활성화된 툴체인 보기
rustup update                       # 설치된 채널을 최신으로 갱신
rustup toolchain install 1.96.0     # 특정 버전 설치
rustup default stable               # 기본 툴체인 지정
rustup component add clippy         # 구성 요소 추가
rustup target add x86_64-unknown-linux-gnu   # 다른 대상 플랫폼용 표준 라이브러리 추가
```

이 교재를 쓴 컴퓨터(Windows)에서 `rustup show`를 실행한 결과는 다음과 같다(사용자 디렉터리 경로는 생략했다).

```text
Default host: x86_64-pc-windows-msvc
rustup home:  (사용자 디렉터리)/.rustup

installed toolchains
--------------------
stable-x86_64-pc-windows-msvc (active, default)

active toolchain
----------------
name: stable-x86_64-pc-windows-msvc
active because: it's the default toolchain
installed targets:
  x86_64-pc-windows-msvc
```

툴체인 이름 `stable-x86_64-pc-windows-msvc`는 "채널-대상 플랫폼" 형식이다. `x86_64-pc-windows-msvc`처럼 CPU 아키텍처, 제조사, 운영체제, 환경(ABI)을 이어 쓴 문자열을 **대상 삼중항**(target triple)이라고 부른다. 플랫폼의 채점 환경은 Linux 컨테이너이므로 대상이 `x86_64-unknown-linux-gnu`다. Rust 컴파일러는 대상 플랫폼의 기계어를 직접 만들기 때문에 이 문자열이 중요하다. Java에서는 class 파일이 플랫폼과 무관하고 JVM이 플랫폼을 떠맡았지만, Rust에서는 컴파일할 때 이미 어느 플랫폼용인지가 정해진다.

설치된 버전은 각 도구의 `--version`으로 확인한다.

```text
$ rustc --version
rustc 1.96.0 (ac68faa20 2026-05-25)
$ cargo --version
cargo 1.96.0 (30a34c682 2026-05-25)
```

괄호 안은 그 버전을 빌드한 커밋의 해시와 날짜다.

### 프로젝트마다 툴체인 고정하기

프로젝트 최상위에 `rust-toolchain.toml` 파일을 두면, 그 디렉터리 안에서는 `rustup`이 기본 툴체인 대신 파일에 적힌 툴체인을 쓴다.

```toml
[toolchain]
channel = "1.96.0"
components = ["rustfmt", "clippy"]
```

팀원 모두와 CI 서버가 같은 컴파일러로 빌드하게 하는 가장 간단한 방법이다. 이 플랫폼은 같은 목적을 Docker 이미지 태그(`rust:1.96.0`)로 달성한다.

### rustc와 cargo

`rustc`는 Rust 컴파일러다. 소스 파일 하나를 크레이트의 시작점으로 받아 실행 파일이나 라이브러리를 만든다.

```text
rustc --edition 2024 main.rs     # 같은 디렉터리에 실행 파일 main (Windows에서는 main.exe) 생성
```

실무에서 `rustc`를 직접 부르는 일은 드물다. 대신 `cargo`를 쓴다. `cargo`는 Rust의 공식 빌드 도구이자 패키지 관리자로, `Cargo.toml`을 읽어 의존 라이브러리를 준비하고, 올바른 옵션으로 `rustc`를 호출하고, 결과물을 정해진 디렉터리에 모은다. `cargo new`, `cargo build`, `cargo run` 같은 명령과 프로젝트 구조는 [Cargo 프로젝트 구조와 명령](lesson:R01-L02)에서 다룬다.

### 에디션 지정

**에디션**은 크레이트마다 고르는 설정이다. Cargo 프로젝트에서는 `Cargo.toml`에 적는다.

```toml
[package]
name = "hello"
version = "0.1.0"
edition = "2024"
```

`rustc`를 직접 부를 때는 `--edition 2024`처럼 옵션으로 준다. 이 옵션을 생략하면 `rustc`는 2015 에디션으로 컴파일한다. Cargo도 `Cargo.toml`에 `edition` 항목이 없으면 하위 호환을 위해 2015로 간주한다. 지금의 `cargo new`는 `edition = "2024"`를 자동으로 적어 주므로 보통은 신경 쓸 일이 없지만, `rustc`로 직접 컴파일한 결과가 Cargo 프로젝트와 다르게 나오면 가장 먼저 에디션을 의심한다.

### 함께 설치되는 도구: rustfmt와 clippy

- `rustfmt`: 코드 서식(들여쓰기, 줄바꿈, 공백)을 공식 스타일로 맞춘다. 보통 `cargo fmt`로 부른다.
- `clippy`: 컴파일러보다 한 걸음 더 나아가 흔한 실수와 비효율적인 관용구를 찾아 주는 린터다. `cargo clippy`로 부른다. 컴파일은 되지만 고치는 편이 좋은 코드를 경고로 알려 준다.

두 도구 모두 `rustup`의 기본 설치 구성에 포함되어 있다. 이 컴퓨터에서 `rustup component list --installed`를 실행하면 `cargo`, `clippy`, `rust-docs`, `rust-std`, `rustc`, `rustfmt` 여섯 개가 대상 삼중항과 함께 나온다.

## 동작 원리

### 구성 요소의 관계

```mermaid
flowchart LR
  RUSTUP["rustup: 툴체인 관리자"] -->|"설치·선택"| TC_BOX
  subgraph TC_BOX["툴체인 stable 1.96.0 한 벌의 구성 요소"]
    CARGO["cargo: 빌드 도구·패키지 관리자"]
    RUSTC["rustc: 컴파일러"]
    STD["rust-std: 대상 플랫폼용 표준 라이브러리"]
    FMT["rustfmt: 서식 정리"]
    CLIPPY["clippy: 린터"]
  end
  TOML["Cargo.toml (name, version, edition)"] --> CARGO
  CARGO -->|"옵션을 붙여 호출"| RUSTC
  SRC["src/main.rs"] --> RUSTC
  STD -->|"링크"| RUSTC
  RUSTC --> EXE["네이티브 실행 파일"]
  EXE -->|"직접 실행"| OS["운영체제"]
```

그림의 흐름은 이렇다. `rustup`은 툴체인을 설치하고 어느 툴체인을 쓸지 고른다. 개발자는 보통 `cargo`에게 일을 시키고, `cargo`는 `Cargo.toml`을 읽어 알맞은 옵션으로 `rustc`를 호출한다. `rustc`는 소스를 컴파일하고 대상 플랫폼용 표준 라이브러리와 링크해 **운영체제가 바로 실행할 수 있는 실행 파일**을 만든다. 실행할 때는 `rustup`도 `cargo`도 `rustc`도 필요 없다.

### rustup의 프록시

터미널에서 `rustc`라고 치면 실제로 실행되는 것은 툴체인 안의 컴파일러가 아니라 `rustup`이 설치해 둔 같은 이름의 **프록시** 프로그램이다. 이 컴퓨터에서 확인한 결과는 다음과 같다.

```text
$ which rustc
(사용자 디렉터리)/.cargo/bin/rustc
$ rustup which rustc
(사용자 디렉터리)/.rustup/toolchains/stable-x86_64-pc-windows-msvc/bin/rustc.exe
```

PATH에 있는 것은 `.cargo/bin`의 프록시다. 프록시는 명령행의 `+툴체인` 지정, 디렉터리별 `rustup override` 설정, 프로젝트의 `rust-toolchain.toml`, 기본 툴체인 같은 설정을 정해진 우선순위에 따라 확인해 쓸 툴체인을 정한 뒤, 그 툴체인의 진짜 `rustc`를 실행한다. 그래서 디렉터리를 옮기기만 해도 다른 버전의 컴파일러가 실행될 수 있다. 플랫폼의 채점 이미지는 이 프록시를 거치지 않고 1.96.0 툴체인 디렉터리의 실행 파일을 직접 PATH에 넣어 둔다. 이미지 설정 파일의 주석이 밝힌 이유는 읽기 전용 파일 시스템에서도 동작하게 하는 것이고, 그 결과 어느 디렉터리에서 실행하든 항상 같은 컴파일러가 쓰인다.

### cargo는 rustc를 호출한다

`cargo build -v`를 실행하면 `cargo`가 실제로 어떤 명령을 실행하는지 볼 수 있다. 다음은 `hello`라는 패키지를 빌드할 때의 출력에서 `rustc` 호출 부분만 발췌한 것이다. 한 줄로 길게 나오는 출력을 여러 줄로 나누고, 중간의 다른 옵션 몇 개는 생략했으며, 경로는 줄이고 구분자는 `/`로 통일했다.

```text
     Running `.../rustc.exe --crate-name hello --edition=2024 src/main.rs
              --crate-type bin --emit=dep-info,link -C debuginfo=2
              --out-dir .../hello/target/debug/deps ...`
```

`Cargo.toml`의 `name`이 `--crate-name`으로, `edition`이 `--edition=2024`로, 바이너리 패키지라는 사실이 `--crate-type bin`으로 바뀌어 전달되었다. `cargo`는 컴파일을 직접 하지 않는다. 무엇을 어떤 순서로, 어떤 옵션으로 컴파일할지 정하고 `rustc`에게 시키는 조율자다. Java에 대응시키면 `rustc`는 `javac`, `cargo`는 Maven이나 Gradle에 해당한다. 차이는 `cargo`가 별도 설치하는 외부 도구가 아니라 공식 툴체인의 일부라는 점이다. 그래서 거의 모든 Rust 프로젝트가 같은 구조와 같은 명령을 쓴다.

### 에디션이 바꾸는 것과 바꾸지 않는 것

새 키워드를 추가하거나 문법 규칙을 바꾸면 기존 코드가 깨질 수 있다. 예를 들어 `gen`을 키워드로 만들면 `gen`이라는 변수를 쓰던 코드는 더 이상 컴파일되지 않는다. 6주마다 나오는 1.x 버전은 기존 코드를 깨지 않겠다고 약속했으므로 이런 변경을 그냥 넣을 수 없다. 에디션은 이 문제를 푸는 장치다.

- **에디션은 언어의 버전이 아니다.** Rust 1.96 컴파일러 하나가 2015, 2018, 2021, 2024 네 에디션을 모두 컴파일한다. 에디션은 "이 크레이트는 어느 시점의 규칙으로 읽어 달라"는 선택이다.
- **크레이트마다 고른다.** 내 크레이트는 2024, 내가 쓰는 라이브러리는 2018일 수 있다.
- **서로 다른 에디션의 크레이트를 함께 링크할 수 있다.** 에디션 규칙은 그 크레이트의 소스를 해석하는 데에만 적용된다. 크레이트 사이의 경계에서 오가는 것(공개된 함수와 타입)은 에디션과 무관하게 같은 방식으로 표현되므로 서로 호출할 수 있다. 표준 라이브러리도 하나뿐이고 모든 에디션의 크레이트가 그것을 함께 쓴다. 2015 에디션 라이브러리가 `async`라는 이름의 함수를 공개하고 있으면, `async`가 키워드인 2018 이후 에디션의 크레이트는 그 함수를 `r#async`라는 원시 식별자로 부를 수 있다.
- **새 에디션은 기존 코드를 깨뜨릴 수 있는 변경을 모은다.** 기존 코드를 깨뜨리지 않는 대부분의 새 기능은 에디션과 무관하게 새 버전에 바로 들어가 모든 에디션에서 쓸 수 있다.

에디션은 지금까지 2015(Rust 1.0), 2018(Rust 1.31에서 안정화), 2021(Rust 1.56), 2024(Rust 1.85)의 넷이다. 이 컴퓨터에서 `let async = 1;`을 컴파일하면 `--edition 2015`에서는 성공하고 `--edition 2018`에서는 ``expected identifier, found keyword `async` ``로 실패한다. 2018 에디션에서 `async`가 키워드가 되었기 때문이다. 같은 일이 2024 에디션에서 `gen`에 일어났다. 에디션 사이의 변경이 모두 문법에 관한 것은 아니며, 일부 규칙의 의미가 바뀐 경우도 있다. 기존 코드를 새 에디션으로 옮길 때는 `cargo fix --edition`이 기계적으로 고칠 수 있는 부분을 고쳐 준다.

### Java 개발 환경과의 대비

| 역할 | Java (J01에서 본 구성) | Rust |
|---|---|---|
| 설치와 버전 관리 | JDK 배포판을 설치. 여러 버전을 쓰려면 경로를 직접 바꾸거나 별도 도구를 쓴다 | `rustup`이 툴체인 여러 벌을 설치하고 디렉터리별로 고른다 |
| 컴파일러 | `javac`: 소스 → 플랫폼 독립 바이트코드(.class) | `rustc`: 소스 → 대상 플랫폼의 기계어(실행 파일, 라이브러리) |
| 빌드·의존성 관리 | Maven, Gradle (JDK 밖의 별도 도구) | `cargo` (공식 툴체인의 일부) |
| 표준 라이브러리 | Java SE 클래스 라이브러리. 실행할 때 JVM이 적재한다 | `std`. 기본 설정에서 컴파일할 때 실행 파일에 정적으로 링크된다 |
| 실행 | `java` 실행기가 JVM을 띄우고 class 파일을 적재해 해석·JIT 컴파일 | 운영체제가 실행 파일을 직접 실행. JVM 같은 별도 실행 환경이 없다 |
| 메모리 해제 | GC가 실행 중에 도달할 수 없는 객체를 회수 | 컴파일러가 정한 지점(값의 주인이 사라지는 곳)에서 해제 코드 실행 |
| 서식·린트 | JDK에 표준 도구 없음 | `rustfmt`, `clippy` (rustup 구성 요소) |

가장 큰 차이는 표의 "실행" 줄이다. Java 프로그램은 JVM 위에서 실행되므로 배포할 때 JVM이 대상 컴퓨터에 있어야 한다. Rust 프로그램은 컴파일이 끝나면 그 자체로 기계어 실행 파일이므로 대상 운영체제와 CPU만 맞으면 된다. 대신 Windows용, Linux용 실행 파일을 따로 컴파일해야 한다. 이 차이가 시작 시간, 배포 방식, GC의 유무로 어떻게 이어지는지는 [소스 코드가 실행 파일이 되기까지](lesson:R01-L03)에서 컴파일러 내부 단계와 함께 본다.

## 실행 예제

{{example:R01-L01-X01}}

Java의 가장 작은 프로그램에는 `public class Main`과 `public static void main(String[] args)`가 필요했다. Rust에서는 최상위에 `fn main()` 하나만 있으면 된다. Rust에서 함수는 클래스에 속하지 않아도 되고, `main`이 명령행 인자를 매개변수로 받지도 않는다(인자는 표준 라이브러리 함수로 따로 얻는다). `main`이 실행의 시작점이라는 것은 Java와 같다.

`println!`의 느낌표는 이것이 함수가 아니라 **매크로**라는 표시다. 매크로는 컴파일할 때 다른 코드로 펼쳐진다. `{}` 자리에 값을 끼워 넣는 서식 문자열을 컴파일 시점에 검사할 수 있는 것도 이 때문이다. 자세한 내용은 [서식 출력, 표준 입력, 컴파일러 진단 읽기](lesson:R01-L04)에서 다룬다.

`let minor_releases = 96;`에는 타입이 적혀 있지 않다. 컴파일러가 정수 리터럴과 쓰임새를 보고 타입을 추론했다(이 경우 기본 정수 타입인 `i32`가 된다. R02에서 다룬다). 추론은 컴파일 시점에 끝나므로 실행 파일 안에서 `weeks`는 처음부터 32비트 정수다. 타입을 적지 않았다고 해서 동적 타입이 되는 것이 아니다. `weeks / 52`는 정수끼리의 나눗셈이므로 Java와 마찬가지로 소수점 아래를 버린다. 576 / 52는 11.07…이므로 11이 출력된다.

{{example:R01-L01-X02}}

이 예제는 에디션이 실제로 무엇을 바꾸는지 보여 준다. 플랫폼은 모든 코드를 에디션 2024로 컴파일하고, 2024 에디션에서 `gen`은 앞으로의 기능을 위해 **예약된 키워드**다. 그래서 `gen`을 변수 이름으로 쓰려면 `r#gen`처럼 **원시 식별자**(raw identifier) 표기를 써야 한다. `r#`은 "뒤에 오는 단어를 키워드로 해석하지 말고 이름으로 취급하라"는 표시이며, 이름 자체는 `gen`이다. 실행 결과 `gen = 3, next = 4`에서 보듯 동작은 평범한 변수와 같다.

이 표기는 에디션 사이의 연결 고리이기도 하다. 2021 에디션으로 작성된 라이브러리가 `gen`이라는 함수를 공개하고 있으면, 2024 에디션의 크레이트는 그 함수를 `r#gen`으로 부를 수 있다. 서로 다른 에디션의 크레이트가 한 프로그램 안에서 함께 동작할 수 있는 이유 중 하나다. 일상적인 코드에서 원시 식별자를 쓸 일은 드물다. 예약어와 겹치지 않는 이름을 고르는 것이 보통이다.

## 오류 예제

{{example:R01-L01-X03}}

플랫폼의 컴파일러 출력은 다음과 같다.

```text
error: expected identifier, found reserved keyword `gen`
 --> src/main.rs:4:9
  |
4 |     let gen = 3;
  |         ^^^ expected identifier, found reserved keyword
  |
help: escape `gen` to use it as an identifier
  |
4 |     let r#gen = 3;
  |         ++

error: expected expression, found reserved keyword `gen`
 --> src/main.rs:5:20
  |
5 |     println!("{}", gen);
  |                    ^^^ expected expression
```

같은 소스를 이 컴퓨터에서 `rustc --edition 2021`로 컴파일하면 오류 없이 `3`을 출력한다. 소스는 그대로인데 에디션만 바꿨더니 결과가 달라졌다. 에디션이 "크레이트를 어느 규칙으로 읽을지"를 정한다는 직접적인 증거다.

메시지를 읽는 방법은 이렇다. 첫 줄은 무엇이 잘못되었는지다. `let` 다음에는 변수 이름(식별자)이 와야 하는데 예약된 키워드가 왔다. `-->` 줄은 파일과 위치(4번 줄 9번째 글자)이고, `^^^`가 문제의 토큰을 가리킨다. `help:` 아래에는 컴파일러가 제안하는 수정이 소스 모양 그대로 나오고, `++`가 추가할 글자 `r#`의 위치를 표시한다. 두 번째 오류는 같은 원인에서 이어진 것이다. 첫 오류를 고치면 함께 사라진다. 이 오류에는 `error[E0381]`처럼 대괄호 안에 붙는 오류 코드가 없다(오류 코드가 붙은 진단은 바로 다음 예제에서 본다). 소스를 토큰과 문장 구조로 읽는 구문 분석 단계의 오류 상당수는 코드 없이 보고된다. 오류 메시지의 구조는 [서식 출력, 표준 입력, 컴파일러 진단 읽기](lesson:R01-L04)에서 더 자세히 다룬다.

고치는 방법은 두 가지다. `help`의 제안대로 `r#gen`으로 쓰거나(R01-L01-X02), `generation`처럼 예약어가 아닌 이름으로 바꾼다. 보통은 두 번째가 읽기 쉽다.

{{example:R01-L01-X04}}

```text
error[E0381]: used binding `total` isn't initialized
 --> src/main.rs:8:28
  |
4 |     let total: i32; // 선언만 하고 값은 아직 넣지 않았다
  |         ----- binding declared here but left uninitialized
...
8 |     println!("total = {}", total); // 값이 들어간 적 없는 total을 읽는다
  |                            ^^^^^ `total` used here but it isn't initialized
  |
help: consider assigning a value
  |
4 |     let total: i32 = 42; // 선언만 하고 값은 아직 넣지 않았다
  |                    ++++
```

C에서 초기화하지 않은 지역 변수를 읽으면 그 자리에 우연히 남아 있던 값이 나오거나 미정의 동작이 된다. Rust 컴파일러는 모든 실행 경로에서 변수가 읽히기 전에 값을 받았는지 확인하고, 그렇지 않은 경로가 하나라도 있으면 실행 파일을 만들지 않는다. 메시지는 선언한 곳(4번 줄)과 읽은 곳(8번 줄)을 함께 가리킨다. `help`의 `42`는 예시 값일 뿐이다. 올바른 수정은 `total`에 들어가야 할 진짜 값을 정하는 것이다.

Java에서도 `variable might not have been initialized` 오류로 같은 상황을 막았다. 그러니 이 예제 자체는 Rust만의 특징이 아니다. 요점은 Rust가 이런 "실행 전에 증명할 수 있는 안전성 검사"의 범위를 해제된 메모리 사용과 데이터 경쟁까지 넓혔다는 데 있다. 그 확장이 R04와 R05의 소유권·빌림 규칙이고, 그 오류들도 이 메시지와 같은 형식으로 보고된다.

## 흔한 오해와 실패 원인

**오해 1. "에디션 2024는 Rust 2024 버전이다."**
버전은 1.96처럼 6주마다 올라가는 번호이고, 에디션은 크레이트마다 고르는 규칙 묶음이다. Rust 1.96 컴파일러는 네 에디션을 모두 컴파일한다. "에디션 2024를 쓰려면 2024년의 컴파일러가 필요하다"가 아니라 "에디션 2024를 지원하는 1.85 이상의 컴파일러가 필요하다"가 정확하다.

**오해 2. "에디션이 다른 라이브러리는 쓸 수 없다."**
에디션은 크레이트 단위의 선택이고, 서로 다른 에디션의 크레이트는 함께 링크된다. 2024 에디션 프로젝트가 2018 에디션으로 작성된 라이브러리에 의존하는 것은 흔한 일이다.

**오해 3. "Rust는 실행 중에 아무 검사도 하지 않는다."**
컴파일 시점에 증명할 수 있는 것은 컴파일 시점에 검사하고, 그럴 수 없는 것은 실행 중에 검사한다. 배열 인덱스의 범위 검사가 대표적이다. 실행 중 검사에 걸리면 프로그램은 panic으로 중단된다. 미정의 동작으로 넘어가지 않는다는 점이 C와 다르다. [소스 코드가 실행 파일이 되기까지](lesson:R01-L03)에서 실제 메시지를 본다.

**오해 4. "Rust 프로그램에는 메모리 누수가 없다."**
누수는 Rust의 안전성 약속에 포함되지 않는다. 표준 라이브러리에는 값을 의도적으로 해제하지 않는 안전한 함수도 있다. Rust가 보장하려는 것은 해제된 메모리를 쓰거나 두 번 해제하는 일이 없다는 것이지, 모든 메모리가 반드시 해제된다는 것이 아니다.

**오해 5. "cargo가 컴파일러다." 또는 "rustc만 있으면 충분하다."**
`cargo`는 `rustc`를 호출하는 빌드 도구다. 반대로 `rustc`만으로도 파일 하나짜리 프로그램은 컴파일할 수 있지만, 여러 파일과 외부 라이브러리를 조합하고 빌드 결과를 관리하는 일은 `cargo`의 몫이다. 이 플랫폼도 학습자 코드를 Cargo 패키지로 만들어 빌드한다.

**오해 6. "`rustc main.rs`로 컴파일한 결과와 플랫폼의 결과가 같아야 한다."**
`rustc`는 `--edition`을 생략하면 2015 에디션으로 컴파일한다. 플랫폼은 에디션 2024의 Cargo 패키지로 빌드한다. R01-L01-X03의 소스는 `rustc main.rs`로는 컴파일되고 플랫폼에서는 실패한다. 직접 실험할 때는 `--edition 2024`를 붙이거나 `cargo`를 쓴다.

**실패 원인 점검.** 같은 코드가 어떤 환경에서는 되고 어떤 환경에서는 안 되면 (1) `rustc --version`으로 컴파일러 버전, (2) `Cargo.toml`의 `edition`, (3) `rustup show`의 활성 툴체인과 그 이유(`active because:`)를 차례로 확인한다. 대부분의 차이는 이 셋 중 하나에서 나온다.

## 실무 적용과 한계

- **툴체인 고정.** 실무 프로젝트는 `rust-toolchain.toml`로 컴파일러 버전을 고정하거나, `Cargo.toml`의 `rust-version` 항목으로 "이 패키지를 빌드하려면 최소 몇 버전이 필요한지"를 밝힌다. 6주마다 새 버전이 나오므로, 아무것도 고정하지 않으면 팀원마다 다른 컴파일러를 쓰게 된다. 새 버전이 기존 코드를 깨지 않는다는 약속이 있어도 새 경고가 생기거나 clippy의 판단이 바뀌는 일은 있다.
- **rustfmt와 clippy를 CI에.** 서식 논쟁을 없애고 흔한 실수를 리뷰 전에 걸러내기 위해 많은 프로젝트가 `cargo fmt --check`와 `cargo clippy`를 CI 단계에 넣는다.
- **에디션 이전은 계획적으로.** 새 에디션이 나와도 기존 프로젝트가 당장 옮길 필요는 없다. 옮길 때는 `cargo fix --edition`으로 기계적 변경을 처리한 뒤 테스트로 동작을 확인한다.
- **한계: 컴파일 시간.** 검사를 컴파일 단계로 옮긴 대가로 컴파일이 오래 걸리는 편이다. 특히 최적화를 켠 빌드가 그렇다. 개발 중에는 코드 생성을 생략하는 `cargo check`로 빠르게 오류만 확인하는 습관이 도움이 된다([Cargo 프로젝트 구조와 명령](lesson:R01-L02)).
- **한계: 학습 곡선.** Java에서는 GC가 대신해 주던 "이 값을 누가 언제까지 쓰는가"라는 질문에 프로그래머가 코드로 답해야 한다. 처음에는 컴파일러가 거부하는 코드가 많을 수밖에 없다. 이 과정이 컴파일러 메시지를 읽는 법을 R01-L04에서 따로 다루는 이유다.
- **한계: 플랫폼별 빌드.** 실행 파일은 대상 플랫폼마다 따로 만들어야 한다. `rustup target add`로 다른 대상의 표준 라이브러리를 추가할 수 있지만, 실제로 링크하려면 그 플랫폼의 링커와 시스템 라이브러리도 필요한 경우가 많다.

## 자기 설명 확인 문제

**Q1.** Java는 GC로, C는 프로그래머의 주의력으로 메모리 해제 문제를 다룬다. Rust는 GC 없이 어떻게 해제 시점을 정하며, 그 방식이 실행 성능에 유리한 이유는 무엇인가?

<details><summary>모범 설명 보기</summary>

Rust는 값마다 주인이 하나라는 규칙(소유권)과 빌려 쓰는 동안의 규칙(빌림)을 언어에 넣고, 컴파일러가 이 규칙을 검사한다. 주인이 사라지는 지점이 코드에서 정적으로 정해지므로 컴파일러는 그 자리에 해제 코드를 넣는다. 규칙을 어겨 해제 후 사용이나 이중 해제가 가능한 프로그램은 컴파일 단계에서 거부된다. 해제 시점을 실행 중에 알아낼 필요가 없으니 살아 있는 객체를 추적하는 GC가 필요 없고, GC가 일하는 시간이나 그에 따른 멈춤도 없다. 검사 비용은 실행이 아니라 컴파일할 때 치른다.

</details>

**Q2.** Rust 1.96 컴파일러 하나가 2015 에디션과 2024 에디션 크레이트를 모두 컴파일하고 한 프로그램으로 링크할 수 있다. 에디션이 "언어 버전"이라면 왜 이것이 어색해지며, 에디션이 실제로는 무엇인가?

<details><summary>모범 설명 보기</summary>

언어 버전이라면 한 프로그램 안에 서로 다른 버전의 언어가 섞이는 셈이고, 각 버전에 맞는 컴파일러가 따로 필요할 것이다. 실제 에디션은 기존 코드를 깨뜨릴 수 있는 변경(새 키워드 예약 등)을 묶어 크레이트마다 선택하게 한 장치다. 컴파일러는 각 크레이트의 소스를 그 크레이트의 에디션 규칙으로 해석하고, 크레이트 사이에 공개되는 함수와 타입은 에디션과 무관하게 같은 방식으로 표현한다. 그래서 같은 컴파일러가 모든 에디션을 처리하고, 결과물을 함께 링크할 수 있다. 덕분에 언어가 진화해도 기존 라이브러리 생태계가 둘로 갈라지지 않는다.

</details>

**Q3.** R01-L01-X03의 소스는 `rustc --edition 2021`로는 컴파일되는데 플랫폼에서는 실패한다. 같은 소스인데 결과가 다른 이유를 설명하고, 소스를 고치는 두 방법의 차이를 말하라.

<details><summary>모범 설명 보기</summary>

플랫폼은 에디션 2024로 컴파일하고, 2024 에디션에서 `gen`은 예약된 키워드가 되었다. 2021 에디션에서는 `gen`이 평범한 식별자였으므로 같은 소스가 통과한다. 결과를 가른 것은 컴파일러 버전이 아니라 크레이트에 적용된 에디션이다. 고치는 방법 하나는 `r#gen`이라는 원시 식별자로 써서 "키워드가 아니라 이름"이라고 표시하는 것이고, 이름은 여전히 `gen`이다. 다른 하나는 `generation`처럼 예약어가 아닌 이름으로 바꾸는 것이다. 원시 식별자는 다른 에디션의 라이브러리가 공개한 이름을 그대로 불러야 할 때 필요하고, 새로 짓는 이름이라면 예약어를 피하는 편이 읽기 쉽다.

</details>

**Q4.** `rustc`라고 입력했는데 디렉터리에 따라 다른 버전의 컴파일러가 실행될 수 있는 이유를 rustup의 구조로 설명하라. 이 플랫폼의 채점 이미지가 이 구조를 거치지 않게 만든 이유는 무엇인가?

<details><summary>모범 설명 보기</summary>

PATH에 있는 `rustc`는 rustup이 설치한 프록시다. 프록시는 실행될 때 디렉터리별 override 설정, 현재 프로젝트의 `rust-toolchain.toml`, 기본 툴체인 같은 설정을 우선순위대로 확인해 쓸 툴체인을 고른 뒤 그 툴체인 안의 진짜 `rustc`를 실행한다. 그래서 `rust-toolchain.toml`이 있는 프로젝트 디렉터리에 들어가면 다른 버전이 실행될 수 있다. 채점 이미지는 1.96.0 툴체인 디렉터리의 실행 파일을 직접 PATH에 넣었다. 이미지 설정이 밝힌 직접적인 이유는 읽기 전용 파일 시스템에서 동작하게 하는 것이지만, 그 덕분에 프록시의 선택 과정이 끼어들 여지가 없어 어느 디렉터리에서 실행하든 같은 컴파일러가 쓰인다.

</details>

**Q5.** Java 프로그램을 다른 컴퓨터에서 실행하려면 그 컴퓨터에 JVM이 있어야 하지만, Rust로 만든 실행 파일은 그렇지 않다. 그 대신 Rust 쪽이 치러야 하는 비용은 무엇인가?

<details><summary>모범 설명 보기</summary>

`javac`는 플랫폼 독립적인 바이트코드를 만들고, 그것을 그 플랫폼의 기계어로 바꾸는 일은 실행 시점에 JVM이 맡는다. 그래서 JVM이 있어야 실행된다. `rustc`는 컴파일할 때 이미 대상 플랫폼의 기계어를 만들고 표준 라이브러리도 기본적으로 실행 파일 안에 링크하므로, 운영체제가 그 파일을 직접 실행한다. 대가는 실행 파일이 특정 플랫폼에 묶인다는 것이다. Windows용과 Linux용, x86_64용과 ARM용을 각각 컴파일해야 하고, 각 대상에 맞는 표준 라이브러리와 링커가 필요하다.

</details>

## 관련 실습

- [R01-E02 컴파일 시점 오류와 실행 시점 panic 구분](exercise:R01-E02): 주어진 코드의 문제가 컴파일 단계에서 거부되는지 실행 중에 드러나는지 판단하고 Java의 실행 모델과 비교하는 개념 문제다. 이 강의에서 잡은 "컴파일 시점 검사와 실행 중 검사"라는 큰 그림이 출발점이고, 판단의 구체적인 근거는 [소스 코드가 실행 파일이 되기까지](lesson:R01-L03)에서 배운다. 두 강의를 마친 뒤에 푼다.

다음 강의 [Cargo 프로젝트 구조와 명령](lesson:R01-L02)에서는 이 강의에서 본 `cargo`가 만드는 프로젝트의 구조와 `build`, `run`, `check` 명령의 차이를 직접 실행해 확인한다.

## 참고 자료

- [The Rust Programming Language, Introduction](https://doc.rust-lang.org/book/ch00-00-introduction.html): Rust가 겨냥하는 사용자와 목표.
- [The Rust Programming Language, 1.1 Installation](https://doc.rust-lang.org/book/ch01-01-installation.html): rustup으로 설치하고 갱신하는 방법.
- [The Rust Programming Language, Appendix E: Editions](https://doc.rust-lang.org/book/appendix-05-editions.html), [Appendix G: How Rust is Made and Nightly Rust](https://doc.rust-lang.org/book/appendix-07-nightly-rust.html): 에디션의 개념, 릴리스 채널과 6주 주기.
- [The Rust Edition Guide, What are editions?](https://doc.rust-lang.org/edition-guide/editions/index.html): 에디션의 설계 원칙과 크레이트 간 호환.
- [The rustc book, What is rustc?](https://doc.rust-lang.org/rustc/what-is-rustc.html), [Command-line Arguments](https://doc.rust-lang.org/rustc/command-line-arguments.html): `rustc`의 역할과 `--edition` 등의 옵션.
- [The Cargo Book](https://doc.rust-lang.org/cargo/index.html): `cargo`의 전체 문서.
- [The Rust Reference, Behavior considered undefined](https://doc.rust-lang.org/reference/behavior-considered-undefined.html): Rust가 미정의 동작으로 정한 목록.
- [The Rust Reference, Keywords](https://doc.rust-lang.org/reference/keywords.html), [Identifiers](https://doc.rust-lang.org/reference/identifiers.html): 에디션별 예약어와 원시 식별자.
- [오류 코드 E0381](https://doc.rust-lang.org/error_codes/E0381.html): 초기화되지 않은 변수 사용.

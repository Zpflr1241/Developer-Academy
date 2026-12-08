---
id: R01-L02
unit: R01
title: Cargo 프로젝트 구조와 명령
order: 2
summary: cargo new가 만드는 바이너리·라이브러리 패키지의 구조, Cargo.toml의 [package]와 [dependencies], 의존성 추가와 Cargo.lock이 만드는 재현 가능한 빌드, cargo build·run·check의 산출물과 속도 차이, dev와 release 프로필, target 디렉터리의 구조를 실제 명령 출력으로 익히고 플랫폼의 채점 환경이 Cargo를 어떻게 쓰는지 확인한다.
objectives:
  - cargo new로 바이너리 패키지와 라이브러리 패키지를 만들고 각 파일(Cargo.toml, src/main.rs, src/lib.rs, .gitignore)의 역할을 설명한다
  - 패키지와 크레이트, 바이너리 크레이트와 라이브러리 크레이트를 구분하고 Java의 패키지 개념과 혼동하지 않는다
  - Cargo.toml에 의존성을 추가했을 때 Cargo.lock이 기록하는 내용과 그것이 재현 가능한 빌드에 필요한 이유를 설명한다
  - cargo build, run, check가 만드는 산출물과 실행 시간의 차이를 근거로 상황에 맞는 명령을 고른다
  - dev와 release 프로필의 차이를 설명하고 target 디렉터리에서 각 프로필의 산출물을 찾는다
  - 플랫폼의 채점 환경이 만드는 Cargo 패키지의 구성(이름 exercise, 에디션 2024, 의존성 없음, 오프라인 dev 빌드)을 설명한다
prerequisites: [R01-L01]
estimated_minutes: 50
related_exercises: [R01-E01]
examples: [R01-L02-X01, R01-L02-X02, R01-L02-X03]
references:
  - {title: "The Rust Programming Language, 1.3 Hello, Cargo!", url: "https://doc.rust-lang.org/book/ch01-03-hello-cargo.html"}
  - {title: "The Rust Programming Language, 7.1 Packages and Crates", url: "https://doc.rust-lang.org/book/ch07-01-packages-and-crates.html"}
  - {title: "The Rust Programming Language, 14.1 Customizing Builds with Release Profiles", url: "https://doc.rust-lang.org/book/ch14-01-release-profiles.html"}
  - {title: "The Cargo Book, The Manifest Format", url: "https://doc.rust-lang.org/cargo/reference/manifest.html"}
  - {title: "The Cargo Book, Specifying Dependencies", url: "https://doc.rust-lang.org/cargo/reference/specifying-dependencies.html"}
  - {title: "The Cargo Book, Cargo.toml vs Cargo.lock", url: "https://doc.rust-lang.org/cargo/guide/cargo-toml-vs-cargo-lock.html"}
  - {title: "The Cargo Book, Profiles", url: "https://doc.rust-lang.org/cargo/reference/profiles.html"}
  - {title: "The Cargo Book, Build Cache", url: "https://doc.rust-lang.org/cargo/guide/build-cache.html"}
  - {title: "The Cargo Book, Environment Variables", url: "https://doc.rust-lang.org/cargo/reference/environment-variables.html"}
  - {title: "The Cargo Book, cargo check", url: "https://doc.rust-lang.org/cargo/commands/cargo-check.html"}
  - {title: "Rust 오류 코드 E0432", url: "https://doc.rust-lang.org/error_codes/E0432.html"}
version: 1.0.0
status: published
---

## 학습 목표

이 강의를 마치면 다음을 할 수 있다.

- `cargo new`로 바이너리 패키지와 라이브러리 패키지를 만들고, 생성된 파일 하나하나가 무슨 역할인지 말한다.
- "패키지"와 "크레이트"를 구분하고, 바이너리 크레이트와 라이브러리 크레이트의 차이를 설명한다. Java의 패키지와 Cargo의 패키지가 다른 개념이라는 것을 안다.
- `Cargo.toml`에 의존성 한 줄을 추가했을 때 `Cargo.lock`에 무엇이 기록되는지 보고, 그 파일이 "어제와 같은 빌드"를 보장하는 원리를 설명한다.
- `cargo build`, `cargo run`, `cargo check`가 각각 무엇을 만들고 무엇을 생략하는지 알고, 상황에 맞는 명령을 고른다.
- dev 프로필과 release 프로필의 차이를 표로 정리하고, `target` 디렉터리에서 각 산출물을 찾는다.
- 이 플랫폼이 학습자 코드를 어떤 Cargo 패키지로 만들어 빌드하는지 설명한다.

## 선수 지식

- [Rust의 설계 목표와 툴체인](lesson:R01-L01): `cargo`가 `rustc`를 호출하는 빌드 도구라는 것, 에디션의 의미, `rustc --edition` 옵션.
- 예제는 `fn main`, `println!`, `let`, 정수 산술과 함께 `env!`, `cfg!` 매크로를 쓴다. 두 매크로는 이 강의에서 설명하는 형태 그대로만 사용한다. 설명용 코드의 `mathlib::add(40, 2)`는 "`mathlib` 크레이트의 `add` 함수 호출"로 읽는다. 함수는 R02, 경로와 모듈은 R12에서 다룬다.
- Java 실무에서 Maven이나 Gradle을 써 본 적이 있으면 비교에 도움이 되지만 필수는 아니다.

## 개념과 배경

### 왜 빌드 도구가 필요한가

파일 하나짜리 프로그램은 `rustc --edition 2024 main.rs`로 충분하다. 프로그램이 커지면 사정이 달라진다. 다른 사람이 만든 라이브러리를 내려받아 먼저 컴파일하고, 그 결과를 내 코드를 컴파일할 때 넘겨야 한다. 라이브러리가 또 다른 라이브러리에 의존하면 순서를 따져야 한다. 어제 빌드했을 때와 오늘 빌드할 때 라이브러리 버전이 달라지면 안 된다. 바뀐 파일만 다시 컴파일해 시간을 아끼고 싶다. 이 일을 매번 손으로 할 수는 없다.

Cargo는 이 문제들을 한곳에서 푼다. 프로젝트의 설정 파일(`Cargo.toml`)을 읽고, 의존 라이브러리를 찾아 버전을 정하고(`Cargo.lock`), 필요한 순서로 `rustc`를 호출하고, 결과를 정해진 디렉터리(`target`)에 모은다. Java에서 Maven의 `pom.xml`이나 Gradle의 `build.gradle`이 하던 일에 해당한다. 차이는 Cargo가 공식 툴체인에 포함되어 있어서 거의 모든 Rust 프로젝트가 같은 구조, 같은 명령을 쓴다는 점이다.

### 패키지와 크레이트

두 용어는 자주 섞여 쓰이지만 가리키는 대상이 다르다.

- **크레이트**(crate)는 `rustc`가 한 번에 컴파일하는 단위다. 시작 파일(크레이트 루트) 하나에서 출발해 그 파일이 포함하는 모든 코드가 하나의 크레이트가 된다. 크레이트는 두 종류다.
  - **바이너리 크레이트**: `main` 함수가 있고 실행 파일로 컴파일된다.
  - **라이브러리 크레이트**: `main`이 없고, 다른 크레이트가 가져다 쓸 함수와 타입을 제공한다. 컴파일 결과는 Rust 전용 라이브러리 파일(`.rlib`)이다.
- **패키지**(package)는 Cargo가 다루는 단위다. `Cargo.toml` 하나와 그것이 기술하는 크레이트들의 묶음이다. 패키지는 라이브러리 크레이트를 최대 하나, 바이너리 크레이트를 원하는 만큼 가질 수 있고, 적어도 크레이트 하나는 있어야 한다.

Cargo는 파일 위치로 크레이트를 찾는 관례를 쓴다. `src/main.rs`가 있으면 패키지 이름과 같은 이름의 바이너리 크레이트, `src/lib.rs`가 있으면 패키지 이름과 같은 이름의 라이브러리 크레이트로 본다. 둘 다 있으면 크레이트 두 개를 가진 패키지다. `src/bin/` 아래의 파일은 각각 추가 바이너리 크레이트가 된다. 이 관례 덕분에 `Cargo.toml`에 크레이트 목록을 따로 적지 않아도 된다.

Java의 `package com.example.app;`은 클래스 이름의 **이름 공간**이다. Cargo의 패키지는 이름 공간이 아니라 **빌드와 배포의 단위**다. Java의 패키지에 가까운 Rust 개념은 모듈이며 R12에서 다룬다.

## 문법과 사용법

### cargo new: 패키지 만들기

다음은 저장소 밖의 빈 임시 디렉터리에서 cargo 1.96으로 실제 실행한 결과다.

```text
$ cargo new hello
    Creating binary (application) `hello` package
note: see more `Cargo.toml` keys and their definitions at https://doc.rust-lang.org/cargo/reference/manifest.html
$ cargo new --lib mathlib
    Creating library `mathlib` package
note: see more `Cargo.toml` keys and their definitions at https://doc.rust-lang.org/cargo/reference/manifest.html
```

만들어진 파일은 다음과 같다(`.git` 디렉터리 내부는 생략).

```text
hello/                    mathlib/
  .git/                     .git/
  .gitignore                .gitignore
  Cargo.toml                Cargo.toml
  src/                      src/
    main.rs                   lib.rs
```

- `Cargo.toml`: 패키지 설정 파일(매니페스트).
- `src/main.rs`: 바이너리 크레이트의 루트. `Hello, world!`를 출력하는 `main`이 들어 있다.
- `src/lib.rs`: 라이브러리 크레이트의 루트. `cargo new --lib`은 두 수를 더하는 `add` 함수와 그것을 검사하는 테스트 하나를 넣어 둔다. 테스트는 [cargo test로 테스트 실행하고 결과 읽기](lesson:R01-L05)에서 다룬다.
- `.git/`, `.gitignore`: 이미 Git 저장소 안이 아니면 `cargo new`가 새 Git 저장소를 만든다. `.gitignore`의 내용은 `/target` 한 줄이다. 빌드 결과물은 언제든 다시 만들 수 있으므로 버전 관리에 넣지 않는다.

이미 있는 디렉터리를 패키지로 만들 때는 `cargo init`을 쓴다. 패키지 이름은 디렉터리 이름에서 정해진다.

### Cargo.toml의 구조

`cargo new hello`가 만든 `Cargo.toml`은 다음과 같다.

```toml
[package]
name = "hello"
version = "0.1.0"
edition = "2024"

[dependencies]
```

이 파일은 TOML 형식이다. `[package]`처럼 대괄호로 묶은 줄이 **표**(table)의 시작이고, 그 아래의 `키 = 값` 줄이 그 표에 속한다.

- `[package]`: 패키지 자체에 대한 정보.
  - `name`: 패키지 이름. 기본 크레이트 이름도 여기서 정해진다. 이름에 `-`가 있으면 코드에서 쓰는 크레이트 이름은 `_`로 바뀐다(`my-app` → `my_app`).
  - `version`: 패키지 버전. `주.부.수`(major.minor.patch) 형식의 의미적 버전(SemVer)을 쓴다.
  - `edition`: 이 패키지의 크레이트를 어느 에디션 규칙으로 컴파일할지. Cargo는 이 값을 `rustc --edition`으로 넘긴다.
- `[dependencies]`: 이 패키지가 의존하는 다른 패키지 목록. 처음에는 비어 있다.

### 의존성 한 줄 추가하기

crates.io(공개 패키지 저장소)에 있는 패키지에 의존하려면 `[dependencies]` 아래에 이름과 버전 요구 조건을 적는다. 다음은 **실행하지 않은 설명용 예시**다. 이 교재는 네트워크에서 패키지를 내려받지 않는다.

```toml
[dependencies]
rand = "0.8.5"
```

`"0.8.5"`는 "정확히 0.8.5"가 아니라 "0.8.5와 호환되는 버전"이라는 요구 조건이다. Cargo의 기본 규칙에서 이것은 0.8.5 이상 0.9.0 미만을 뜻한다(1.0 이전 버전에서는 부 버전이 바뀌면 호환되지 않는다고 본다). 직접 적는 대신 `cargo add rand` 명령으로 추가할 수도 있지만, 이 명령은 crates.io에서 최신 버전을 조회하므로 네트워크가 필요하다.

네트워크 없이 의존성의 동작을 확인하려고, 앞에서 만든 `mathlib` 라이브러리를 **경로(path) 의존성**으로 `hello`에 추가했다. `cargo add`는 경로 의존성에 대해서는 네트워크 없이 동작한다(실제 출력, 괄호 안의 경로는 생략).

```text
$ cargo add --offline --path ../mathlib
      Adding mathlib (local) to dependencies
     Locking 1 package to latest Rust 1.96.0 compatible version
      Adding mathlib v0.1.0 (...)
```

`Cargo.toml`에는 다음 한 줄이 추가되었다.

```toml
[dependencies]
mathlib = { version = "0.1.0", path = "../mathlib" }
```

`hello`의 `main`에서 `mathlib::add(40, 2)`를 호출하도록 바꾸고 `cargo run`을 실행하면 Cargo가 의존성부터 컴파일한다.

```text
$ cargo run
   Compiling mathlib v0.1.0 (...)
   Compiling hello v0.1.0 (...)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.59s
     Running `target\debug\hello.exe`
total = 42
```

`mathlib`이 먼저, `hello`가 나중에 컴파일되었다. `hello`를 컴파일하려면 `mathlib`의 컴파일 결과가 있어야 하기 때문이다. `Running` 줄의 경로가 `target\debug\hello.exe`인 것은 이 교재를 쓴 컴퓨터가 Windows이기 때문이며, Linux에서는 `target/debug/hello`다. 걸린 시간은 컴퓨터와 상황에 따라 달라진다.

### Cargo.lock: 정확히 무엇으로 빌드했는가

위 빌드 뒤 `hello/Cargo.lock`의 내용은 다음과 같다.

```toml
# This file is automatically @generated by Cargo.
# It is not intended for manual editing.
version = 4

[[package]]
name = "hello"
version = "0.1.0"
dependencies = [
 "mathlib",
]

[[package]]
name = "mathlib"
version = "0.1.0"
```

첫 줄의 주석대로 이 파일은 Cargo가 만들고 고친다. 사람이 직접 편집하지 않는다. `version = 4`는 잠금 파일 형식의 버전이다. `[[package]]` 항목마다 빌드에 실제로 쓰인 패키지 하나와 그 **정확한 버전**, 그리고 그 패키지가 의존하는 패키지 목록이 기록된다.

crates.io 의존성이면 항목에 출처와 체크섬이 더 붙는다. 다음은 그 모양을 보이기 위한 설명용 예시다(실행하지 않았다).

```toml
[[package]]
name = "rand"
version = "0.8.5"
source = "registry+https://github.com/rust-lang/crates.io-index"
checksum = "(내려받은 파일의 해시 값)"
dependencies = [
 ...
]
```

`Cargo.toml`이 "어떤 범위의 버전이면 된다"는 **요구**를 적는다면, `Cargo.lock`은 "이번에 실제로 이 버전을 골랐다"는 **결정**을 적는다. 잠금 파일이 있으면 Cargo는 요구 조건을 다시 풀지 않고 기록된 버전을 그대로 쓴다. 그 사이에 0.8.6이 새로 나왔더라도 0.8.5로 빌드한다. 체크섬은 내려받은 내용이 기록 당시와 같은지 확인하는 데 쓰인다. 그래서 `Cargo.lock`을 버전 관리에 함께 넣으면 다른 사람의 컴퓨터, CI 서버, 몇 달 뒤의 내 컴퓨터에서도 같은 의존성으로 빌드된다. 이것이 **재현 가능한 빌드**다. 의존성을 요구 범위 안에서 새 버전으로 올리고 싶으면 `cargo update`로 잠금 파일을 갱신한다.

한 가지 규칙을 기억한다. 빌드에 쓰이는 잠금 파일은 **최상위 패키지의 것 하나**다. `mathlib`이 자기 `Cargo.lock`을 가지고 있더라도 `hello`를 빌드할 때는 무시되고 `hello`의 `Cargo.lock`만 쓰인다.

### cargo build, run, check

| 명령 | 하는 일 | 산출물 |
|---|---|---|
| `cargo build` | 의존성과 패키지를 컴파일하고 링크 | `target/debug/`의 실행 파일 또는 라이브러리 |
| `cargo run` | 필요하면 `build`를 한 뒤 실행 파일을 실행. `cargo run -- 인자`로 프로그램에 인자를 넘긴다 | `build`와 같음 + 프로그램 실행 |
| `cargo check` | 오류 검사까지만 하고 기계어 생성과 링크를 생략 | 실행 파일 없음. 다음 컴파일에 필요한 메타데이터(`.rmeta`)만 |
| `cargo build --release` | release 프로필로 컴파일 | `target/release/`의 산출물 |

같은 패키지에서 실제로 실행한 결과는 다음과 같다(괄호 안의 경로는 생략).

```text
$ cargo check
    Checking hello v0.1.0 (...)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.21s
$ cargo build
   Compiling hello v0.1.0 (...)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.22s
$ cargo build
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.14s
$ cargo build --release
   Compiling hello v0.1.0 (...)
    Finished `release` profile [optimized] target(s) in 0.26s
```

`check`는 `Checking`, `build`는 `Compiling`이라고 표시한다. 두 번째 `cargo build`에는 `Compiling` 줄이 없다. 소스가 바뀌지 않았으므로 다시 컴파일할 것이 없다고 판단한 것이다. `Finished` 줄의 대괄호는 어느 프로필로 빌드했는지를 요약한다. dev 프로필은 `[unoptimized + debuginfo]`(최적화 없음, 디버그 정보 포함), release 프로필은 `[optimized]`다. 이 예제는 너무 작아서 시간 차이가 드러나지 않지만, 큰 프로젝트에서는 기계어 생성과 링크를 건너뛰는 `cargo check`가 `cargo build`보다 눈에 띄게 빠르다.

### dev 프로필과 release 프로필

**프로필**은 컴파일 옵션의 묶음이다. `cargo build`와 `cargo run`은 기본으로 dev 프로필을, `--release`를 붙이면 release 프로필을 쓴다. Cargo Book이 정한 두 프로필의 기본값 중 중요한 것은 다음과 같다.

| 설정 | dev | release | 의미 |
|---|---|---|---|
| `opt-level` | 0 | 3 | 최적화 수준. 0은 최적화 없음 |
| `debug` | 전체 디버그 정보 | 없음 | 디버거가 쓰는 소스 줄·변수 정보 |
| `debug-assertions` | 켜짐 | 꺼짐 | `cfg!(debug_assertions)`가 `true`인지 |
| `overflow-checks` | 켜짐 | 꺼짐 | 정수 오버플로를 실행 중에 검사해 panic으로 알리는지 |
| `incremental` | 켜짐 | 꺼짐 | 이전 컴파일 결과를 재사용하는 증분 컴파일 |
| `codegen-units` | 256 | 16 | 코드 생성을 몇 조각으로 나눠 병렬로 할지 |

dev 프로필은 **빨리 컴파일되고 문제를 잘 드러내는** 쪽으로, release 프로필은 **빨리 실행되는** 쪽으로 맞춰져 있다. 특히 `overflow-checks`의 차이는 프로그램의 동작을 바꾼다. 같은 덧셈이 dev 빌드에서는 panic으로 중단되고 release 빌드에서는 값이 한 바퀴 돌아 작은 수가 된다. 이 동작은 [소스 코드가 실행 파일이 되기까지](lesson:R01-L03)에서 실제 메시지로 보고, 정수 표현과 함께 R02-L03에서 자세히 다룬다.

`cargo build -v`로 Cargo가 `rustc`에 넘기는 옵션을 보면 프로필의 차이가 그대로 드러난다(발췌).

```text
cargo check            → --emit=dep-info,metadata
cargo build            → --emit=dep-info,link -C debuginfo=2 ...
cargo build --release  → --emit=dep-info,link -C opt-level=3 ... -C strip=debuginfo
```

`--emit`은 `rustc`에게 무엇을 만들어 내라고 하는지다. `check`는 `metadata`만 요청하고 `link`(실행 파일까지 완성)를 요청하지 않는다. dev 빌드는 `-C debuginfo=2`로 전체 디버그 정보를 넣고, release 빌드는 `-C opt-level=3`으로 최적화를 켜고 디버그 정보를 실행 파일에서 걷어 낸다.

## 동작 원리

### 패키지 디렉터리와 target 디렉터리

```mermaid
flowchart TB
  PKG["hello/ (패키지 루트)"] --> TOML["Cargo.toml: 요구 (name, version, edition, dependencies)"]
  PKG --> LOCK["Cargo.lock: 결정 (실제로 쓴 정확한 버전)"]
  PKG --> SRC["src/"]
  SRC --> MAIN["main.rs: 바이너리 크레이트 루트"]
  SRC --> LIB["lib.rs: 라이브러리 크레이트 루트 (있을 때)"]
  PKG --> TGT["target/ (빌드 결과, 버전 관리 제외)"]
  TGT --> DBG["debug/: dev 프로필"]
  TGT --> REL["release/: release 프로필"]
  DBG --> EXE["hello 실행 파일 (deps의 결과를 꺼내 놓은 최종 산출물)"]
  DBG --> DEPS["deps/: 모든 크레이트의 컴파일 결과 (.rlib, .rmeta, 실행 파일)"]
  DBG --> FP[".fingerprint/: 다시 컴파일할지 판단하는 기록"]
  DBG --> INC["incremental/: 증분 컴파일 캐시"]
  DBG --> BUILD["build/: 빌드 스크립트 결과"]
```

의존성을 추가한 패키지에서 `cargo clean`으로 `target`을 지운 뒤 `cargo build`만 실행하고 `target/debug/deps`를 보면 다음 파일들이 있었다.

```text
hello.d
hello.exe
hello.pdb
libmathlib-1205385055186e16.rlib
libmathlib-1205385055186e16.rmeta
mathlib-1205385055186e16.d
```

- `libmathlib-....rlib`: 라이브러리 크레이트 `mathlib`의 컴파일 결과. `hello`를 링크할 때 쓰인다.
- `.rmeta`: 크레이트의 메타데이터(공개된 함수와 타입의 정보). 다른 크레이트를 **검사**하는 데에는 이것만 있으면 된다.
- `hello.exe`: 실행 파일. Cargo는 같은 실행 파일을 `target/debug/hello.exe`에도 놓아 두며, 사람은 그쪽을 쓴다. Windows에서는 디버그 정보가 별도 파일 `hello.pdb`에 담긴다. Linux라면 `.pdb` 없이 `deps`에 `hello-(구분자)`처럼 꼬리가 붙은 실행 파일이 생기고, `target/debug/`에는 확장자 없는 `hello`가 놓인다(플랫폼의 Linux 이미지에서 확인했다).
- `.d`: 이 산출물이 어떤 소스 파일들에 의존하는지 적은 목록.
- 파일 이름의 `-1205385055186e16` 같은 꼬리는 Cargo가 크레이트 이름, 버전, 컴파일 옵션 등으로 계산해 붙인 구분자다. 같은 크레이트를 서로 다른 설정으로 컴파일한 결과가 섞이지 않게 한다.

`cargo clean`으로 `target`을 지운 뒤 `cargo check`만 실행하면 `deps`에는 `libhello-....rmeta`, `libmathlib-....rmeta`와 `.d` 파일만 생기고 실행 파일과 `.rlib`은 없다. `check`가 기계어를 만들지 않는다는 것을 파일로 확인할 수 있다.

### 명령의 흐름

```mermaid
flowchart LR
  CMD["cargo build / run / check"] --> READ["Cargo.toml 읽기"]
  READ --> RESOLVE["의존성 버전 결정"]
  LOCKF["Cargo.lock"] -->|"있으면 기록된 버전 사용"| RESOLVE
  RESOLVE -->|"없거나 바뀌면 새로 기록"| LOCKF
  RESOLVE --> FPC["fingerprint 비교: 바뀐 크레이트만 골라냄"]
  FPC --> ORDER["의존성 순서대로 rustc 호출: mathlib 다음 hello"]
  ORDER -->|"check"| META[".rmeta만 생성하고 끝"]
  ORDER -->|"build"| LINK["기계어 생성과 링크"]
  LINK --> BIN["target/debug/hello"]
  BIN -->|"run"| EXEC["실행"]
```

Cargo가 매번 모든 것을 다시 컴파일하지 않는 이유가 `.fingerprint`다. Cargo는 각 크레이트를 컴파일할 때 소스 파일의 변경 정보, 컴파일 옵션, 의존성의 상태를 기록해 둔다. 다음 명령에서 기록과 비교해 바뀐 것이 없는 크레이트는 건너뛴다. 앞의 두 번째 `cargo build`가 `Compiling` 없이 끝난 이유다. `src/main.rs`만 고치면 `mathlib`은 다시 컴파일하지 않고 `hello`만 다시 컴파일한다.

### check가 생략하는 것과 그 결과

`cargo check`는 오류 검사에 필요한 단계까지만 실행하고 기계어 생성과 링크를 건너뛴다. 대부분의 컴파일 오류는 그 앞 단계에서 나오므로 편집하면서 확인하는 용도로는 `check`가 알맞다. 그러나 `check`를 통과했다고 `build`가 반드시 성공하는 것은 아니다. 이 교재를 쓰면서 실제로 확인한 사례가 있다. 다음 코드는 크기 3인 배열에 인덱스 3으로 접근한다(설명용 코드 조각).

```rust
let scores = [70, 85, 90];
let index = 3;
let value = scores[index];
```

이 코드가 든 `main`을 rustc 1.96에서 확인하면 `cargo check`는 오류 없이 끝나고, `cargo build`는 `error: this operation will panic at runtime`으로 실패한다(R01-L03의 예제 R01-L03-X06과 같은 코드다). 상수 덧셈 오버플로를 잡는 `arithmetic_overflow`도 같았다. 이 오류를 내는 검사(lint)가 rustc 안의 어느 단계에서 실행되는지는 구현 세부사항이고, 여기서 확실한 것은 rustc 1.96에서 `check`만으로는 이 오류가 보고되지 않았다는 관찰이다. 버전에 따라 달라질 수 있다. 링크 단계에서만 드러나는 오류(라이브러리를 찾지 못하는 경우 등)도 `check`로는 발견되지 않는다. 그래서 편집 중에는 `check`로 빠르게 확인하고, 커밋하거나 제출하기 전에는 `build`나 테스트로 확인한다.

### 플랫폼의 채점 환경이 쓰는 Cargo 패키지

이 플랫폼에서 학습자는 `src/main.rs`(또는 문제에 따라 `src/lib.rs`)만 제출한다. 나머지는 채점기가 만든다. `docs/EXERCISE_SPEC.md` 4.1절은 Rust 문제의 `Cargo.toml`을 채점기가 생성하고 패키지 이름이 `exercise`, 에디션이 2024이며 외부 의존성이 없다고 정한다. 채점기가 실제로 만드는 `Cargo.toml`은 다음과 같다.

```toml
[package]
name = "exercise"
version = "0.1.0"
edition = "2024"

[dependencies]
```

`docs/TEST_SPEC.md` 1.3절에 따르면 제출 코드는 `cargo build --offline --message-format=json`으로 컴파일하고, 빌드된 실행 파일을 직접 실행한다. 이 설정에서 따라 나오는 사실은 다음과 같다.

- **패키지 이름이 `exercise`다.** 라이브러리 문제의 테스트가 `use exercise::함수이름;`으로 학습자 코드를 가져오는 이유다.
- **에디션은 2024로 고정된다.** [Rust의 설계 목표와 툴체인](lesson:R01-L01)에서 본 `gen` 예약어 오류가 플랫폼에서 나는 이유다.
- **의존성이 없고 네트워크가 차단된다.** `--offline` 옵션에 더해 채점 컨테이너는 네트워크 없이 실행된다. 표준 라이브러리만 쓸 수 있다.
- **dev 프로필로 빌드한다.** `--release`를 붙이지 않으므로 `debug-assertions`와 `overflow-checks`가 켜져 있다. 다만 채점기 구현은 컴파일 시간을 줄이려고 dev 프로필의 디버그 정보 생성을 끄고 증분 컴파일도 끈다. panic이 일어난 파일과 줄 번호는 디버그 정보와 별개라서 그대로 출력된다.
- **학습자는 `Cargo.toml`을 고칠 수 없다.** 그래서 플랫폼의 문제는 표준 라이브러리만으로 풀 수 있게 만들어져 있다.

## 실행 예제

{{example:R01-L02-X01}}

`env!("이름")`은 **컴파일하는 순간**의 환경 변수 값을 읽어 문자열로 박아 넣는 매크로다. Cargo는 `rustc`를 호출할 때 `CARGO_PKG_NAME`, `CARGO_PKG_VERSION` 같은 환경 변수에 `Cargo.toml`의 값을 넣어 둔다. 출력은 플랫폼의 `Cargo.toml` 그대로다. 패키지 이름 `exercise`, 버전 `0.1.0`, 그리고 Cargo가 버전을 세 부분으로 나눈 `0 / 1 / 0`이다. `CARGO_CRATE_NAME`과 `CARGO_BIN_NAME`도 `exercise`다. 패키지에 `src/main.rs` 하나만 있으므로 바이너리 크레이트의 이름이 패키지 이름을 따른 것이다.

이 값들은 실행할 때 읽는 것이 아니다. 실행 파일 안에 이미 문자열로 들어 있으므로, 실행 파일을 다른 컴퓨터로 옮겨도 같은 값이 출력된다. 같은 소스를 `cargo new hello`로 만든 패키지에서 빌드하면 `hello`가 출력된다. 실무에서는 프로그램의 `--version` 출력에 `Cargo.toml`의 버전을 넣을 때 이 방법을 쓴다. 버전을 두 곳에 따로 적지 않아도 된다.

{{example:R01-L02-X02}}

`cfg!(설정)`은 컴파일할 때의 설정을 보고 그 자리에 `true` 또는 `false`를 넣는다. 플랫폼은 dev 프로필로 빌드하므로 `debug_assertions`가 `true`다. `test`는 `cargo test`가 테스트용으로 컴파일할 때만 켜지는 설정이라 여기서는 `false`다.

같은 소스를 이 교재를 쓴 컴퓨터에서 release 프로필로 실행한 결과는 다음과 같다.

```text
$ cargo run --release
   Compiling exercise v0.1.0 (...)
    Finished `release` profile [optimized] target(s) in 0.29s
     Running `target\release\exercise.exe`
debug_assertions = false
test             = false
area             = 42
```

소스 한 글자 바꾸지 않았는데 첫 줄의 출력이 달라졌다. 프로필은 "같은 프로그램을 빠르게 빌드하는 방법"이 아니라 **실행 파일에 들어가는 내용 자체를 바꿀 수 있는 설정**이다. 반면 `area = 42`처럼 정상 범위의 계산 결과는 프로필과 무관하게 같다. 실무 코드가 dev와 release에서 다르게 동작하는 것은 대개 이런 설정에 기대는 코드(디버그 전용 검사, 오버플로)가 있을 때다.

## 오류 예제

{{example:R01-L02-X03}}

플랫폼의 컴파일러 출력은 다음과 같다.

```text
error[E0432]: unresolved import `rand`
 --> src/main.rs:5:5
  |
5 | use rand::Rng;
  |     ^^^^ use of unresolved module or unlinked crate `rand`
  |
  = help: if you wanted to use a crate named `rand`, use `cargo add rand` to add it to your `Cargo.toml`

For more information about this error, try `rustc --explain E0432`.
```

`use rand::Rng;`은 "`rand` 크레이트의 `Rng`를 가져온다"는 선언이다. 표준 라이브러리를 제외하면 `rustc`는 다른 크레이트를 스스로 찾아 나서지 않는다. Cargo로 빌드할 때는 Cargo가 `--extern 이름=파일경로` 옵션으로 알려 준 크레이트만 외부 크레이트로 인식한다. `[dependencies]`가 비어 있으니 Cargo는 아무것도 알려 주지 않았고, `rustc`는 `rand`가 이 크레이트 안의 모듈인지 외부 크레이트인지 찾지 못했다. 메시지의 "unresolved module or unlinked crate"가 바로 이 두 가능성을 말한다.

`help` 줄은 Cargo를 통해 빌드되었다는 것을 알고 `cargo add rand`를 제안한다. 일반 프로젝트라면 올바른 해결책이다. 플랫폼에서는 `Cargo.toml`을 고칠 수 없고 네트워크도 없으므로, 외부 크레이트가 필요한 방식 대신 표준 라이브러리로 해결해야 한다. 같은 소스를 Cargo 없이 `rustc --edition 2024 main.rs`로 직접 컴파일하면 이 `help` 대신 ``help: you might be missing a crate named `rand` ``라는 일반적인 안내만 나온다(이 교재를 쓴 컴퓨터에서 확인했다). Cargo를 통해 빌드되었는지에 따라 제안이 달라진 것이다. 컴파일러의 제안은 빌드 상황에 따라 달라지므로, 제안을 그대로 따르기 전에 그것이 지금의 환경에서 가능한지 판단해야 한다.

## 흔한 오해와 실패 원인

**오해 1. "Cargo 패키지는 Java 패키지와 같은 것이다."**
Java의 패키지는 클래스 이름의 이름 공간이다. Cargo의 패키지는 `Cargo.toml`로 기술되는 빌드·배포 단위이고, 그 안에 크레이트가 있다. 이름 공간 역할은 Rust의 모듈이 한다(R12).

**오해 2. "`Cargo.toml`에 `"0.8.5"`라고 쓰면 0.8.5만 쓴다."**
버전 문자열은 요구 조건이다. 기본 규칙에서 0.8.5 이상 0.9.0 미만을 허용한다. 실제로 쓰인 정확한 버전은 `Cargo.lock`에 있다. "어제와 같은 버전으로 빌드되는가"를 보장하는 것은 `Cargo.toml`이 아니라 `Cargo.lock`이다.

**오해 3. "`Cargo.lock`은 자동 생성 파일이니 버전 관리에서 빼도 된다."**
잠금 파일을 빼면 다른 환경에서 빌드할 때 요구 조건을 다시 풀어 다른 버전이 선택될 수 있다. 재현 가능한 빌드가 필요하면 커밋한다. 반대로 `target/`은 언제든 다시 만들 수 있으므로 커밋하지 않는다. 손으로 `Cargo.lock`을 편집하지도 않는다. 버전을 바꾸려면 `Cargo.toml`을 고치거나 `cargo update`를 쓴다.

**오해 4. "`cargo check`가 통과하면 빌드도 성공한다."**
`check`는 기계어 생성과 링크를 생략한다. 위에서 본 것처럼 rustc 1.96에서는 `unconditional_panic` 같은 일부 lint 오류가 `check`에서는 나오지 않고 `build`에서만 나왔다. 제출 전에는 `build`나 `run`으로 확인한다.

**오해 5. "release 빌드는 똑같은 프로그램이 빨라질 뿐이다."**
최적화 외에 `debug-assertions`와 `overflow-checks`가 꺼진다. 오버플로가 일어나는 코드는 dev에서 panic, release에서 다른 값을 내므로 결과가 달라진다. 성능을 잴 때는 release로, 정확성을 확인할 때는 dev로 먼저 실행하는 습관이 필요하다.

**오해 6. "`cargo run`은 매번 전부 다시 컴파일한다."**
fingerprint를 비교해 바뀐 크레이트만 다시 컴파일한다. 처음 빌드가 오래 걸리는 것은 의존성을 모두 컴파일하기 때문이고, 그 뒤로는 고친 크레이트만 컴파일한다. 반대로 원인을 알 수 없는 빌드 이상이 생기면 `cargo clean`으로 `target`을 지우고 처음부터 빌드해 캐시 문제를 배제할 수 있다.

**실패 원인 점검.** Cargo 관련 오류가 나면 (1) 명령을 패키지 루트(`Cargo.toml`이 있는 디렉터리)나 그 하위에서 실행했는지, (2) 쓰려는 크레이트가 `[dependencies]`에 있는지, (3) dev와 release 중 어느 프로필로 실행했는지를 확인한다.

## 실무 적용과 한계

- **편집은 check, 확인은 build와 test.** 편집기의 Rust 지원 도구(rust-analyzer 등)는 저장할 때마다 `cargo check`를 실행해 오류를 표시하는 방식을 기본으로 쓴다. 실행 결과나 테스트가 필요할 때만 `build`, `run`, `test`를 쓰면 기다리는 시간이 줄어든다.
- **성능 측정과 배포는 release.** dev 빌드는 최적화가 없어 release보다 몇 배에서 수십 배 느릴 수 있다. 실행 시간을 재거나 서버에 배포할 실행 파일을 만들 때는 반드시 `--release`를 붙인다. 알고리즘 문제의 실행 시간을 dev 빌드로 판단하면 결론이 틀린다.
- **프로필 조정.** `Cargo.toml`에 `[profile.release]` 표를 두면 기본값을 바꿀 수 있다. 예를 들어 release에서도 오버플로 검사를 켜려면 `overflow-checks = true`를 적는다. 안전성이 중요한 서비스에서 실제로 쓰는 설정이다.
- **오프라인 빌드.** 네트워크가 없는 빌드 서버에서는 `--offline`과 미리 받아 둔 의존성을 쓴다. 이 플랫폼이 의존성 없는 패키지를 오프라인으로 빌드하는 것도 같은 맥락이다.
- **한계: target의 크기.** 의존성이 많은 프로젝트의 `target`은 수 GB까지 커질 수 있다. 프로필, 옵션 조합마다 결과가 따로 쌓이기 때문이다. 오래된 결과는 `cargo clean`으로 지운다.
- **한계: 패키지 하나의 범위.** 여러 패키지를 한 저장소에서 함께 관리하려면 워크스페이스가 필요하다. 워크스페이스에서는 `Cargo.lock`과 `target`을 모든 패키지가 공유한다. R12에서 다룬다.

## 자기 설명 확인 문제

**Q1.** `Cargo.toml`에 `rand = "0.8.5"`라고 적었다. 석 달 뒤 다른 컴퓨터에서 이 프로젝트를 빌드할 때 같은 `rand` 버전이 쓰인다는 것을 보장하는 파일은 무엇이며, 그 파일이 없으면 어떤 일이 생길 수 있는가?

<details><summary>모범 설명 보기</summary>

보장하는 것은 `Cargo.lock`이다. `Cargo.toml`의 `"0.8.5"`는 0.8.5 이상 0.9.0 미만이면 된다는 요구 조건일 뿐이고, 실제로 고른 정확한 버전과 체크섬은 `Cargo.lock`에 기록된다. 잠금 파일이 있으면 Cargo는 요구 조건을 다시 풀지 않고 기록된 버전을 그대로 쓴다. 잠금 파일이 없으면 빌드할 때 요구 조건을 다시 풀게 되므로, 그 사이에 0.8.6 같은 새 버전이 나왔다면 그것이 선택될 수 있다. 그러면 같은 소스에서 다른 프로그램이 만들어질 수 있다.

</details>

**Q2.** `cargo check`가 `cargo build`보다 빠른 이유를 두 명령이 만드는 산출물의 차이로 설명하라. 그런데도 제출 전에 `build`로 확인해야 하는 이유는 무엇인가?

<details><summary>모범 설명 보기</summary>

`check`는 `rustc`에게 메타데이터(`.rmeta`)만 만들라고 요청하고, 기계어 생성과 링크를 생략한다. 이 두 단계는 컴파일 시간의 큰 부분을 차지하므로 `check`가 빠르다. 실제로 `check` 뒤의 `target/debug/deps`에는 `.rmeta`만 있고 실행 파일이 없다. 그러나 기계어 생성 이후 단계에서만 드러나는 오류(링크 오류)는 `check`로 발견되지 않는다. 또 rustc 1.96에서 확인한 것처럼 `unconditional_panic` 같은 일부 lint 오류도 `check`에서는 보고되지 않고 `build`에서만 보고되었다. 그래서 실제 실행 파일을 만드는 `build`로 최종 확인한다.

</details>

**Q3.** 플랫폼에서 `use rand::Rng;`을 쓰면 컴파일 오류가 나고, 컴파일러는 `cargo add rand`를 제안한다. 이 제안이 플랫폼에서 통하지 않는 이유를 채점 환경의 구성으로 설명하라.

<details><summary>모범 설명 보기</summary>

Cargo로 빌드할 때 `rustc`는 표준 라이브러리 외에는 Cargo가 `--extern`으로 알려 준 크레이트만 외부 크레이트로 인식하고, Cargo는 `Cargo.toml`의 `[dependencies]`에 적힌 것만 알려 준다. 채점기가 만드는 `Cargo.toml`은 의존성이 비어 있고 학습자는 이 파일을 고칠 수 없다. 또 빌드는 `--offline`으로, 컨테이너는 네트워크 없이 실행되므로 crates.io에서 무엇도 내려받을 수 없다. 따라서 `cargo add rand`를 실행할 방법이 없고, 표준 라이브러리만으로 해결해야 한다.

</details>

**Q4.** 같은 `main.rs`를 `cargo run`과 `cargo run --release`로 실행했더니 `cfg!(debug_assertions)`의 출력이 `true`와 `false`로 달랐다. 소스가 같은데 결과가 다른 이유와, 이 사실이 정수 계산 코드에 주는 의미를 설명하라.

<details><summary>모범 설명 보기</summary>

`cfg!`는 컴파일할 때의 설정을 보고 그 자리에 상수를 넣는다. dev 프로필은 `debug-assertions`를 켜고 release 프로필은 끄므로, 두 빌드의 실행 파일에는 서로 다른 상수가 들어간다. 즉 프로필은 같은 프로그램을 빠르게 혹은 느리게 만드는 것이 아니라 실행 파일의 내용을 바꿀 수 있다. 같은 방식으로 `overflow-checks`도 dev에서는 켜지고 release에서는 꺼진다. 그래서 오버플로가 일어나는 정수 계산은 dev에서는 panic으로 중단되고 release에서는 다른 값을 내며 계속 실행된다. 정확성은 dev로 먼저 확인해야 한다.

</details>

**Q5.** `src/main.rs`와 `src/lib.rs`가 모두 있는 패키지는 크레이트를 몇 개 가지는가? 이 상황을 "패키지"와 "크레이트"라는 단어를 정확히 써서 설명하라.

<details><summary>모범 설명 보기</summary>

패키지는 하나이고 크레이트는 두 개다. Cargo는 `src/lib.rs`를 루트로 하는 라이브러리 크레이트와 `src/main.rs`를 루트로 하는 바이너리 크레이트를 찾고, 둘 다 패키지 이름을 크레이트 이름으로 쓴다. `rustc`는 크레이트 단위로 컴파일하므로 라이브러리 크레이트가 먼저 `.rlib`으로 컴파일되고, 바이너리 크레이트가 그것을 가져다 쓰며 실행 파일로 컴파일된다. 패키지는 이 두 크레이트를 `Cargo.toml` 하나로 묶은 빌드 단위다.

</details>

## 관련 실습

- [R01-E01 Cargo 명령과 프로젝트 파일의 역할 구분](exercise:R01-E01): 여러 상황에서 `cargo build`, `run`, `check`, `test` 중 무엇을 써야 하는지, `Cargo.toml`, `Cargo.lock`, `target` 디렉터리가 각각 어떤 일을 하는지 판별하는 개념 문제다. 이 강의의 두 도식(디렉터리 구조와 명령의 흐름)을 보지 않고 다시 그려 본 뒤 푼다. `cargo test`는 [cargo test로 테스트 실행하고 결과 읽기](lesson:R01-L05)에서 자세히 다루지만, 이 문제에서는 "테스트를 컴파일해 실행하는 명령"이라는 역할만 알면 된다.

다음 강의 [소스 코드가 실행 파일이 되기까지](lesson:R01-L03)에서는 Cargo가 호출한 `rustc` 안에서 소스가 어떤 단계를 거쳐 실행 파일이 되는지 본다.

## 참고 자료

- [The Rust Programming Language, 1.3 Hello, Cargo!](https://doc.rust-lang.org/book/ch01-03-hello-cargo.html): `cargo new`, `build`, `run`, `check`의 기본 사용법.
- [The Rust Programming Language, 7.1 Packages and Crates](https://doc.rust-lang.org/book/ch07-01-packages-and-crates.html): 패키지와 크레이트의 정의, `src/main.rs`와 `src/lib.rs` 관례.
- [The Rust Programming Language, 14.1 Customizing Builds with Release Profiles](https://doc.rust-lang.org/book/ch14-01-release-profiles.html): dev와 release 프로필.
- [The Cargo Book, The Manifest Format](https://doc.rust-lang.org/cargo/reference/manifest.html): `Cargo.toml`의 `[package]` 항목들.
- [The Cargo Book, Specifying Dependencies](https://doc.rust-lang.org/cargo/reference/specifying-dependencies.html): 버전 요구 조건의 해석, 경로 의존성.
- [The Cargo Book, Cargo.toml vs Cargo.lock](https://doc.rust-lang.org/cargo/guide/cargo-toml-vs-cargo-lock.html): 두 파일의 역할 차이.
- [The Cargo Book, Profiles](https://doc.rust-lang.org/cargo/reference/profiles.html): 프로필 설정과 기본값.
- [The Cargo Book, Build Cache](https://doc.rust-lang.org/cargo/guide/build-cache.html): `target` 디렉터리의 구조.
- [The Cargo Book, Environment Variables](https://doc.rust-lang.org/cargo/reference/environment-variables.html): Cargo가 컴파일할 때 넘기는 `CARGO_PKG_NAME` 등의 환경 변수.
- [The Cargo Book, cargo check](https://doc.rust-lang.org/cargo/commands/cargo-check.html): `check` 명령의 동작.
- [오류 코드 E0432](https://doc.rust-lang.org/error_codes/E0432.html): 해석되지 않은 `use` 가져오기.

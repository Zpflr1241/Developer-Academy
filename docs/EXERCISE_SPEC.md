# EXERCISE_SPEC: 정규 실습 문제 제작 규격

정규 실습 문제는 Java 150개, Rust 150개, 합계 정확히 300개다. 단원 평가, 종합 평가, 프로젝트, 보충 교재 문항은 여기에 포함하지 않는다.
메타데이터 스키마: `content/schemas/exercise.schema.json`. 채점 동작의 세부는 `docs/TEST_SPEC.md`.

## 1. 수량 배분 (고정)

| 주 유형 (`type`) | 값 | 전체 | Java | Rust |
|---|---|---:|---:|---:|
| 직접 구현 | `implementation` | 120 | 60 | 60 |
| 개념 이해 및 실행 결과 예측 | `concept` | 48 | 24 | 24 |
| 디버깅 및 오류 수정 | `debugging` | 45 | 22 | 23 |
| 자료구조 및 알고리즘 | `algorithm` | 36 | 18 | 18 |
| 코드 리뷰 및 리팩터링 | `review` | 27 | 14 | 13 |
| 직접 테스트 작성 | `testing` | 24 | 12 | 12 |

| 난이도 | 전체 | Java | Rust | 기준 |
|---|---:|---:|---:|---|
| Lv.1 | 60 | 30 | 30 | 한 가지 개념을 주어진 스켈레톤에서 적용 |
| Lv.2 | 90 | 45 | 45 | 두세 개념의 결합, 경계 입력 처리 필요 |
| Lv.3 | 90 | 45 | 45 | 구조를 일부 스스로 설계, 효율 또는 오류 처리 요구 |
| Lv.4 | 45 | 23 | 22 | 스켈레톤 없이 설계, 여러 구성 요소의 상호작용 |
| Lv.5 | 15 | 7 | 8 | 열린 설계, 성능·동시성·견고성 요구가 결합 |

단원별 배분은 `content/curriculum/<track>/units.yaml`의 `allocation`이 원본이다. 문제마다 주 유형은 하나만 지정하고 보조 분류는 `tags`에 자유롭게 넣는다.

## 2. 유형별 기본 채점 방식

| 주 유형 | 권장 `grading.mode` | 시작 코드 (`starter.state`) |
|---|---|---|
| implementation | `unit_test` 또는 `stdio` | Lv.1~2: `incomplete`(스켈레톤), Lv.3+: `none` 또는 최소 시그니처 |
| concept | `quiz` | 없음 |
| debugging | `unit_test` 또는 `stdio` | `buggy`(논리·런타임 결함) 또는 `compile_error`(의도적 컴파일 오류) |
| algorithm | `stdio`(대규모 입력 포함) 또는 `unit_test` | Lv.3+는 `none` |
| review | `unit_test` + `static_checks` + `rubric` | `passing`(동작은 하나 개선 대상) |
| testing | `test_quality` | 테스트 스켈레톤(`incomplete`) |

채점 방식은 문제에 맞게 고른다. 모든 문제를 한 가지 방식으로 통일하지 않는다.
`rubric` 단독 방식은 자동 판정이 불가능한 설계 서술형 과제에만 쓴다.

## 3. 문제 디렉터리 구조

```
content/units/<track>/<UNIT>/exercises/<ID>/
  exercise.yaml        메타데이터
  statement.md         문제 명세
  hints/1.md 2.md 3.md 점진적 힌트 3개
  explanation.md       상세 해설 (모범 답안의 설계 근거, 복잡도, 대안)
  wrong-answers.md     대표 오답과 그것이 틀린 이유 (mutants와 대응)
  starter/             시작 코드 (state가 none이면 없음)
  solution/            모범 답안 (starter와 같은 상대 경로)
  tests/public/        공개 테스트 (학습 화면에 내용 표시)
  tests/hidden/        평가 테스트 (통과 여부만 표시)
  mutants/M1/ ...      대표 오답·변이 구현 (solution과 같은 상대 경로)
  reference/           test_quality 전용: 테스트 대상의 올바른 구현
  quiz.yaml            quiz 전용: 문항과 정답
```

### 3.1 `exercise.yaml` 예

```yaml
id: J04-E03
title: 배열 뒤집기와 회전의 결함 수정      # 계획(exercise-plan.yaml)과 동일
language: java
unit: J04
type: debugging
tags: [array, off-by-one, aliasing]
level: 1
estimated_minutes: 25
objectives:
  - 실패한 테스트의 기대값과 실제값에서 인덱스 경계 오류를 찾아낸다
prerequisites: [J04-L01, J04-L02]
related_lessons: [J04-L02]
grading:
  mode: unit_test
environment:
  runtime: java17
files:
  editable: [ArrayOps.java]
starter:
  state: buggy
tests:
  public: tests/public
  hidden: tests/hidden
mutants:
  - {id: M1, path: mutants/M1, description: "reverse가 새 배열 대신 원본을 뒤집어 반환한다"}
  - {id: M2, path: mutants/M2, description: "rotate가 k >= length인 경우를 처리하지 않는다"}
version: 1.0.0
status: published
```

- `files.editable`: 학습자가 편집하고 제출하는 파일. 제출 시 이 목록의 파일만 받는다.
- `files.readonly`: 학습자에게 보여 주지만 제출 시 원본으로 고정되는 파일(제공 클래스 등). `starter/`에 둔다.
- `environment.runtime`: `java17` | `rust1.96` | `none`(quiz).
- `environment.limits`: 기본값(컴파일 60초·Rust 120초, 실행 10초, 메모리 512MB·Rust 1024MB)을 바꿔야 할 때만 지정한다.

### 3.2 `statement.md` 구성

```markdown
## 문제            무엇을 왜 만드는가 (2~5문장의 맥락)
## 요구사항        번호 목록. 테스트가 검사하는 모든 동작을 여기에 명시한다
## 구현할 API      (unit_test) 시그니처와 각 인자·반환·예외 규칙
## 입출력 형식     (stdio) 입력 형식, 출력 형식, 범위
## 예시            입력/출력 또는 호출/결과 예 2개 이상
## 제약 조건       입력 범위, 사용 금지·필수 요소, 성능 요구
## 채점 방식       공개/평가 테스트가 무엇을 확인하는지 한두 문장
```

- 명세에 없는 동작을 테스트가 요구해서는 안 된다. null, 빈 입력, 음수, 범위 초과를 테스트한다면 그 처리 방식이 요구사항에 적혀 있어야 한다.
- 배우지 않은 문법이나 라이브러리를 요구하지 않는다. 해당 단원 이전 내용과 그 단원 강의만으로 풀 수 있어야 한다. 불가피하게 앞선 문법이 필요하면 시작 코드에 미리 작성해 두고 설명에서 그 사실을 밝힌다.
- 숫자, 변수명, 이야기 배경만 바꾼 사실상의 중복 문제를 만들지 않는다. 같은 단원 안에서 각 문제는 서로 다른 핵심 판단을 요구해야 한다.

### 3.3 힌트 (`hints/1.md`, `2.md`, `3.md`)

1. 방향: 어떤 개념을 떠올려야 하는지, 문제를 어떻게 쪼갤지 (코드 없음)
2. 접근: 핵심 아이디어나 놓치기 쉬운 경계 조건 (의사코드 수준까지)
3. 구조: 구현 골격 수준의 구체적 안내 (완성 코드 전체는 금지)

힌트는 순서대로만 열리며 열람 기록이 남아 "힌트 없는 독립 해결" 숙달도에 반영된다.

### 3.4 해설과 오답

- `explanation.md`: `## 접근`, `## 모범 답안 해설`, `## 복잡도와 대안`, `## 배운 점` 구성. 모범 답안 코드는 플랫폼이 `solution/`에서 읽어 함께 보여 주므로 전체를 복사하지 않고 핵심 부분만 인용한다.
- `wrong-answers.md`: 대표 오답 2개 이상. 각 오답마다 "어떤 코드인가 → 어떤 테스트에서 드러나는가 → 왜 틀렸는가 → 어떻게 고치는가". `mutants/`의 각 항목과 대응시킨다.
- 해설과 모범 답안은 문제를 통과했거나 학습자가 명시적으로 열람을 선택한 뒤에만 표시된다.

## 4. 채점 방식별 파일 규약

### 4.1 `unit_test`

**Java** (기본 패키지, JUnit Jupiter)

```
starter/ArrayOps.java            solution/ArrayOps.java
tests/public/ArrayOpsPublicTest.java
tests/hidden/ArrayOpsHiddenTest.java
mutants/M1/ArrayOps.java
```

- 테스트 클래스 이름은 `<대상>PublicTest`, `<대상>HiddenTest`. 공개와 평가 테스트의 클래스 이름이 겹치면 안 된다.
- 모든 테스트 메서드에 한국어 `@DisplayName`을 붙인다. 결과 화면에 이 이름이 표시된다.
- `import org.junit.jupiter.api.*;`와 `static org.junit.jupiter.api.Assertions.*`만 사용한다(추가 라이브러리 없음).
- 테스트당 기본 제한 시간은 채점기가 부여한다(기본 10초). 성능 요구가 있으면 `assertTimeoutPreemptively`로 명세에 적힌 시간을 직접 검사한다.

**Rust** (라이브러리 크레이트 `exercise`, 에디션 2024, 외부 의존성 없음)

```
starter/src/lib.rs               solution/src/lib.rs
tests/public/basic.rs            → 채점 시 tests/public_basic.rs
tests/hidden/edge.rs             → 채점 시 tests/hidden_edge.rs
mutants/M1/src/lib.rs
```

- 테스트는 통합 테스트로 작성하고 `use exercise::함수이름;`으로 학습자 코드를 가져온다. `Cargo.toml`은 채점기가 생성한다(패키지 이름 `exercise`).
- 테스트 함수 이름은 무엇을 검사하는지 드러나는 영어 snake_case로 쓰고, 함수 바로 위 `/// 한국어 설명` 문서 주석 한 줄을 붙인다. 결과 화면에 이 설명이 표시된다.
- 학습자가 제출하는 `src/lib.rs` 안에 `#[cfg(test)]` 테스트를 넣지 않는다.

### 4.2 `stdio`

```
starter/Main.java  (Java: public class Main)      starter/src/main.rs  (Rust)
tests/public/01-basic.in      tests/public/01-basic.out
tests/hidden/01-empty.in      tests/hidden/01-empty.out
```

- 테스트 케이스 이름은 `NN-설명`(영어 kebab-case). `.in`과 `.out`이 짝을 이룬다.
- 비교: 기본 `lines`(줄 끝 공백과 끝의 빈 줄을 무시하고 줄 단위 일치). 공백 구분 토큰만 비교하려면 `grading.compare: tokens`.
- 대규모 입력 케이스는 생성 스크립트 대신 결과 파일을 직접 커밋한다(한 파일 2MB 이하). 대규모 케이스는 평가 테스트에 두고 문제의 제약 조건에 입력 크기와 제한 시간을 적는다.
- Java 입력은 `BufferedReader` 또는 `Scanner`를 쓴다. 대규모 입력 문제는 시작 코드나 힌트에서 `BufferedReader` 사용을 안내한다.
- Java 진입점은 기본 패키지의 `Main.java`다. 패키지를 다루는 문제는 진입점을 패키지 디렉터리에 둘 수 있다(`app/Main.java`). 이때 채점기는 디렉터리 경로를 패키지로 본 정규화된 이름으로 실행한다(`java -cp out/main app.Main`). 모든 소스 파일은 `javac -d`에 함께 전달되므로 패키지 선언이 디렉터리와 달라도 컴파일은 되지만, 진입점의 선언이 다르면 실제 `java` 명령과 같이 클래스를 찾지 못해 실행에 실패한다. 진입점이 아닌 클래스의 패키지 선언까지 강제하려면 `static_checks`의 `require_regex`를 쓴다.

### 4.3 `test_quality` (직접 테스트 작성)

학습자가 테스트를 작성한다. 채점기는 (1) 학습자의 테스트가 올바른 구현(`reference/`)에서 모두 통과하는지, (2) 각 변이 구현(`mutants/`)에서 하나 이상 실패하는지(검출) 확인한다. 점수는 검출한 변이 비율이다.

```
Java:  starter/SortedArraysTest.java      (학습자 편집, 예시 테스트 1개 포함)
       solution/SortedArraysTest.java     (모든 변이를 검출하는 모범 테스트)
       reference/SortedArrays.java        (올바른 구현, 학습 화면 비노출)
       mutants/M1/SortedArrays.java ...   (결함 구현 3개 이상, 각기 다른 결함)
Rust:  starter/tests/learner.rs           solution/tests/learner.rs
       reference/src/lib.rs               mutants/M1/src/lib.rs ...
```

- 변이는 명세의 서로 다른 요구사항을 하나씩 위반해야 한다(경계값, 중복 처리, 빈 입력, 원본 변경 등). 명세가 정하지 않은 동작만 다른 구현은 변이로 쓸 수 없다.
- 모든 변이는 `reference`와 같은 공개 시그니처를 가져 학습자 테스트와 함께 컴파일되어야 한다.
- 테스트 프레임워크를 아직 정식으로 배우지 않은 단원에서는 문제 설명에 필요한 단언 API 사용법을 요약하고 시작 코드에 완성된 예시 테스트 하나를 넣는다.

### 4.4 `quiz` (정답이 정해진 개념 평가)

`quiz.yaml`(스키마: `quiz.schema.json`)에 3~6문항. 통과 기준은 `grading.pass_score: 80`으로 통일한다(5문항 중 4문항). 실행 결과 예측은 `text` 유형으로 실제 출력을 그대로 답하게 한다. 문항에 실린 코드는 제작자가 실제로 실행해 출력을 확인해야 한다. `starter/`, `solution/`, `tests/`는 두지 않으며 `explanation.md`가 모범 답안 해설을 겸한다. `wrong-answers.md`에는 대표 오개념을 정리한다.

### 4.5 `static_checks`와 `rubric`

```yaml
grading:
  mode: unit_test
  static_checks:
    - {id: clone-budget, type: max_count, pattern: "\\.clone\\(\\)", max: 1,
       description: "clone 호출은 1회 이하여야 한다"}
    - {id: uses-builder, type: require_regex, pattern: "StringBuilder",
       description: "StringBuilder를 사용한다"}
  rubric:
    - {id: naming, description: "메서드와 변수 이름이 역할을 드러낸다"}
```

- `static_checks`는 주석을 제거한 편집 대상 파일에 정규식을 적용한다. 종류: `forbid_regex`, `require_regex`, `max_count`. 하나라도 실패하면 통과하지 못한다. 요구사항에 같은 제약을 명시해야 한다.
- `rubric`은 자동 판정하지 않는다. 제출 후 학습자가 모범 답안과 비교하며 스스로 점검하는 체크리스트로 표시된다.

## 5. 시작 코드 상태와 검증

| `starter.state` | 의미 | 검증기가 확인하는 것 |
|---|---|---|
| `incomplete` | 컴파일되지만 미완성 | 컴파일 성공, 채점 결과가 통과가 아님 |
| `buggy` | 컴파일되지만 결함 포함 | 컴파일 성공, 채점 결과가 통과가 아님 |
| `compile_error` | 의도적으로 컴파일되지 않음 | 컴파일 실패, 출력에 `expected_errors`가 모두 포함 |
| `passing` | 동작은 하지만 개선 대상 | 컴파일 성공, 테스트 또는 정적 검사 중 하나 이상 실패 |
| `none` | 시작 코드 없음 | 없음 |

- `incomplete` 스켈레톤의 미구현 부분은 Java `throw new UnsupportedOperationException("구현하세요");`, Rust `todo!("구현하세요")`로 둔다. 표준 입출력 문제처럼 예외를 던질 수 없는 자리는 한국어 주석 `// 구현할 부분: ...`으로 표시한다. 영문 `TODO` 표식은 자리 표시자 검사에 걸리므로 쓰지 않는다.
- 시작 코드의 미완성 상태를 모범 답안의 빌드 성공 기준과 혼동하지 않는다. 모범 답안은 모든 테스트와 정적 검사를 통과해야 한다.

## 6. 문제 단위 완료 기준

`python -m devacademy.runner.cli verify <문제 디렉터리>`가 다음을 모두 확인해야 한다.

1. `exercise.yaml` 스키마 통과, 필수 파일 존재, 힌트 3개
2. 모범 답안: 컴파일 성공, 공개·평가 테스트 전부 통과, 정적 검사 통과
3. 시작 코드: 5절의 상태별 조건 충족
4. 변이: 각 변이가 컴파일되고 전체 테스트에서 하나 이상 실패 (`test_quality`는 모범 테스트가 모든 변이를 검출)
5. quiz: 모든 문항의 정답이 선택지에 존재하고 정답 제출 시 만점

그 뒤 독립 검증 에이전트가 `AGENTS.md`의 체크리스트로 명세·테스트·해설의 일치와 교육 품질을 검토한다. 제작자의 자체 평가만으로 완료 처리하지 않는다.

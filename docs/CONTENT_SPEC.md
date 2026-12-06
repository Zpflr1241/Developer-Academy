# CONTENT_SPEC: 교육 콘텐츠 구조와 이론 교재 제작 규격

교육 콘텐츠는 웹 프레임워크와 독립된 파일 구조(`content/`)로 관리하며, 모든 메타데이터는 `content/schemas/*.schema.json`으로 검증한다.
검증 명령: `python scripts/validate_content.py` (스키마, ID, 선수 관계, 링크, 필수 파일, 수량 검사).

## 1. 디렉터리 구조

```
content/
  schemas/                        JSON Schema (draft 2020-12)
  curriculum/
    program.yaml                  수량 목표, 26주 일정, 프로젝트·평가·보충 교재 계획
    java/units.yaml               Java 24개 단원 계획 (선수 관계, 유형·난이도 배분, 강의 목록)
    java/exercise-plan.yaml       Java 정규 실습 150문제 제작 계획
    rust/units.yaml, rust/exercise-plan.yaml
  units/<track>/<UNIT>/           제작이 끝난 단원 (예: content/units/java/J04/)
    unit.yaml                     단원 매니페스트
    lessons/<LESSON>/lesson.md    세부 이론 강의 (YAML front matter + Markdown 본문)
    lessons/<LESSON>/examples/<EXAMPLE>/   검증 대상 코드 예제
    exercises/<EXERCISE>/         정규 실습 문제 (docs/EXERCISE_SPEC.md)
    assessments/<UNIT>-PRE.yaml   단원 사전 진단
    assessments/<UNIT>-POST.yaml  단원 학습 후 평가
  assessments/                    전체 진단, 중간·최종 종합 평가 (예: DIAG-JAVA.yaml)
```

학습자의 제출 코드, 진행 기록, 메모, 오답 기록은 `data/`(SQLite, git 추적 제외)에만 저장한다. `content/` 아래에는 학습자 데이터를 쓰지 않는다.

## 2. ID 규칙

| 대상 | 형식 | 예 |
|---|---|---|
| 단원 | `J##`, `R##` | `J04`, `R04` |
| 강의 | `<단원>-L##` | `J04-L02` |
| 예제 | `<강의>-X##` | `J04-L02-X01` |
| 정규 실습 문제 | `<단원>-E##` | `J04-E03` |
| 단원 평가 | `<단원>-PRE`, `<단원>-POST` | `R04-POST` |
| 평가 문항 | `<평가 ID>-Q##` | `J04-PRE-Q01` |
| 종합 평가 | `DIAG-JAVA`, `DIAG-RUST`, `J-MID1..4`, `J-FINAL`, `R-...` | |
| 프로젝트 | `J-P01..06`, `R-P01..06` | |
| 보충 교재 | `S-<분류>##` | `S-MATH03` |

- 모든 ID는 전역에서 유일하다. 번호는 01부터 빈틈없이 매긴다.
- 선수 학습(`prerequisites`)은 존재하는 ID만 가리켜야 하며 전체 관계는 방향성 비순환 그래프여야 한다. 검증기가 미존재 ID와 순환을 검출한다.
- 한 단원의 강의·문제는 같은 단원의 앞선 항목 또는 선수 단원의 항목만 선수 학습으로 가질 수 있다.

## 3. 단원 매니페스트 `unit.yaml`

스키마: `content/schemas/unit.schema.json`. `title`, `summary`, `objectives`는 `content/curriculum/<track>/units.yaml`의 해당 단원 계획과 일치해야 한다(계획이 원본).

```yaml
id: J04
track: java
title: 배열, 문자열, 메모리 구조
summary: ...
objectives: [...]
lessons: [J04-L01, J04-L02, ...]        # 학습 순서
exercises: [J04-E01, J04-E02, ...]      # 권장 풀이 순서
assessments: {pre: J04-PRE, post: J04-POST}
version: 1.0.0
status: published
```

## 4. 세부 이론 강의 `lesson.md`

### 4.1 front matter (스키마: `lesson.schema.json`)

```yaml
---
id: J04-L02
unit: J04
title: "참조와 메모리 구조: 별칭과 복사"
order: 2
summary: 한두 문장 요약 (검색 결과와 목록에 표시)
objectives:
  - 관찰 가능한 행동 동사로 쓴 학습 목표 (설명한다, 예측한다, 수정한다 ...)
prerequisites: [J04-L01]
estimated_minutes: 45
related_exercises: [J04-E01, J04-E03]
examples: [J04-L02-X01, J04-L02-X02, J04-L02-X03]
references:
  - {title: "The Java Language Specification, Chapter 10. Arrays", url: "https://docs.oracle.com/javase/specs/jls/se17/html/jls-10.html"}
version: 1.0.0
status: published
---
```

### 4.2 본문 필수 구성 (H2 제목은 아래 문자열과 정확히 일치)

| 순서 | H2 제목 | 내용 |
|---|---|---|
| 1 | `## 학습 목표` | front matter의 objectives를 학습자 관점 문장으로 |
| 2 | `## 선수 지식` | 필요한 선행 개념과 해당 강의 링크 |
| 3 | `## 개념과 배경` | 개념의 정의, 등장 배경과 존재 이유 |
| 4 | `## 문법과 사용법` | 문법, 사용 방법, 설명용 코드 |
| 5 | `## 동작 원리` | 컴파일러, 런타임, 메모리 관점의 동작. 도식 포함 |
| 6 | `## 실행 예제` | 실행 가능한 정상 코드와 실행 결과 분석 (`runnable` 예제) |
| 7 | `## 오류 예제` | 의도적으로 오류를 포함한 코드와 메시지 분석 (`compile_error` 또는 `runtime_error` 예제) |
| 8 | `## 흔한 오해와 실패 원인` | 대표 오개념과 그것이 틀린 이유 |
| 9 | `## 실무 적용과 한계` | 실무 적용 사례, 한계 및 주의사항 |
| 10 | `## 자기 설명 확인 문제` | 답을 스스로 말로 설명해 보는 질문 3~5개와 모범 설명 |
| 11 | `## 관련 실습` | 관련 정규 실습 문제 링크와 풀이 순서 안내 |
| 12 | `## 참고 자료` | 공식 문서 및 추가 학습 자료 |

필수 조건:

- 각 강의는 `runnable` 예제 2개 이상, 오류 예제(`compile_error` 또는 `runtime_error`) 1개 이상을 가진다.
- 메모리 구조, 객체 참조, 알고리즘, 스레드, 소유권, 데이터 흐름을 다루는 강의는 Mermaid 도식을 1개 이상 포함한다(` ```mermaid ` 코드 블록). 수식은 KaTeX(`$...$`, `$$...$$`)를 쓴다.
- 언어 명세가 보장하는 동작과 특정 구현(HotSpot, rustc 현재 버전 등)의 세부사항을 문장에서 명확히 구분해 표기한다. 예: "명세상 보장", "HotSpot 구현 세부사항".
- 자기 설명 확인 문제의 모범 설명은 접어 둔다:

  ```markdown
  **Q1.** `int[] b = a;` 이후 `b[0] = 9;`를 실행하면 `a[0]`은 왜 바뀌는가?

  <details><summary>모범 설명 보기</summary>

  두 변수는 같은 배열 객체를 가리키는 참조를 ...

  </details>
  ```
- 분량 기준은 깊이를 위한 하한일 뿐이다. 본문은 코드 포함 6,000자 이상을 권장하되 불필요한 반복이나 장황한 서론으로 분량을 늘리지 않는다.
- 공식 문서나 기존 교재의 문장을 옮겨 적지 않는다. 설명, 비유, 예제는 독자적으로 작성한다.
- 한국어로 작성한다. 코드 식별자는 해당 언어 관례의 영어, 코드 주석은 한국어를 기본으로 한다.
- 문체: 평서형 "~한다/~이다". 과장된 수식어와 감탄, 이모지를 쓰지 않는다.
- 아직 배우지 않은 문법을 쓸 때는 해당 내용을 다루는 단원을 밝히고 "여기서는 주어진 형태를 그대로 사용한다"고 안내한다.

### 4.3 코드의 세 가지 구분

| 구분 | 작성 방법 | 검증 |
|---|---|---|
| 실행 가능한 예제 | `examples/<ID>/` 디렉터리 + 본문에 `{{example:<ID>}}` 한 줄 | 실제 컴파일·실행 후 기대 출력과 대조 |
| 의도적 오류 예제 | 위와 같되 `kind: compile_error` 또는 `runtime_error` | 기대한 오류가 실제로 발생하는지 확인 |
| 설명용 코드 조각 | 본문에 일반 fenced code block (` ```java `, ` ```rust `) | 검증 대상 아님. 완결된 프로그램처럼 보이게 쓰지 않는다 |

`{{example:<ID>}}` 지시문은 한 줄을 단독으로 차지해야 한다. 플랫폼이 이 자리에 예제의 제목, 소스 파일, 기대 출력(또는 기대 오류)을 펼쳐 넣고 실행 버튼을 붙인다. 따라서 예제 소스를 본문에 다시 복사해 넣지 않는다. 실행 결과에 대한 **분석**은 지시문 바로 아래 문단에 쓴다.

### 4.4 예제 디렉터리 (스키마: `example.schema.json`)

```
lessons/J04-L02/examples/J04-L02-X01/
  example.yaml
  Main.java            # Java: 진입점은 항상 public class Main (기본 패키지)
lessons/R04-L03/examples/R04-L03-X02/
  example.yaml
  main.rs              # Rust: 진입점은 항상 main.rs (실행 시 src/main.rs로 배치)
```

```yaml
# example.yaml
id: J04-L02-X01
title: 배열 대입은 참조를 복사한다
language: java
kind: runnable            # runnable | compile_error | runtime_error
files: [Main.java]
expected:
  stdout: |
    [9, 2, 3]
    true
```

```yaml
id: R04-L03-X02
title: 이동된 String을 다시 사용하면 컴파일되지 않는다
language: rust
kind: compile_error
files: [main.rs]
expected:
  error_contains: ["E0382", "borrow of moved value"]
```

- `runnable`: 종료 코드 0, 표준 출력이 `expected.stdout`과 정규화(줄 끝 공백 제거, 끝의 빈 줄 제거, CRLF→LF) 후 정확히 일치해야 한다. 출력이 실행마다 달라지는 코드(해시코드, 주소, 시간, 스레드 순서)는 예제로 쓰지 않거나 결정적인 부분만 출력한다.
- `compile_error`: 컴파일이 실패하고 컴파일러 출력에 `error_contains`의 모든 문자열이 있어야 한다. Rust는 오류 코드(`E0382`), Java는 javac 영어 메시지의 핵심 구절(`incompatible types`)을 쓴다. 채점기는 javac를 영어 로캘로 실행한다.
- `runtime_error`: 컴파일은 성공하고 실행이 0이 아닌 종료 코드로 끝나며 표준 오류에 `error_contains`의 모든 문자열이 있어야 한다(예: `ArrayIndexOutOfBoundsException`, `panicked at`).
- 예제는 표준 라이브러리만 사용한다(외부 의존성은 해당 단원에서 별도 규격으로 다룬다). Rust 에디션은 2024, Java는 17 기준이다.
- 예제 하나는 한 가지 요점만 보여 준다. 15~40줄을 권장한다.

### 4.5 내부 링크

본문과 문제 설명에서 다른 콘텐츠를 가리킬 때는 다음 형식만 사용한다. 검증기가 대상 ID의 존재를 확인한다.

```markdown
[참조와 별칭](lesson:J04-L02)   [J04-E03 배열 뒤집기](exercise:J04-E03)   [J05 단원](unit:J05)
```

아직 제작되지 않았지만 계획에 있는 ID는 가리킬 수 있다(플랫폼이 "준비 중"으로 표시). 계획에도 없는 ID는 오류다.

## 5. 평가 파일 (스키마: `assessment.schema.json`, 문항은 `quiz.schema.json`)

```yaml
id: J04-PRE
kind: unit_pre            # diagnostic | unit_pre | unit_post | midterm | final
title: J04 사전 진단
description: 이 단원을 시작하기 전에 이미 알고 있는 내용을 확인한다.
track: java
unit: J04
questions:
  - id: J04-PRE-Q01
    unit: J04
    concept: 배열 기본값
    level: 1
    type: single          # single | multi | text
    prompt: |
      다음 코드의 출력은?

      ```java
      int[] a = new int[3];
      System.out.println(a[1]);
      ```
    options:
      - {id: A, text: "0"}
      - {id: B, text: "null"}
      - {id: C, text: "컴파일 오류"}
      - {id: D, text: "쓰레기 값"}
    answer: [A]
    explanation: 배열 원소는 생성 시 타입의 기본값으로 초기화된다. int의 기본값은 0이다.
version: 1.0.0
status: published
```

- `text` 문항은 실행 결과 예측처럼 답이 하나로 정해지는 경우에만 쓴다. `answer`에 허용 답을 모두 나열한다. 비교 전 앞뒤 공백 제거와 연속 공백 축약을 적용한다.
- 오답 선택지는 실제 학습자가 가질 법한 오개념에서 만든다. 명백히 터무니없는 선택지로 채우지 않는다.
- 단원 사전 진단은 5~8문항, 단원 학습 후 평가는 8~12문항으로 하고 서로 문항을 재사용하지 않는다.
- 진단 평가(`diagnostic`)는 `covers`의 각 단원을 2문항 이상으로 측정하고 `thresholds`로 단원별 결과를 "이미 이해 / 복습 필요 / 신규 학습"으로 분류한다.

## 6. 교육과정 계획 파일

- `content/curriculum/<track>/units.yaml` (스키마: `curriculum-units.schema.json`): 단원별 선수 단원, 권장 주차, 문제 수, 유형·난이도 배분(`allocation`), 강의 목록.
- `content/curriculum/<track>/exercise-plan.yaml` (스키마: `exercise-plan.schema.json`): 정규 실습 문제 전체 계획. 단원별로 `allocation.types`, `allocation.levels`와 정확히 같은 수의 유형·난이도를 가져야 한다.
- 제작이 끝난 문제의 `exercise.yaml`은 계획의 `title`, `type`, `level`, `unit`과 일치해야 한다. 바꿔야 하면 계획을 먼저 고친다.

## 7. 금지 사항

- 빈 파일, `TODO`/`TBD`/`FIXME`/"작성 예정" 같은 자리 표시자, 임시 더미 데이터를 완성 콘텐츠에 남기지 않는다.
- 개인정보, 회사 내부 데이터, 자격증명을 포함하지 않는다. 예시 데이터는 가상의 값만 쓴다.
- 외부 자료를 인용할 때는 출처를 `references`에 남기고 장문 복제를 하지 않는다.

# 문제·평가 제작 요약 지침

정규 실습 문제와 단원 평가를 만드는 에이전트가 읽는 요약이다. 원본은 `docs/EXERCISE_SPEC.md`, `docs/TEST_SPEC.md`, `docs/CONTENT_SPEC.md` 5절, `docs/AUTHORING_GUIDE.md`이며 요약과 원본이 다르면 원본이 우선한다.

**읽는 순서**: 이 문서 → 계획에서 맡은 문제(`content/curriculum/<track>/exercise-plan.yaml`)와 단원(`units.yaml`) → 같은 단원 강의(무엇을 가르치는지, 어떤 예제를 보여 주는지). 원본 규격 문서는 여기에 없는 상황을 만났을 때 해당 절만 읽는다. 계획의 ID, 제목, 유형, 난이도는 바꾸지 않는다.

## 1. 문제 디렉터리

```
content/units/<track>/<UNIT>/exercises/<ID>/
  exercise.yaml        메타데이터
  statement.md         문제 명세
  hints/1.md 2.md 3.md 점진적 힌트
  explanation.md       ## 접근 / ## 모범 답안 해설 / ## 복잡도와 대안 / ## 배운 점
  wrong-answers.md     대표 오답 2개 이상, mutants와 대응
  starter/  solution/  tests/public/  tests/hidden/  mutants/M1/ ...
  reference/           test_quality 전용
  quiz.yaml            quiz 전용
```

`exercise.yaml` (필드는 모두 필수, `title`·`type`·`level`·`unit`은 계획과 동일):

```yaml
id: J04-E03
title: 배열 뒤집기와 회전의 결함 수정
language: java
unit: J04
type: debugging
tags: [array, off-by-one]
level: 1
estimated_minutes: 25
objectives: [실패한 테스트의 기대값과 실제값에서 인덱스 경계 오류를 찾아낸다]
prerequisites: [J04-L01, J04-L02]      # 다른 단원의 강의는 여기에
related_lessons: [J04-L02]             # 같은 단원의 강의만
grading: {mode: unit_test}
environment: {runtime: java17}         # java17 | rust1.96 | none(quiz)
files: {editable: [ArrayOps.java]}     # readonly: 제공하되 제출 시 원본으로 고정
starter: {state: buggy}
tests: {public: tests/public, hidden: tests/hidden}
mutants:
  - {id: M1, path: mutants/M1, description: "reverse가 새 배열 대신 원본을 뒤집어 반환한다"}
version: 1.0.0
status: published
```

## 2. 채점 방식별 규약

| 방식 | Java | Rust |
|---|---|---|
| `unit_test` | `starter/X.java`, `solution/X.java`, `tests/public/XPublicTest.java`, `tests/hidden/XHiddenTest.java`. JUnit Jupiter만, 모든 테스트에 한국어 `@DisplayName` | `starter/src/lib.rs`, `solution/src/lib.rs`, `tests/public/basic.rs`, `tests/hidden/edge.rs`. `use exercise::함수;`, 테스트 함수 위에 `/// 한국어 설명` 한 줄, 영어 snake_case 이름. `lib.rs` 안에 테스트를 넣지 않는다 |
| `stdio` | `Main.java`(기본 패키지). `tests/public/01-basic.in`과 `.out` 짝 | `src/main.rs`. 케이스 이름은 `NN-설명`(영어 kebab-case) |
| `test_quality` | `starter/XTest.java`(예시 테스트 1개 포함), `solution/XTest.java`, `reference/X.java`, `mutants/M1/X.java` 3개 이상. `tests: {}` | `starter/tests/learner.rs`, `solution/tests/learner.rs`, `reference/src/lib.rs`, `mutants/M1/src/lib.rs` |
| `quiz` | `quiz.yaml` 3~6문항, `grading: {mode: quiz, pass_score: 80}`, `runtime: none`, `files: {editable: []}`, `starter: {state: none}`, `tests: {}`. `starter/`, `solution/`, `tests/`를 두지 않는다 | 같음 |

- 유형별 권장: implementation·algorithm은 `unit_test` 또는 `stdio`, concept는 `quiz`, debugging은 `buggy` 또는 `compile_error` 시작 코드, review는 `unit_test` + `static_checks` + `rubric`(시작 코드 `passing`), testing은 `test_quality`.
- stdio 비교는 줄 단위(줄 끝 공백과 끝의 빈 줄 무시)가 기본이다. 대규모 입력은 평가 테스트에 두고(파일 2MB 이하) 제약 조건에 크기와 제한 시간을 적는다.
- Rust는 채점 환경이 dev 프로필로 빌드한다(정수 오버플로는 panic, 최적화 없음). 성능 문제의 실행 시간은 Docker에서 잰다.
- 변이는 명세의 서로 다른 요구사항을 하나씩 위반해야 한다. `unit_test`와 `stdio`는 2개 이상.

시작 코드 상태:

| `starter.state` | 조건 |
|---|---|
| `incomplete` | 컴파일되고 불합격. 미구현 자리는 Java `throw new UnsupportedOperationException("구현하세요");`, Rust `todo!("구현하세요")`, 표준 입출력 문제는 주석 `// 구현할 부분: ...` |
| `buggy` | 컴파일되고 불합격 |
| `compile_error` | 컴파일 실패. `starter.expected_errors`에 컴파일러 출력에 나와야 할 문자열 |
| `passing` | 컴파일되고 테스트 또는 정적 검사 중 하나 이상 실패 |
| `none` | `starter/` 없음 |

`static_checks`는 주석을 지운 편집 대상 파일에 정규식을 적용한다(`forbid_regex`, `require_regex`, `max_count`, 검사별 `files` 지정 가능). 요구사항에 같은 제약을 적어야 한다.

## 3. 명세, 힌트, 해설

`statement.md`의 H2: `문제` · `요구사항` · `구현할 API`(unit_test) 또는 `입출력 형식`(stdio) · `예시` · `제약 조건` · `채점 방식`. test_quality는 `문제`·`요구사항`·`채점 방식`, quiz는 `문제`.

- 테스트가 검사하는 모든 동작이 요구사항에 있어야 한다. 빈 입력, 음수, 범위 초과를 테스트한다면 그 처리 방식을 요구사항에 적는다.
- 해당 단원 이전 내용과 그 단원 강의만으로 풀 수 있어야 한다. 앞선 문법이 필요하면 시작 코드에 미리 작성하고 그 사실을 밝힌다.
- 힌트: 1단계 방향(코드 없음), 2단계 접근(의사코드까지), 3단계 구현 골격(완성 코드 금지). **모범 답안의 코드 줄을 힌트에 그대로 옮기지 않는다.** 핵심 판단(어떤 식을 쓸지, 어디서 변환할지)은 학습자에게 남긴다.
- 해설은 모범 답안 전체를 복사하지 않고 핵심 부분만 인용한다. 복잡도와 실행 시간 수치는 실제와 맞아야 한다.
- `wrong-answers.md`는 오답마다 "어떤 코드인가 → 어떤 테스트에서 드러나는가 → 왜 틀렸는가 → 어떻게 고치는가".

## 4. 테스트 설계

1. 명세가 정하지 않은 동작을 테스트하지 않는다.
2. 정상, 경계, 빈 입력, 음수, 중복, 잘못된 입력, 대규모 입력 가운데 문제에 해당하는 것을 다룬다.
3. 같은 동작을 값만 바꿔 반복하지 않는다. 문제당 6~15개가 기준이다.
4. 공개 테스트는 대표 동작, 평가 테스트는 경계와 예외. 평가 테스트가 공개 테스트의 복제여서는 안 된다.
5. 성능 요구는 모범 답안이 제한의 5분의 1 이내, 느린 구현이 5배 이상 걸리게 크기를 정한다.
6. 해시 순서, 주소, 시간, 스레드 스케줄에 기대는 테스트를 만들지 않는다.
7. 단언에는 무엇이 기대되었는지 알 수 있는 메시지나 표시 이름을 붙인다.

## 5. 퀴즈와 단원 평가

```yaml
# quiz.yaml: 문항 ID는 Q1, Q2, ...   평가 파일: <평가 ID>-Q01, ...
questions:
  - id: Q1
    type: single          # single | multi | text
    concept: 배열 기본값
    prompt: |
      다음 코드의 출력은?
    options:
      - {id: A, text: "0"}
      - {id: B, text: "null"}
    answer: [A]
    explanation: 배열 원소는 생성 시 타입의 기본값으로 초기화된다.
```

평가 파일(`assessments/<UNIT>-PRE.yaml`, `-POST.yaml`)은 `id`, `kind`(`unit_pre` | `unit_post`), `title`, `description`, `track`, `unit`, `questions`, `version`, `status`를 가진다. 문항마다 `unit`, `concept`, `level`을 적는다. 사전 진단 5~8문항, 사후 평가 8~12문항.

- 코드가 실린 문항은 직접 실행해 정답을 확인한다.
- `text` 문항은 답이 하나로 정해질 때만 쓰고 허용 답을 모두 나열한다.
- 오답 선택지는 실제 오개념에서 만든다.
- 퀴즈, 사전 진단, 사후 평가 사이에 문항을 다시 쓰지 않는다. 숫자만 바꾼 문항도 재사용이다.

## 6. 명령

`platform/server`에서 실행한다.

```
.venv/Scripts/python.exe -m devacademy.runner.cli verify ../../content/units/<track>/<UNIT>/exercises/<ID>
.venv/Scripts/python.exe -m devacademy.runner.cli grade <문제 디렉터리> --from <구현 디렉터리>
.venv/Scripts/python.exe -m devacademy.runner.cli run <소스 디렉터리> [--stdin "입력"]
.venv/Scripts/python.exe ../../scripts/validate_content.py --unit <UNIT>
```

- 순서: 명세 → 모범 답안 → 테스트 → 변이 → 시작 코드 → `verify` 통과 → 힌트·해설·오답 문서.
- 변이가 검출되지 않으면 테스트에 빠진 경계가 있다는 뜻이다. 명세에 근거해 테스트를 보강한다. 검증을 통과시키려고 테스트를 약하게 만들거나 명세를 흐리지 않는다.
- 해설이나 문항에 인용하는 출력은 `run` 결과를 붙여 넣는다.
- 기본 실행 방식은 Docker다. 반복 중에는 `--runner local-unsafe`를 써도 되지만 최종 확인은 Docker로 한다. `--jobs`는 2 이하.
- 저장소 밖에서 실험할 때는 임시 디렉터리 안에 자신만의 하위 디렉터리를 만들고 그것만 지운다.

## 7. 독립 검증에서 반복해서 나온 결함

| 결함 | 확인 방법 |
|---|---|
| 명세를 어긴 구현이 모든 테스트를 통과 | 변이 목록에 없는 그럴듯한 오답을 하나 더 써서 `grade`로 제출해 본다 |
| 올바른 다른 풀이가 불합격 | 모범 답안과 다른 방식의 풀이를 하나 써서 제출해 본다. 정적 검사가 있으면 강의가 가르친 다른 형태를 모두 넣어 본다 |
| 정적 검사(정규식)가 명세와 다른 것을 금지하거나 형식만 갖춘 코드로 우회됨 | 검사마다 "통과해야 할 풀이"와 "막아야 할 풀이"를 각각 두 개 이상 넣어 본다. 정규식으로 막을 수 없는 것은 루브릭 항목으로 둔다. 요구사항 문장과 검사가 같은 뜻인지 대조한다 |
| 명세의 입력 범위를 벗어난 테스트, 관찰할 수 없는 요구사항 | 테스트 입력을 제약 조건과 대조한다. 요구사항마다 그것을 확인하는 테스트가 있는지 본다 |
| 힌트 3단계가 완성된 식이나 수정 내용을 노출 | 골격, 빈칸, 검산 표로 쓴다 |
| 강의 예제를 합치면 답이 되는 문제 | 같은 단원 강의의 예제와 핵심 판단이 겹치지 않게 한다 |
| 배우지 않은 내용으로 정답이 갈리는 문항 | 문항의 코드가 선수 범위 안인지 대조한다 |
| 선택지 문구나 길이, 정답 위치가 정답을 드러냄 | 정답 선택지만 길거나 자세하지 않게 한다. 정답 위치를 고르게 섞는다 |
| 해설의 수치·줄 번호·출력이 실제와 다름 | 해설에 적은 것은 모두 다시 실행해 확인한다. Rust panic 줄은 `thread 'main' (번호) panicked at` 형태다 |
| 평가 문항이 측정하려는 규칙을 실제로 재지 못함 | 오답 선택지가 각각 어떤 오개념에 대응하는지 적어 본다 |

정적 검증기가 잡는 것: 스키마, 필수 파일, 계획과의 일치, 자리 표시자, 제어 문자, 제작 환경의 경로 흔적, 스레드 번호 없는 panic 인용, 선택지 길이·정답 위치 편향, 퀴즈와 평가 사이의 같은 문항, 힌트에 든 모범 답안 코드 줄. 경고도 읽고 판단한다.

백슬래시로 시작하는 표기(정규식, 유니코드 이스케이프)를 파일에 썼다면 저장된 바이트를 확인한다. 편집 도구가 실제 문자로 바꿔 저장한 사례가 있다(`docs/AUTHORING_GUIDE.md` 5.1절).

## 8. 컨텍스트를 아끼는 작업 방식

요청 한 번마다 지금까지 읽은 내용 전체가 다시 처리된다. 읽은 양과 요청 횟수가 곧 비용이다.

- 형식을 보려고 다른 단원의 문제나 채점기 고정 데이터를 훑지 않는다. 이 문서의 형식으로 충분하다.
- 같은 파일을 두 번 통독하지 않는다. 수정한 뒤에는 해당 줄만 확인한다.
- 서로 독립인 확인은 한 번의 명령에 묶는다(문제 여러 개의 `verify`를 한 번에).
- 명령 출력이 길면 끝부분이나 필요한 줄만 본다.

## 9. 최종 보고

만든 파일 목록(개수), 실행한 검증 명령과 마지막 출력, 통과하지 못한 항목과 원인, 계획과 달라진 점, 스스로 약하다고 보는 부분. 실행하지 않은 검증을 통과했다고 쓰지 않는다. 보고는 짧게 쓴다.

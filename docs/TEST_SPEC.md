# TEST_SPEC: 채점 인터페이스와 테스트 설계 규칙

문제의 채점 방식, 채점기가 돌려주는 결과 형식, 테스트를 설계할 때 지켜야 할 규칙, 콘텐츠와 플랫폼을 검증하는 절차를 정의한다. 문제 디렉터리의 파일 배치는 `docs/EXERCISE_SPEC.md` 4절을 따른다.

## 1. 문제 유형별 채점 인터페이스

구현: `platform/server/devacademy/runner/grading.py`. 모든 채점 방식을 한 가지로 통일하지 않고 문제 성격에 맞게 고른다.

| `grading.mode` | 대응하는 MASTER_SPEC 10장 방식 | 입력 | 판정 |
|---|---|---|---|
| `stdio` | 표준 입출력 비교 | 학습자 프로그램(Java `Main`, Rust `src/main.rs`), `.in`/`.out` 케이스 | 케이스마다 실행해 표준 출력을 기대값과 비교. 기본은 줄 단위 비교(줄 끝 공백·끝의 빈 줄 무시), `compare: tokens`는 공백 구분 토큰 비교 |
| `unit_test` | 메서드·함수 단위 테스트 | 학습자 소스, 공개·평가 테스트(JUnit Jupiter / cargo 통합 테스트) | 테스트별 통과 여부. 점수 = 통과 수 / 전체 수 |
| `unit_test` + `starter.state: compile_error` | 컴파일 성공 및 실패 검사 | 의도적으로 컴파일되지 않는 시작 코드 | 제출물이 컴파일되고 테스트를 통과해야 함. 검증기는 시작 코드가 선언한 오류 코드로 실패하는지도 확인 |
| `test_quality` | 결함이 있는 구현을 대상으로 한 테스트 검증 | 학습자가 쓴 테스트, 올바른 구현(`reference/`), 변이 구현(`mutants/`) | (1) 올바른 구현에서 전부 통과해야 하고 (2) 변이마다 하나 이상 실패해야 검출. 점수 = 검출한 변이 비율 |
| `quiz` | 정답이 정해진 개념 평가 | 문항별 응답 | 단일 선택, 복수 선택(집합 일치), 단답(정규화 후 일치) |
| `rubric`, `grading.rubric` | 객관적 체크리스트 및 수동 평가 루브릭 | 체크리스트 | 자동 판정 없음. 제출 후 학습자가 모범 답안과 비교하며 자가 점검 |
| `grading.static_checks` | (보조) | 주석을 제거한 제출 소스 | 정규식 금지·필수·횟수 상한. 하나라도 어기면 테스트를 통과해도 불합격 |
| `integration` | 통합 테스트 | (계획 단계) 소켓·HTTP·DB를 함께 띄우는 문제 | Milestone 1에서는 미구현. J16 이후 단원 제작 시 구현하며 그때까지 해당 문제는 제작하지 않는다 |

### 1.1 호출 인터페이스

```python
from devacademy.runner.grading import grade, run_program, grade_quiz, check_example

grade(bundle, files, scope="all" | "public", mode=None) -> dict     # 코드 채점
run_program(language, files, stdin="", limits=None, mode=None) -> dict   # 1회 실행
grade_quiz(questions, answers, pass_score=100) -> dict
check_example(language, kind, files, expected, stdin="", mode=None) -> dict
```

- `bundle`은 `Exercise.bundle()`이 만드는 `ExerciseBundle`(채점 방식, 제한, 편집 대상 파일, 테스트, 변이, 정적 검사).
- `files`는 `{상대 경로: 내용}`. 편집 대상(`files.editable`) 경로만 받아들이고 읽기 전용 제공 파일은 원본으로 고정한다. 파일은 40개, 각 256KB 이하.
- `scope="public"`은 공개 테스트만 실행한다(실행 버튼). 정적 검사는 `scope="all"`(제출)에서만 적용한다.
- `mode`는 실행 방식(`docker` | `local-unsafe`). 생략하면 환경 변수 `DEVACADEMY_RUNNER`, 그것도 없으면 `docker`.

### 1.2 채점 결과 형식

```json
{
  "status": "passed | failed | compile_error | timeout | internal_error",
  "score": 0, "passed": 0, "total": 0,
  "compile": {"ok": true, "output": "", "stage": "source | tests | null"},
  "tests": [{"id": "public/CalcPublicTest.addsPositives", "name": "두 양수를 더한다", "group": "public | hidden",
             "status": "passed | failed | error | timeout | skipped", "message": "", "duration_ms": 12,
             "stdin": "", "expected": "", "actual": ""}],
  "static_checks": [{"id": "clone-budget", "description": "...", "passed": true, "detail": "0회 발견 (허용 1회)"}],
  "mutants": [{"id": "M1", "description": "...", "killed": true}],
  "message": "", "scope": "all", "duration_ms": 0, "runner": {"mode": "docker", "image": "devacademy-runner-java:17"}
}
```

- `compile.stage`: `source`는 제출 코드 자체의 컴파일 오류, `tests`는 제출 코드는 컴파일되지만 테스트가 요구하는 시그니처와 맞지 않는 경우다. 두 경우를 구분해 학습자에게 알린다.
- 통과 조건: `score >= grading.pass_score`(기본 100)이고 정적 검사가 모두 통과.
- `internal_error`는 실행 환경의 문제다. 학습자의 실패로 기록하지 않는다.
- API는 응답 전에 평가(`hidden`) 테스트의 이름·메시지·입출력을 가린다(`docs/API.md`의 가림 규칙).

### 1.3 언어별 실행 절차

| 단계 | Java 17 | Rust 1.96 (에디션 2024) |
|---|---|---|
| 제출 코드 컴파일 | `javac -encoding UTF-8 -proc:none -d out/main` (영어 로캘 고정) | `cargo build --offline --message-format=json` |
| 테스트 컴파일 | `javac -cp out/main:junit.jar -d out/test` | `cargo test --no-run --offline` |
| 테스트 실행 | JUnit Platform Console Launcher 6.1.3, XML 보고서 해석. 테스트별 제한 시간을 별도 스레드 방식으로 부여 | 통합 테스트 실행 파일을 `--test-threads=1`로 실행, 기본 출력 해석 |
| 테스트 표시 이름 | `@DisplayName`(한국어 필수) | 테스트 함수 위 `///` 문서 주석(한국어 필수) |
| 프로그램 실행 | `java -Xmx<메모리/2> -XX:+UseSerialGC -cp out/main Main` (진입점이 `app/Main.java`처럼 패키지 디렉터리에 있으면 `app.Main`) | 빌드된 실행 파일 직접 실행 |

Java는 Gradle 대신 `javac`와 JUnit 실행기 jar를 직접 쓴다. 단원 문제 채점은 수 초 안에 끝나야 하고 네트워크 없는 샌드박스에서 의존성 해석이 필요 없어야 하기 때문이다. Gradle은 Spring 단원과 프로젝트의 빌드에 사용한다(`docs/ARCHITECTURE.md`).

### 1.4 자원 제한 (기본값)

| 항목 | Java | Rust | 변경 방법 |
|---|---:|---:|---|
| 컴파일 제한 시간 | 60초 | 120초 | `environment.limits.compile_timeout_s` |
| 실행 제한 시간 (케이스·테스트당) | 10초 | 10초 | `environment.limits.run_timeout_s` |
| 메모리 (tmpfs 포함, 스왑 없음) | 512MB | 1024MB | `environment.limits.memory_mb` |
| CPU | 2 | 2 | 고정 |
| 프로세스·스레드 수 | 256 | 256 | 고정 |
| 실행 출력 (stdout, stderr 각각) | 64KB | 64KB | 고정 (stdio는 기대 출력 크기에 맞춰 자동 확대) |
| 샌드박스 수명 | 600초 | 600초 | 고정 |

## 2. 테스트 설계 규칙

1. **명세 우선**: 테스트가 검사하는 모든 동작은 문제 명세의 요구사항에 적혀 있어야 한다. 명세가 정하지 않은 동작(정의되지 않은 입력에서의 반환값, 출력 형식의 임의 세부)을 테스트하지 않는다.
2. **경계 포함**: 문제에 해당하는 범위에서 정상 입력, 경계값, 빈 입력, 음수, 중복 값, 잘못된 입력, 예외 상황, 대규모 입력을 다룬다. 해당 없는 범주를 억지로 넣지 않는다.
3. **중복 금지**: 같은 동작을 값만 바꿔 여러 번 확인해 개수를 늘리지 않는다. 테스트 하나는 요구사항 하나의 한 측면을 확인한다.
4. **공개와 평가의 역할 분담**: 공개 테스트는 대표 동작으로 요구사항을 이해시키고, 평가 테스트는 경계와 예외를 맡는다. 평가 테스트가 공개 테스트의 복제여서는 안 된다.
5. **변이로 검출력 확인**: `unit_test`와 `stdio` 문제는 대표 오답·변이 구현을 2개 이상 두고 전체 테스트가 각각을 잡아내는지 검증한다. 변이가 검출되지 않으면 테스트에 빠진 경계가 있다는 뜻이므로 명세에 근거해 테스트를 보강한다.
6. **시간 의존 테스트**: 성능 요구는 명세에 입력 크기와 제한 시간을 적고, 모범 답안이 제한의 5분의 1 이내로, 느린 구현이 제한의 5배 이상으로 걸리도록 크기를 정한다. 측정은 실제 채점 환경(Docker)에서 한다.
7. **동시성 테스트**: 고정된 짧은 `sleep`에만 기대지 않는다. 래치, 배리어, 반복 실행, 불변식 검사로 재현 가능하게 만든다.
8. **결정성**: 해시 순서, 주소, 현재 시간, 스레드 스케줄에 따라 결과가 달라지는 테스트를 만들지 않는다.
9. **메시지**: 단언에는 무엇이 기대되었는지 알 수 있는 메시지나 표시 이름을 붙인다. 학습자가 실패 메시지에서 원인을 추적할 수 있어야 한다.

## 3. 코드의 구분과 검증

| 구분 | 위치 | 검증 |
|---|---|---|
| 모범 답안 | `solution/` | 실제 채점 환경에서 컴파일되고 공개·평가 테스트 전부와 정적 검사를 통과 |
| 시작 코드 | `starter/` | `starter.state`가 선언한 상태와 일치: 미완성·결함(컴파일되나 불합격), 의도적 컴파일 오류(선언한 오류 코드로 실패), 개선 대상(컴파일되나 테스트 또는 정적 검사에서 불합격) |
| 변이·대표 오답 | `mutants/` | 컴파일되고 전체 테스트에서 하나 이상 실패 |
| 실행 가능한 예제 | 강의 `examples/` (`kind: runnable`) | 종료 코드 0, 표준 출력이 `expected.stdout`과 일치 |
| 의도적 오류 예제 | 강의 `examples/` (`compile_error`, `runtime_error`) | 선언한 단계에서 실패하고 선언한 문구가 출력에 존재 |
| 설명용 코드 조각 | 강의 본문의 일반 코드 블록 | 자동 검증 대상이 아니다. 독립 검증 에이전트가 정확성을 검토한다 |

시작 코드가 의도적으로 미완성인 것은 `starter.state`로 명시하며 모범 답안의 빌드 성공 기준과 섞지 않는다.

## 4. 검증 절차

| 단계 | 명령 | 확인하는 것 |
|---|---|---|
| 계획 | `python scripts/check_curriculum_plan.py` | 단원별 문제 수, 유형·난이도 분포, 강의·예제 수 범위, 선수 단원 DAG, 일정 |
| 정적 | `python scripts/validate_content.py [--unit U]` | 스키마, ID 중복, 계획과의 일치, 필수 파일, 강의 구성, 내부 링크, 선수 학습 그래프, 자리 표시자, 민감 정보 |
| 실행 | `python -m devacademy.runner.cli unit <U>` | 3절의 표 전체 (Docker 샌드박스) |
| 독립 검토 | `AGENTS.md`의 체크리스트 | 사실 정확성, 명세·테스트·해설의 일치, 대안 정답 수용, 선수 지식, 교육 품질 |
| 채점기 | `pytest tests/test_runner_core.py tests/test_runner_security.py` | 채점 방식별 판정, 샌드박스 격리와 자원 제한 |
| 서버 | `pytest tests/test_api_*.py tests/test_store_*.py` | API 계약, 가림 규칙, 숙달도·추천, 백업·복원 |
| 통합 | `python scripts/integration_test.py` | 실제 서버 프로세스와 실제 콘텐츠로 P0 기능 9개의 전체 흐름 |
| 브라우저 | `npx playwright test` (`platform/web`) | 실제 브라우저에서의 주요 사용자 흐름 |
| 판정 | `python scripts/verify_milestone.py` | 위 전부를 실행해 마일스톤 완료 여부를 기록 |

채점기 고정 데이터(`platform/server/tests/fixtures/`)는 채점 방식 × 언어 조합마다 하나씩 있는 최소 문제다. 채점기 자체의 회귀 테스트용이며 교육 콘텐츠로 집계하지 않는다.

전체 자동 검증 테스트 수의 최종 목표는 2,000~3,000개다. 문제당 공개·평가 테스트 6~15개를 기준으로 하되 개수를 채우기 위한 중복 테스트는 만들지 않는다.

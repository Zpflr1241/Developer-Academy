# ARCHITECTURE: 기술 스택, 저장소 구조, 신뢰 경계

Developer Academy는 한 사람이 자기 PC에서 쓰는 학습 플랫폼이다. 설계의 우선순위는 (1) 교육 콘텐츠가 플랫폼과 독립적으로 오래 유지될 것, (2) 학습자가 작성한 신뢰할 수 없는 코드를 안전하게 실행할 것, (3) 외부 서비스 없이 동작할 것이다.

## 1. 확정된 기술 스택과 버전

버전의 원본은 각 잠금 파일이다. 이 표는 Milestone 1 시점의 값을 옮긴 것이다.

| 영역 | 선택 | 버전 | 원본 |
|---|---|---|---|
| 프런트엔드 프레임워크 | Next.js (App Router) + React | 16.5.0 / 19.3.1 | `platform/web/package.json`, `package-lock.json` |
| 언어 | TypeScript | 6.0.3 | 같음 |
| 스타일 | Tailwind CSS | 4.3.5 | 같음 |
| 코드 편집기 | Monaco Editor (`@monaco-editor/react`) | 0.58.0 (4.7.0) | 같음. 자산은 `public/`으로 복사해 로컬에서 제공 |
| Markdown | react-markdown, remark-gfm, remark-math, rehype-katex, rehype-raw, rehype-sanitize, rehype-highlight | 10.1.0 / 4.0.1 / 6.0.0 / 7.0.1 / 7.0.0 / 6.0.0 / 7.0.2 | 같음 |
| 수식·도식 | KaTeX, Mermaid | 0.19.1 / 12.4.1 | 같음 |
| 프런트엔드 테스트 | Vitest, Playwright | 5.1.2 / 1.65.2 | 같음. E2E는 설치된 Edge·Chrome 사용 |
| 백엔드 | FastAPI + Uvicorn (Python 3.13) | 0.136.0 / 0.55.0 | `platform/server/requirements.txt` |
| 검증 | Pydantic, jsonschema, PyYAML | 2.14.4 / 4.26.0 / 6.0.4 | 같음 |
| 학습자 데이터 | SQLite (Python 표준 라이브러리 `sqlite3`) | 3.45.3 | Python 배포판 내장 |
| 백엔드 테스트 | pytest, httpx | 9.2.0 / 0.29.0 | `platform/server/requirements-dev.txt` |
| Java 실행 환경 | Eclipse Temurin JDK 17 (`eclipse-temurin:17-jdk-jammy`, 다이제스트 고정) | 17.0.x | `platform/runner/images/java/Dockerfile` |
| Java 테스트 | JUnit Platform Console Standalone (Jupiter) | 6.1.3 (SHA-256 고정) | `platform/runner/lib/versions.json` |
| Rust 실행 환경 | Rust (`rust:1.96.0-slim-bookworm`, 다이제스트 고정), 에디션 2024 | 1.96.0 | `platform/runner/images/rust/Dockerfile` |
| 격리 실행 | Docker Engine (Docker Desktop, WSL2 백엔드) | 29.8.0 | 호스트 설치 |

### 권장 스택과 다르게 정한 것

| 권장 | 결정 | 이유 |
|---|---|---|
| Gradle 및 JUnit | 단원 문제 채점은 `javac` + JUnit Console Launcher. Gradle은 Spring 단원(J20~J24)과 프로젝트 빌드에서 도입 | 문제 하나의 채점이 수 초 안에 끝나야 한다. Gradle은 기동 비용이 크고 네트워크 없는 샌드박스에서 의존성 해석을 준비해야 한다. JUnit Jupiter API는 같으므로 학습 내용에는 차이가 없다 |
| Markdown/MDX | MDX 없이 Markdown + 지시문(`{{example:ID}}`) | 콘텐츠를 웹 프레임워크와 독립된 순수 데이터로 유지한다. MDX는 본문에 React 컴포넌트를 끌어들여 콘텐츠가 프런트엔드 구현에 묶인다 |
| Docker Compose | Milestone 1은 호스트 실행(백엔드·프런트엔드) + Docker 샌드박스. Compose 패키징은 후속 마일스톤 | 백엔드를 컨테이너에 넣으면 샌드박스를 띄우기 위해 Docker 소켓을 그 컨테이너에 넘겨야 한다. 신뢰 경계 설계(4.4절)를 구현한 뒤에 제공한다 |
| SQLite ORM | 표준 라이브러리 `sqlite3` 직접 사용 | 테이블 10개 안팎의 단일 사용자 저장소에 ORM은 의존성과 복잡도만 늘린다 |
| 검색 엔진 | 메모리 내 부분 문자열 검색 | 콘텐츠 전체가 수 MB다. 한국어는 형태소 분석 없이 부분 문자열 일치가 조사 변화에 더 견고하다 |

## 2. 저장소 구조

```
MASTER_SPEC.md              원본 제작 명세
CLAUDE.md, AGENTS.md        제작 원칙, 독립 검증 지침
README.md                   설치와 실행
docs/                       세부 명세와 진행 기록
content/                    교육 콘텐츠 (웹 프레임워크와 독립)
  schemas/                    JSON Schema
  curriculum/                 과정 정의, 단원 계획, 300문제 계획
  units/<track>/<UNIT>/       제작된 단원: 강의, 예제, 문제, 단원 평가
  assessments/                진단·종합 평가
platform/
  server/                   Python 패키지 devacademy
    devacademy/content/       콘텐츠 로더, 정적 검증기
    devacademy/runner/        샌드박스, 언어별 도구 호출, 채점, 문제·예제 검증, CLI
    devacademy/store/         SQLite 스키마·마이그레이션, 백업·복원
    devacademy/api/           FastAPI 앱, 라우터, 숙달도·추천·검색, 응답 가림
    tests/                    pytest (채점기, 보안, API, 저장소), fixtures
  web/                      Next.js 앱 (src/, e2e/)
  runner/                   샌드박스 이미지 정의(images/), JUnit jar(lib/, git 제외)
scripts/                    검증·생성·운영 스크립트
progress/                   작업 상태(status.json), 마일스톤 판정(milestone1.json), 검증 증거
data/                       학습자 데이터 (git 제외): learner.db, backups/
```

콘텐츠 ↔ 학습자 데이터 분리: 서버는 `content/`를 읽기만 하고 모든 쓰기는 `data/`에 한다. 두 경로는 환경 변수 `DEVACADEMY_CONTENT_DIR`, `DEVACADEMY_DATA_DIR`로 바꿀 수 있다.

## 3. 구성 요소와 흐름

```mermaid
flowchart LR
  B["브라우저"] -->|"/api/* (같은 출처)"| N["Next.js 서버 :3000"]
  N -->|"rewrites"| A["FastAPI :8000 (127.0.0.1)"]
  A -->|"읽기 전용"| C[("content/ 파일")]
  A -->|"읽기·쓰기"| D[("data/learner.db")]
  A -->|"docker CLI"| R["실행 관리자 (devacademy.runner)"]
  R -->|"작업마다 컨테이너 1개"| S["샌드박스 컨테이너"]
```

- 브라우저는 Next.js 서버에만 접속하고 `/api/*`는 rewrites로 백엔드에 전달된다. 채점 응답이 길 수 있어 프록시 제한 시간을 180초로 둔다.
- 백엔드는 시작할 때 `content/`를 읽어 메모리 색인을 만든다(`ContentRepository`). 제작 중에는 `POST /api/admin/reload-content`로 다시 읽는다.
- 채점 요청은 동기 처리한다(단일 사용자). 동시에 실행되는 샌드박스 작업은 2개로 제한한다.
- HTTP 계약의 원본은 `docs/API.md`다.

### 3.1 콘텐츠 메타데이터 스키마

| 스키마 (`content/schemas/`) | 대상 |
|---|---|
| `program.schema.json` | 과정 정의: 수량 목표, 26주 일정, 프로젝트·평가·보충 교재 계획 |
| `curriculum-units.schema.json` | 트랙별 단원 계획: 선수 단원, 주차, 문제 수, 유형·난이도 배분, 강의 목록 |
| `exercise-plan.schema.json` | 트랙별 문제 제작 계획 (150개씩) |
| `unit.schema.json` | 제작된 단원의 매니페스트 |
| `lesson.schema.json` | 강의 front matter |
| `example.schema.json` | 검증 대상 예제 (정상 실행, 컴파일 오류, 런타임 오류) |
| `exercise.schema.json` | 문제 메타데이터: ID, 제목, 언어, 단원, 목표, 주 유형, 난이도, 예상 시간, 선수 학습, 채점 방식, 관련 이론, 실행 환경, 테스트 경로, 버전 |
| `quiz.schema.json`, `assessment.schema.json` | 퀴즈 문항, 평가 |

필드의 의미와 예는 `docs/CONTENT_SPEC.md`, `docs/EXERCISE_SPEC.md`에 있다.

### 3.2 채점 인터페이스

채점 방식은 `stdio`, `unit_test`, `test_quality`, `quiz`, `rubric`(+ 보조 `static_checks`)이다. 호출 인터페이스, 결과 형식, 언어별 실행 절차, 자원 제한은 `docs/TEST_SPEC.md` 1절에 정의한다. 계층은 다음과 같다.

| 모듈 | 책임 |
|---|---|
| `runner/sandbox.py` | 격리 실행 환경. `DockerSandbox`(기본), `LocalSandbox`(개발용, 격리 없음). 파일 넣기, 명령 실행, 정리 |
| `runner/toolchains.py` | javac, JUnit 실행기, cargo 호출과 출력 해석 |
| `runner/grading.py` | 채점 방식별 절차와 점수, 정적 검사, 퀴즈 채점 |
| `runner/verify.py`, `runner/cli.py` | 문제·예제 단위 검증과 명령행 도구 |

## 4. 코드 실행 보안과 신뢰 경계

학습자가 작성한 코드는 신뢰할 수 없는 코드로 취급한다. 플랫폼이 직접 실행하는 코드는 (a) 학습자 제출물, (b) 저장소의 테스트 코드와 모범 답안이며 둘 다 같은 샌드박스에서만 실행한다.

### 4.1 샌드박스 구성

작업(제출 1회, 실행 1회)마다 컨테이너를 하나 만들고 끝나면 폐기한다. 인자는 `runner/sandbox.py`의 `docker_run_args` 한 곳에서만 정한다.

| 원칙 (MASTER_SPEC 16장) | 구현 |
|---|---|
| 격리된 실행 환경 | 작업마다 새 컨테이너. 이전 작업의 파일이 남지 않는다 |
| CPU, 메모리, 프로세스 수 제한 | `--cpus 2`, `--memory`와 `--memory-swap`(스왑 금지), `--pids-limit 256` |
| 실행 시간 제한 | 컨테이너 안의 `timeout -s KILL`(명령 단위) + 호스트 쪽 제한(여유 15초) + 컨테이너 수명 600초 |
| 외부 네트워크 차단 | `--network none` |
| 호스트 파일 시스템 접근 제한 | 호스트 디렉터리를 마운트하지 않는다. 파일은 tar 스트림으로 표준 입력을 통해 전달. 루트는 `--read-only`, 쓰기는 tmpfs(`/work`, `/tmp`)뿐 |
| 비특권 실행 | `--user 10001:10001`, `--cap-drop ALL`, `--security-opt no-new-privileges` |
| 출력 크기 제한 | 출력은 컨테이너 안의 tmpfs 파일에 쌓고 상한(기본 64KB)까지만 호스트로 보낸다(`limited-run`) |
| 시간 초과·비정상 종료 처리 | 프로세스 그룹 KILL. 호스트 제한을 넘으면 컨테이너를 강제 종료하고 남은 테스트는 실행하지 않은 것으로 보고 |
| 실행 후 임시 파일 정리 | 컨테이너 제거(`--rm`, `docker rm -f`). 호스트에는 임시 파일을 만들지 않는다 |

금지 사항: 특권 컨테이너, 호스트 네임스페이스 공유, 호스트 디렉터리 마운트, capability 추가, 장치 노출, Docker 소켓 전달. `tests/test_runner_security.py`가 인자 수준과 실제 동작 수준(네트워크 차단, 사용자 ID와 capability, 쓰기 거부, 무한 루프, 출력 폭주, 메모리 폭주, 스레드 폭주, 작업 간 잔존 파일, 컨테이너 정리)에서 확인한다.

### 4.2 신뢰 경계

| 구성 요소 | 신뢰 수준 | Docker 제어 | 비고 |
|---|---|---|---|
| 브라우저, Next.js 서버 | 사용자 본인. 코드 실행 권한 없음 | 없음 | Docker 소켓과 `docker` CLI에 접근하지 않는다 |
| FastAPI 백엔드 + 실행 관리자 | 신뢰 (호스트 사용자 권한) | `docker` CLI로 샌드박스를 만들고 지운다 | 제출 파일 경로·크기 검증, 편집 대상 파일만 수용 |
| 샌드박스 컨테이너 | **신뢰하지 않음** | 없음 | Docker 소켓이 없고 네트워크가 없다 |

백엔드가 Docker를 제어하므로 백엔드가 탈취되면 호스트의 Docker 권한이 넘어간다. 완화: 인증 없는 API를 `127.0.0.1`에만 바인딩한다. 로컬 네트워크의 다른 기기에서 쓰려면 사용자가 명시적으로 `--host`를 바꿔야 하며 그 경우 같은 네트워크의 누구나 코드 실행 요청을 보낼 수 있다는 점을 README에 경고한다.

### 4.3 하지 않는 주장

- 컨테이너 격리가 절대적인 보안을 보장한다고 주장하지 않는다. 커널이나 컨테이너 런타임의 취약점을 통한 탈출은 이 구성으로 막을 수 없다. 악의적인 제3자의 코드를 실행하는 용도가 아니라 학습자 본인의 실수(무한 루프, 메모리 폭주, 잘못된 파일 접근)로부터 호스트를 보호하는 수준을 목표로 한다.
- 평가 테스트와 모범 답안은 API 응답에서 가리지만 저장소 파일에 접근할 수 있는 사용자의 열람까지 막을 수 있다고 주장하지 않는다.
- 종합 평가 모드에서도 외부 AI 사용을 기술적으로 완전히 막을 수 있다고 주장하지 않는다.
- `local-unsafe` 실행 방식은 격리가 없다. 콘텐츠 제작자가 자신이 쓴 코드를 빠르게 확인하는 용도이며 기본값이 아니고 마일스톤 판정에 쓸 수 없다.

### 4.4 Docker Compose 배포 시의 경계 (후속 마일스톤)

백엔드를 컨테이너로 배포하려면 실행 관리자를 별도 서비스로 분리한다: `web`(소켓 없음) → `api`(소켓 없음) → `runner`(Docker 소켓 보유, 내부 네트워크에서 공유 토큰으로만 호출 가능, 고정된 이미지와 고정된 인자로만 컨테이너 생성). 소켓을 가진 서비스의 공격 면을 "채점 작업 제출" 하나로 줄이는 구성이다. Milestone 1에서는 구현하지 않았다.

## 5. 학습자 데이터

`data/learner.db`(SQLite) 하나에 저장한다. 스키마 버전은 `meta` 테이블에 기록하고 `store/migrations.py`의 버전별 함수로 올린다.

| 테이블 | 내용 |
|---|---|
| `drafts` | 문제별 편집 중인 코드 |
| `submissions` | 제출 코드 또는 퀴즈 응답, 가림 규칙이 적용된 채점 결과, 점수, 제출 시점의 힌트 사용 수 |
| `hint_views`, `solution_views` | 힌트 단계별 열람 시각, 해설 열람 시각과 통과 전 여부 |
| `lesson_progress` | 강의 완료 여부와 시각, 마지막 열람 시각 |
| `assessment_attempts` | 평가 응답과 결과 |
| `rubric_checks`, `notes` | 자가 점검 체크, 개인 메모 |
| `activity_log` | 최근 활동 |
| `meta` | 스키마 버전 등 |

숙달도는 저장하지 않고 조회 시 계산한다(실습 40 / 단원 평가 25 / 독립 해결 20 / 누적 복습 15, 미측정 항목은 가중치 재조정. `docs/API.md`).

백업은 모든 테이블의 행을 담은 JSON 문서 하나다(`format`, `schema_version`, `checksum`, `data`). 복원은 형식·스키마 버전·체크섬을 검증한 뒤 단일 트랜잭션으로 전체를 대체하며, 대체 전에 현재 데이터를 `data/backups/pre-restore-*.json`으로 자동 저장한다. 화면(설정)과 CLI(`scripts/backup.py`) 양쪽에서 쓸 수 있다.

## 6. 의존성 라이선스

| 구성 요소 | 라이선스 |
|---|---|
| Next.js, React, Tailwind CSS, Monaco Editor, @monaco-editor/react, react-markdown, remark·rehype 플러그인, KaTeX, Mermaid, Vitest, ESLint | MIT |
| TypeScript, Playwright | Apache-2.0 |
| FastAPI, Pydantic, PyYAML, jsonschema, pytest | MIT |
| Starlette, Uvicorn, httpx | BSD-3-Clause |
| Python, SQLite | PSF License, 퍼블릭 도메인 |
| JUnit (Platform, Jupiter) | EPL-2.0 |
| Eclipse Temurin JDK | GPL-2.0 with Classpath Exception |
| Rust 툴체인과 표준 라이브러리 | MIT 또는 Apache-2.0 |
| Docker Engine / Docker Desktop | Apache-2.0 / Docker 구독 약관(개인 사용 무료) |

모두 개인 학습용 로컬 사용에 제약이 없다. 플랫폼은 이 의존성들을 재배포하지 않고 설치 시 각 저장소에서 받는다. 교육 콘텐츠의 설명과 예제는 독자적으로 작성했으며 외부 자료는 강의의 `references`에 링크로만 남긴다. 유료 서비스와 외부 AI API는 사용하지 않는다.

## 7. 주요 결정 기록

| 결정 | 근거 |
|---|---|
| 콘텐츠는 파일, 학습 기록은 DB | 콘텐츠는 git으로 버전 관리하고 검증 스크립트로 검사한다. 학습 기록은 백업·복원 단위가 명확해야 한다 |
| 계획(YAML)을 원본으로 두고 문서는 생성 | 300문제의 수량·분포를 기계로 검증하고 `docs/CURRICULUM.md`를 항상 일치시킨다 |
| 예제를 본문에 복사하지 않고 지시문으로 참조 | 본문에 보이는 코드와 검증되는 코드가 같은 파일임을 구조적으로 보장한다 |
| 샌드박스에 호스트 디렉터리를 마운트하지 않음 | Windows 경로 변환 문제와 호스트 파일 노출 위험을 함께 없앤다 |
| 작업마다 컨테이너 생성 | 약 1초의 비용으로 작업 간 완전한 격리를 얻는다. 풀링은 필요해지면 도입한다 |
| 평가 테스트 가림은 API 계층에서 | 채점기는 검증 도구이기도 해서 전체 결과가 필요하다 |
| Rust 테스트 결과는 libtest 기본 출력 해석 | JSON 출력은 nightly 전용이다. `--list`로 테스트 목록을 먼저 얻어 누락된 결과를 시간 초과·비정상 종료로 구분한다 |

## 8. 예상 병목과 대응

| 병목·위험 | 대응 |
|---|---|
| 채점 지연(컨테이너 시작 약 1초, Rust 컴파일 수 초, 테스트 품질 문제는 변이 수만큼 반복) | 디버그 정보 생략, 변이별 빌드 디렉터리 분리. 더 필요하면 컨테이너 풀과 변이 일괄 빌드 |
| 외부 크레이트·라이브러리가 필요한 후반 단원(R13, R16~R20, J19~J24) | 단원 제작 시 의존성 버전을 고정해 샌드박스 이미지에 미리 넣는다(`cargo vendor`, 오프라인 Maven 저장소). 준비 전에는 해당 문제를 "채점 가능"으로 표시하지 않는다 |
| 성능·동시성 기준 채점의 흔들림 | 제한의 5배 여유 규칙, 절대 시간 대신 상대 비교, 반복 실행으로 안정성 확인 |
| 콘텐츠 대량 제작 시 품질 편차 | 정적 검증 → 실행 검증 → 독립 검증 에이전트의 3단계. 제작 에이전트의 보고는 증거로 쓰지 않는다 |
| Docker Desktop 미실행 | `/api/health`와 대시보드가 실행 환경 상태를 표시한다. 채점 요청은 503으로 거부하고 격리 없는 실행으로 자동 전환하지 않는다 |
| Windows 줄바꿈·인코딩 | `.gitattributes`로 LF 고정, `scripts/normalize_line_endings.py`, javac·JVM 인코딩과 로캘 고정 |

# Developer Academy

Java와 Rust를 26주 동안 혼자 공부할 수 있게 만든 교육과정과, 그 교육과정을 내 PC에서 공부하는 웹 학습 플랫폼이다. 대상은 특성화고 졸업을 앞둔 학습자이고, 외부 AI 서비스 없이 공부하는 것을 전제로 한다.

학습자는 브라우저에서 강의를 읽고 편집기에서 문제를 푼다. 제출한 코드는 Docker 컨테이너 안에서 컴파일·실행·채점하고, 진도와 숙달도는 PC에 저장한다.

## 저장소에 있는 것

- **교육과정과 콘텐츠** (`content/`): 강의, 실행 예제, 실습 문제, 평가를 YAML과 Markdown 파일로 쓴다. 플랫폼 코드와 분리되어 있고 JSON Schema로 형식을 검사한다.
- **웹 학습 플랫폼** (`platform/`): Next.js 웹 앱, FastAPI 서버, Docker 샌드박스 채점기.
- **검증 스크립트** (`scripts/`): 문제 수와 분포, 콘텐츠 형식, 모범 답안과 테스트, 플랫폼 동작을 실제로 실행해 확인한다.
- **명세와 진행 기록** (`docs/`, `progress/`): 제작 규격, 품질 기준, 판정 결과와 검증 증거.

전체 계획은 Java 24개 단원, Rust 20개 단원, 정규 실습 문제 300개(언어별 150개), 프로젝트 12개다. 단원 목록과 26주 일정은 `docs/CURRICULUM.md`에 있다.

## 현재 상태

아직 제작 중이다. 계획은 모두 확정했지만 콘텐츠는 일부 단원만 만들었다.

| 항목 | 계획 | 제작·검증 완료 |
|---|---|---|
| 단원 | Java 24, Rust 20 | 8개: Java J01~J04, Rust R01~R04 |
| 정규 실습 문제 | 300 (Java 150, Rust 150) | 54 (Java 25, Rust 29) |
| 세부 강의 | Java 110, Rust 95 | 38 (Java 19, Rust 19) |
| 평가 | 진단, 단원 사전·사후, 중간·최종 | 진단 2종(Java, Rust), 단원 사전·사후 16종 |
| 프로젝트 | 12 | 규격만 있음 |
| 보충 교재 | 11종 | 계획만 있음 |

- 완료한 단원은 J01(JDK와 실행 과정), J02(변수와 연산자), J03(제어 흐름), J04(배열과 문자열), R01(Cargo와 컴파일 과정), R02(변수와 함수), R03(제어문과 패턴 매칭), R04(소유권)다. 각 단원은 정적 검증, Docker 실행 검증, 독립 검증을 거쳐 `scripts/verify_units.py`의 판정을 통과했다.
- 나머지 단원(J05~J24, R05~R20)은 계획만 있다. 화면에는 "준비 중"으로 나온다.
- 플랫폼은 필수 기능(P0)을 구현했다. Milestone 1(수직 슬라이스) 판정에서 12개 게이트를 모두 통과했다. P1 기능은 개인 메모와 숙달도 계산만 있고 오답 노트, 복습 일정은 아직 없다. P2 기능(Git 연동, AI 튜터)은 시작하지 않았다.

자세한 진행 상황과 다음 작업은 `docs/PROGRESS.md`에 있다.

## 요구 사항

| 도구 | 확인한 버전 | 용도 |
|---|---|---|
| Python | 3.13 | API 서버, 채점기, 검증 스크립트 |
| Node.js / npm | 24 / 11 | 웹 앱 |
| Docker Desktop | 29 (Linux 컨테이너, WSL2 백엔드) | 코드 실행과 채점을 격리하는 환경 |
| Git | - | 저장소 내려받기 |

Windows에서 위 버전으로 개발하고 검증했다. 다른 버전과 다른 운영체제에서는 확인하지 않았다.

JDK와 Rust 툴체인은 채점용 Docker 이미지에 들어 있다. 학습만 할 때는 호스트에 설치하지 않아도 된다. 콘텐츠를 만들면서 `local-unsafe` 방식(격리 없는 실행)으로 확인하려면 호스트에 `javac`(JDK 17)와 `cargo`(Rust 1.96)가 있어야 한다.

## 설치 (처음 한 번)

PowerShell에서 저장소 루트를 기준으로 실행한다.

```powershell
# 1. 서버 가상환경과 의존성
python -m venv platform\server\.venv
platform\server\.venv\Scripts\python.exe -m pip install -r platform\server\requirements.txt -r platform\server\requirements-dev.txt

# 2. 채점 샌드박스: JUnit 실행기를 내려받아 체크섬을 확인하고 Docker 이미지 2개를 빌드한다. Docker Desktop이 켜져 있어야 한다
platform\server\.venv\Scripts\python.exe scripts\build_runner_images.py

# 3. 웹 앱 의존성과 빌드
cd platform\web
npm ci
npm run build
cd ..\..
```

네트워크는 설치할 때만 쓴다. 편집기, 수식, 도식 자산을 모두 로컬에서 제공하므로 설치가 끝나면 오프라인으로 동작한다.

## 실행

```powershell
platform\server\.venv\Scripts\python.exe scripts\run_platform.py
```

브라우저에서 <http://localhost:3000>을 연다. 끝낼 때는 Ctrl+C를 누른다.

- API 서버는 `127.0.0.1:8000`, 웹 서버는 3000번 포트를 쓴다. `--api-port`, `--web-port`로 바꿀 수 있다.
- 채점하려면 Docker Desktop이 켜져 있어야 한다. 꺼져 있으면 대시보드에 경고가 나오고 실행·제출 요청을 거부한다. 격리 없는 실행으로 자동 전환하지 않는다.
- 개발 모드로 띄우려면 `--dev`를 붙인다.

두 서버를 따로 띄울 수도 있다.

```powershell
cd platform\server; .venv\Scripts\python.exe -m devacademy.api --port 8000
cd platform\web;    npm run start
```

웹 서버가 부르는 API 주소는 **빌드할 때** 정해진다(기본값 `http://127.0.0.1:8000`). API 포트를 바꾸려면 `$env:API_BASE_URL="http://127.0.0.1:<포트>"`를 지정하고 `npm run build`를 다시 실행한다. `scripts\run_platform.py`는 `--api-port`가 빌드된 주소와 다르면 알아서 다시 빌드한다.

### 다른 기기에서 접속할 때

이 플랫폼에는 로그인이 없고, API는 코드 실행 요청을 받는다. 그래서 기본값은 이 PC에서만 접속할 수 있는 `127.0.0.1`이다. 같은 네트워크의 태블릿 등에서 쓰려면 방화벽에서 웹 서버 포트(3000)만 연다. API는 웹 서버가 대신 부르므로 8000번 포트는 열지 않아도 된다. 이렇게 열면 같은 네트워크의 누구든 이 PC에 샌드박스 코드 실행을 요청할 수 있다. 믿을 수 있는 네트워크에서만 쓴다.

## 학습 흐름

1. **평가** 화면에서 진단 평가를 먼저 본다(Java 전체 진단, Rust 진입 진단). 단원마다 "이미 이해 / 복습 필요 / 신규 학습"을 가려 시작 단원을 추천한다. 추천은 안내일 뿐이고 어떤 단원도 잠그지 않는다.
2. **교육과정**에서 단원을 골라 강의를 읽는다. 본문의 예제는 실행 버튼으로 바로 돌려 볼 수 있다.
3. 강의의 "관련 실습"에서 문제로 넘어가 편집기에서 푼다. **실행**은 공개 테스트(또는 직접 넣은 표준 입력)로 돌려 보는 것이고, **제출**은 평가 테스트까지 채점해 기록에 남긴다.
4. 막히면 힌트를 한 단계씩 연다. 힌트를 연 기록은 숙달도의 "독립 해결" 항목에 반영된다. 해설과 모범 답안은 통과하거나 보기로 선택한 뒤에 나온다.
5. 단원을 마치면 단원 사후 평가를 본다. 대시보드에서 단원별 진도와 숙달도를 확인한다.

## 학습 데이터와 백업

학습 데이터(초안, 제출, 진도, 힌트 열람, 평가 결과, 메모)는 `data/learner.db`에 저장하고 git에는 넣지 않는다. 교육 콘텐츠(`content/`)와 따로 두므로 콘텐츠를 갱신해도 기록은 그대로 남는다.

- 화면: **설정 → 학습 데이터 백업**에서 내려받고 복원한다.
- 명령:

```powershell
platform\server\.venv\Scripts\python.exe scripts\backup.py export --out backup.json
platform\server\.venv\Scripts\python.exe scripts\backup.py verify backup.json
platform\server\.venv\Scripts\python.exe scripts\backup.py restore backup.json
```

복원하면 현재 데이터를 모두 바꾼다. 바꾸기 전의 데이터는 `data/backups/pre-restore-<시각>.json`에 자동으로 저장한다. 백업 파일은 체크섬과 형식을 확인하고, 손상된 파일은 받지 않는다. 서버가 실행 중일 때는 화면에서 복원한다.

## 검증

```powershell
$py = "platform\server\.venv\Scripts\python.exe"
& $py scripts\check_curriculum_plan.py        # 교육과정과 300문제 계획
& $py scripts\validate_content.py             # 콘텐츠 정적 검증
cd platform\server; .venv\Scripts\python.exe -m devacademy.runner.cli unit J04; cd ..\..   # 단원 실행 검증 (Docker)
cd platform\server; .venv\Scripts\python.exe -m pytest tests -q; cd ..\..                  # 서버·채점기 테스트
& $py scripts\integration_test.py             # 실제 콘텐츠 통합 테스트 (제작된 모든 단원)
& $py scripts\verify_units.py --list          # 단원별 제작 상태
& $py scripts\verify_units.py --all           # 제작된 모든 단원의 완료 판정
& $py scripts\verify_milestone.py             # 마일스톤 완료 판정 (전체 게이트)
```

프런트엔드는 `platform\web`에서 `npm run typecheck`, `npm run lint`, `npm run build`로 확인한다.

`verify_milestone.py` 전체 실행은 Docker 채점과 브라우저 테스트를 포함한다. 최근 실행에서 약 16분 걸렸고 메모리 여유가 수 GB 필요하다. 메모리가 부족하면 `verify_units.py J01 J02`처럼 단원을 나눠 판정한다.

판정 결과는 다음 위치에 남는다.

- 마일스톤 판정: `progress/milestone1.json`
- 단원별 판정: `progress/units.json`
- 실행별 증거: `progress/verification/<시각>/`

게이트와 단원 완료 기준은 `docs/QUALITY_GATE.md`에 설명되어 있다.

## 저장소 구조

```
content/        교육 콘텐츠 (schemas/, curriculum/, units/<track>/<UNIT>/, assessments/)
platform/
  server/       Python 패키지 devacademy: 콘텐츠 로더, 채점기, 저장소, API, 테스트
  web/          Next.js 앱
  runner/       샌드박스 이미지 정의
scripts/        검증·생성·운영 스크립트
docs/           세부 명세와 진행 기록
progress/       작업 상태, 판정 결과, 검증 증거
data/           학습자 데이터 (git 제외)
```

## 문서 안내

처음이라면 이 순서로 읽는다: `docs/CURRICULUM.md`(무엇을 배우나) → `docs/ARCHITECTURE.md`(어떻게 동작하나) → `docs/PROGRESS.md`(어디까지 되었나).

| 문서 | 내용 |
|---|---|
| `docs/CURRICULUM.md` | 전체 교육과정, 선수 관계, 26주 일정, 300문제 계획 |
| `docs/ARCHITECTURE.md`, `docs/API.md` | 기술 스택과 버전, 구조, 보안, HTTP 계약 |
| `docs/PROGRESS.md` | 진행 상황, 검증 증거, 기술적 부채, 다음 작업 |
| `docs/QUALITY_GATE.md` | 품질 게이트와 완료 판정 기준 |
| `docs/CONTENT_SPEC.md`, `docs/EXERCISE_SPEC.md`, `docs/TEST_SPEC.md`, `docs/PROJECT_SPEC.md` | 콘텐츠·문제·테스트·프로젝트 규격 |
| `docs/AUTHORING_GUIDE.md` | 콘텐츠 제작 절차 |
| `MASTER_SPEC.md` | 원본 제작 명세 |
| `CLAUDE.md` | 제작 원칙, 명세 위치, 파일 소유권 |
| `AGENTS.md` | 독립 검증 에이전트 지침 |

## 보안의 한계

학습자 코드는 Docker 컨테이너에서 실행한다. 컨테이너에는 네트워크가 없고, 루트 파일 시스템은 읽기 전용이며, 코드는 비특권 사용자로 돈다. 시간·메모리·프로세스 수·출력 크기에도 제한을 건다. 이 구성은 실수로 만든 무한 루프나 자원 폭주에서 PC를 지키려는 것이다. 컨테이너 격리가 완전한 보안을 보장하지는 않는다. 평가 테스트와 모범 답안은 화면에서 가리지만, 저장소 파일을 직접 여는 것까지 막지는 않는다. 자세한 내용은 `docs/ARCHITECTURE.md` 4절에 있다.

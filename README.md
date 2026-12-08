# Developer Academy

외부 AI 서비스 없이 26주 동안 독학할 수 있도록 만든 개인용 Java·Rust 교육과정과 웹 학습 플랫폼이다. 교재를 읽고, 브라우저에서 코드를 작성해, 격리된 채점 환경에서 컴파일·실행·채점하고, 진도와 숙달도를 기록한다.

- 교육과정: Java 24개 단원, Rust 20개 단원, 정규 실습 문제 300개(계획), 프로젝트 12개(계획). `docs/CURRICULUM.md`
- 현재 상태: Milestone 1(수직 슬라이스) 완료, Milestone 2(Java 기초·핵심)와 Milestone 4(Rust)의 진입 단원 진행 중. Java **J01~J04**(JDK와 실행 과정, 변수와 연산자, 제어 흐름, 배열과 문자열)와 Rust **R01~R04**(Cargo와 컴파일 과정, 변수와 함수, 제어문과 패턴 매칭, 소유권)가 교재·문제·평가까지 완성되어 있다. 나머지 단원은 계획만 있고 화면에 "준비 중"으로 표시된다. 진행 상황은 `docs/PROGRESS.md`.

## 요구 사항

| 도구 | 버전 | 용도 |
|---|---|---|
| Python | 3.13 | API 서버, 채점기, 검증 스크립트 |
| Node.js / npm | 24 / 11 | 웹 앱 |
| Docker Desktop | 29 이상 (Linux 컨테이너) | 코드 실행과 채점의 격리 환경 |
| Git | 2.40 이상 | 저장소 |

JDK와 Rust는 채점용 Docker 이미지 안에 들어 있으므로 호스트에 설치하지 않아도 학습할 수 있다. 콘텐츠를 제작하거나 `local-unsafe` 방식으로 검증하려면 호스트에 JDK 17과 Rust 1.96이 필요하다.

## 설치 (처음 한 번)

PowerShell 기준이다. 저장소 루트에서 실행한다.

```powershell
# 1. 서버 가상환경과 의존성
python -m venv platform\server\.venv
platform\server\.venv\Scripts\python.exe -m pip install -r platform\server\requirements.txt -r platform\server\requirements-dev.txt

# 2. 채점 샌드박스: JUnit 실행기 내려받기(체크섬 확인) + Docker 이미지 2개 빌드. Docker Desktop이 실행 중이어야 한다
platform\server\.venv\Scripts\python.exe scripts\build_runner_images.py

# 3. 웹 앱 의존성과 빌드
cd platform\web
npm ci
npm run build
cd ..\..
```

네트워크는 설치 단계에서만 필요하다. 설치 후에는 오프라인으로 동작한다(편집기, 수식, 도식 자산을 모두 로컬에서 제공).

## 실행

```powershell
platform\server\.venv\Scripts\python.exe scripts\run_platform.py
```

브라우저에서 <http://localhost:3000>을 연다. 종료는 Ctrl+C.

- API 서버는 `127.0.0.1:8000`, 웹 서버는 `3000` 포트를 쓴다(`--api-port`, `--web-port`로 변경).
- 채점에는 Docker Desktop이 실행 중이어야 한다. 꺼져 있으면 대시보드에 경고가 표시되고 실행·제출 요청은 거부된다. 격리 없는 실행으로 자동 전환하지 않는다.
- 개발 모드는 `--dev`.

두 서버를 따로 띄우려면:

```powershell
cd platform\server; .venv\Scripts\python.exe -m devacademy.api --port 8000
cd platform\web;    npm run start
```

웹 서버가 API를 호출하는 주소는 **빌드할 때** 고정된다(기본 `http://127.0.0.1:8000`). API 포트를 바꾸려면 `$env:API_BASE_URL="http://127.0.0.1:<포트>"`를 지정하고 `npm run build`를 다시 실행한다. `scripts\run_platform.py`는 `--api-port`가 빌드된 주소와 다르면 자동으로 다시 빌드한다.

### 다른 기기에서 접속하려면

이 플랫폼에는 로그인이 없고 API는 코드 실행 요청을 받는다. 기본값은 이 PC에서만 접속할 수 있는 `127.0.0.1` 바인딩이다. 같은 네트워크의 태블릿 등에서 쓰려면 웹 서버 포트(3000)만 방화벽에서 허용한다(웹 서버가 API를 대신 호출하므로 8000 포트는 열 필요가 없다). 그 경우 같은 네트워크의 누구나 이 PC에서 샌드박스 코드 실행을 요청할 수 있으므로 신뢰할 수 있는 네트워크에서만 사용한다.

## 학습 흐름

1. **평가 → Java 전체 진단 평가**를 먼저 본다. 단원별로 "이미 이해 / 복습 필요 / 신규 학습"을 구분해 시작 단원을 추천한다. 추천은 안내일 뿐 어떤 단원도 잠그지 않는다.
2. **교육과정**에서 단원을 고르고 강의를 읽는다. 본문의 예제는 실행 버튼으로 직접 돌려 볼 수 있다.
3. 강의의 "관련 실습"에서 문제로 이동해 편집기에서 푼다. **실행**은 공개 테스트(또는 직접 입력한 표준 입력)로 돌려 보는 것이고 **제출**은 평가 테스트까지 채점해 기록에 남긴다.
4. 막히면 힌트를 한 단계씩 연다(열람 기록이 숙달도의 "독립 해결" 항목에 반영된다). 해설과 모범 답안은 통과하거나 열람을 선택한 뒤에 보인다.
5. 단원을 마치면 단원 학습 후 평가를 본다. 대시보드에서 단원별 진도와 숙달도를 확인한다.

## 학습 데이터와 백업

학습 데이터(초안, 제출, 진도, 힌트 열람, 평가 결과, 메모)는 `data/learner.db`에 저장되며 git에 포함되지 않는다. 교육 콘텐츠(`content/`)와 분리되어 있어 콘텐츠를 갱신해도 기록이 유지된다.

- 화면: **설정 → 백업 내려받기 / 복원**
- 명령:

```powershell
platform\server\.venv\Scripts\python.exe scripts\backup.py export --out backup.json
platform\server\.venv\Scripts\python.exe scripts\backup.py verify backup.json
platform\server\.venv\Scripts\python.exe scripts\backup.py restore backup.json
```

복원은 현재 데이터를 전부 대체한다. 대체 전의 데이터는 `data/backups/pre-restore-<시각>.json`으로 자동 저장된다. 백업 파일은 체크섬과 형식을 검증하며 손상된 파일은 거부한다. 서버가 실행 중일 때는 화면의 복원 기능을 쓴다.

## 검증

```powershell
$py = "platform\server\.venv\Scripts\python.exe"
& $py scripts\check_curriculum_plan.py        # 교육과정과 300문제 계획
& $py scripts\validate_content.py             # 콘텐츠 정적 검증
cd platform\server; .venv\Scripts\python.exe -m devacademy.runner.cli unit J04; cd ..\..   # 단원 실행 검증
& $py scripts\integration_test.py             # 실제 콘텐츠 통합 테스트 (제작된 모든 단원)
& $py scripts\verify_units.py --all           # 제작된 모든 단원의 완료 판정
& $py scripts\verify_milestone.py             # 마일스톤 완료 판정 (전체, 20~40분)
```

마일스톤 판정 결과는 `progress/milestone1.json`, 단원별 판정 결과는 `progress/units.json`, 실행별 증거는 `progress/verification/<시각>/`에 남는다. 게이트와 단원 완료 기준의 의미는 `docs/QUALITY_GATE.md`.

## 문서

| 문서 | 내용 |
|---|---|
| `MASTER_SPEC.md` | 원본 제작 명세 |
| `CLAUDE.md` | 제작 원칙과 명세 위치, 파일 소유권 |
| `AGENTS.md` | 독립 검증 에이전트 지침 |
| `docs/CURRICULUM.md` | 전체 교육과정과 300문제 계획 |
| `docs/CONTENT_SPEC.md`, `docs/EXERCISE_SPEC.md`, `docs/TEST_SPEC.md`, `docs/PROJECT_SPEC.md` | 콘텐츠·문제·테스트·프로젝트 규격 |
| `docs/ARCHITECTURE.md`, `docs/API.md` | 기술 스택, 구조, 보안, HTTP 계약 |
| `docs/QUALITY_GATE.md`, `docs/PROGRESS.md` | 품질 게이트, 진행 상황과 검증 증거 |
| `docs/AUTHORING_GUIDE.md` | 콘텐츠 제작 절차 |

## 보안에 관한 한계

학습자가 작성한 코드는 네트워크가 없고 읽기 전용이며 비특권 사용자로 동작하는 Docker 컨테이너에서 시간·메모리·프로세스·출력 제한을 걸어 실행한다. 이 구성은 실수로 인한 무한 루프나 자원 폭주로부터 PC를 보호하기 위한 것이며 컨테이너 격리가 절대적인 보안을 보장하지는 않는다. 평가 테스트와 모범 답안은 화면에서 가리지만 저장소 파일을 직접 여는 것까지 막지는 않는다. 자세한 내용은 `docs/ARCHITECTURE.md` 4절.

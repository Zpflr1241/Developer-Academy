# Developer Academy 제작 규칙

특성화고 졸업 예정 학습자가 외부 AI 없이 26주 동안 독학할 수 있는 Java·Rust 교육과정과 개인용 웹 학습 플랫폼을 만든다. 원본 요구사항은 `MASTER_SPEC.md`이며 이 파일은 모든 제작 작업에 적용되는 핵심 원칙과 세부 명세의 위치를 정리한다.

## 세션을 시작하면

1. `docs/PROGRESS.md`와 `progress/status.json`을 읽어 현재 마일스톤, 완료·검증된 산출물, 다음 작업을 확인한다.
2. `python scripts/verify_milestone.py --list`로 게이트 목록을 보고, 가장 최근 판정은 `progress/milestone1.json`에서 확인한다. 단원별 제작 상태는 `python scripts/verify_units.py --list`와 `progress/units.json`에서 확인한다.
3. 이미 검증된 산출물을 다시 만들지 않는다. 다음 작업 목록의 맨 위부터 이어서 진행한다.

## 컨텍스트 압축 시 남길 것 (Compact Instructions)

작업 도중에도 자동 압축이 일어난다. 요약에는 다음을 빠짐없이 남긴다.

- 사용자가 이 세션에서 내린 지시와 결정(원문에 가깝게), 아직 사용자의 답을 기다리는 결정 사항
- 보안·운영 제약: 프로젝트 디렉터리 밖을 수정하지 않는다. 원격 푸시는 사용자 지시가 있을 때만 하고, 이전 승인은 다음 커밋으로 이어지지 않는다. 다른 프로젝트와 다른 컨테이너에 접근하지 않는다. 메모리 부족으로 중단된 작업은 지시 없이 다시 시작하지 않는다
- 진행 중인 Linear 이슈 식별자와 마지막 진행 코멘트 이후에 한 일
- 실행 중인 하위 에이전트와 백그라운드 작업: 맡긴 일, 소유 범위, 아직 받지 못한 결과
- 현재 배치의 남은 절차: 단원별 판정, 독립 검증, 전체 게이트, 문서·커밋 가운데 어디까지 했는지
- 중단되었거나 다시 실행해야 하는 검증, 통과하지 못한 항목
- 마지막 커밋 해시와 커밋하지 않은 변경

압축 뒤에는 `docs/PROGRESS.md`, `progress/status.json`, 진행 중인 Linear 이슈의 최근 코멘트를 읽고 이어 간다. 요약과 디스크 상태가 다르면 디스크와 git을 따른다.

## 세부 명세 위치

| 문서 | 내용 |
|---|---|
| `MASTER_SPEC.md` | 원본 제작 명세 (수정하지 않는다) |
| `docs/LEARNER_PROFILE.md` | 학습자 프로필과 그것이 콘텐츠에 주는 제약 |
| `docs/CURRICULUM.md` | 전체 교육과정, 선수 관계, 26주 일정, 300문제 계획 (`content/curriculum`에서 생성) |
| `docs/CONTENT_SPEC.md` | 콘텐츠 디렉터리 구조, ID 규칙, 강의·예제·평가 규격 |
| `docs/EXERCISE_SPEC.md` | 정규 실습 문제 규격, 유형·난이도 배분, 채점 방식별 파일 규약 |
| `docs/TEST_SPEC.md` | 채점 인터페이스, 테스트 설계 규칙, 검증 절차 |
| `docs/PROJECT_SPEC.md` | 프로젝트 12개의 산출물 규격 |
| `docs/ARCHITECTURE.md` | 기술 스택과 버전, 저장소 구조, 신뢰 경계, 데이터 모델 |
| `docs/API.md` | 백엔드와 프런트엔드가 공유하는 HTTP 계약 |
| `docs/QUALITY_GATE.md` | 품질 게이트와 마일스톤 완료 판정 기준 |
| `docs/AUTHORING_GUIDE.md` | 콘텐츠 제작 에이전트의 작업 절차와 검증 명령 |
| `docs/briefs/` | 제작 에이전트용 역할별 요약 지침 (강의, 문제·평가). 에이전트 프롬프트는 규격 문서 대신 이 요약을 먼저 읽게 한다 |
| `docs/USAGE_PLAN.md` | 모델 사용량 현황, 절감 방안과 트레이드오프, 적용 상태 |
| `docs/PROGRESS.md`, `progress/status.json` | 진행 상황, 검증 증거, 기술적 부채, 다음 작업 |
| `AGENTS.md` | 독립 검증 에이전트용 검토 지침 |

## 핵심 원칙

1. **검증으로 완료를 판정한다.** 파일을 만든 것은 완료가 아니다. `scripts/verify_milestone.py`가 실제 실행으로 통과시킨 것만 완료로 기록한다. 실행하지 않은 테스트를 통과했다고 쓰지 않는다. 검증 기준을 낮추거나 지워서 통과시키지 않는다.
2. **수량은 정확히 맞춘다.** 정규 실습 문제는 Java 150개, Rust 150개다. 유형 120/48/45/36/27/24, 난이도 60/90/90/45/15. 원본은 `content/curriculum/`이고 `scripts/check_curriculum_plan.py`가 검사한다.
3. **콘텐츠는 플랫폼과 분리한다.** 교육 콘텐츠는 `content/`의 YAML·Markdown 파일로만 존재하고 스키마(`content/schemas`)로 검증한다. 학습자 데이터는 `data/`(git 제외)에만 쓴다.
4. **실행 가능한 것은 실행해서 확인한다.** 모범 답안, 시작 코드 상태, 변이 구현, 강의 예제, 퀴즈 문항의 코드는 모두 실제 컴파일·실행 결과로 검증한다.
5. **학습자 코드는 신뢰하지 않는다.** 채점은 Docker 샌드박스에서만 한다. 보안 관련 플래그는 `platform/server/devacademy/runner/sandbox.py`의 `docker_run_args` 한 곳에서만 정한다. Docker 소켓을 프런트엔드나 샌드박스에 노출하지 않는다.
6. **배운 것만 요구한다.** 강의와 문제는 선수 단원 범위의 지식만 전제한다. 앞선 문법이 필요하면 시작 코드에 제공하고 그 사실을 밝힌다.
7. **제작과 검증을 분리한다.** 콘텐츠를 만든 에이전트의 자체 평가로 끝내지 않는다. 결정론적 검사는 스크립트로, 교육 품질과 명세·테스트·해설의 일치는 독립 검증 에이전트(`AGENTS.md`)로 확인한다.
8. **미완료는 미완료로 적는다.** 못 끝낸 일은 원인과 함께 `docs/PROGRESS.md`에 남긴다. 빈 파일, 자리 표시자, 더미 데이터를 산출물로 세지 않는다.
9. **범위를 지킨다.** 프로젝트 디렉터리 밖을 수정하지 않는다. 원격 푸시, 외부 배포, 유료 서비스, 관리자 권한 변경을 하지 않는다. P0 기능과 콘텐츠가 검증되기 전에는 P2 기능(Git 연동, AI 튜터)을 만들지 않는다.

## 파일 소유권 (병렬 작업 시)

| 경로 | 소유 |
|---|---|
| `content/curriculum/**`, `content/schemas/**` | 교육과정 설계 (총괄). 스키마 변경은 검증기와 함께 한 커밋으로 |
| `content/units/<track>/<UNIT>/lessons/<LESSON>/**` | 해당 강의 제작 에이전트 |
| `content/units/<track>/<UNIT>/exercises/<ID>/**` | 해당 문제 제작 에이전트 |
| `content/units/<track>/<UNIT>/assessments/**`, `content/assessments/**` | 평가 제작 에이전트 |
| `platform/server/devacademy/content/**`, `runner/**`, `config.py` | 콘텐츠 로더·채점기 담당 |
| `platform/server/devacademy/api/**`, `store/**`, `scripts/backup.py` | 백엔드 담당 |
| `platform/web/**` | 프런트엔드 담당 |
| `scripts/verify_milestone.py`, `scripts/integration_test.py`, `docs/**` | 총괄 |

병렬 작업을 나눌 때는 위 단위로 소유 범위를 프롬프트에 명시하고, 다른 범위는 읽기만 하게 한다. 공유 인터페이스(스키마, `docs/API.md`, 채점기 CLI)를 먼저 확정한 뒤 병렬화한다.

## 자주 쓰는 명령

```
platform/server/.venv/Scripts/python.exe scripts/check_curriculum_plan.py      # 교육과정·300문제 계획
platform/server/.venv/Scripts/python.exe scripts/validate_content.py [--unit J04]   # 콘텐츠 정적 검증
cd platform/server && .venv/Scripts/python.exe -m devacademy.runner.cli unit J04   # 단원 실행 검증 (Docker)
cd platform/server && .venv/Scripts/python.exe -m pytest tests -q                  # 서버·채점기 테스트
cd platform/web && npm run typecheck && npm run lint && npm run build              # 프런트엔드
platform/server/.venv/Scripts/python.exe scripts/integration_test.py              # 실제 콘텐츠 통합 테스트
platform/server/.venv/Scripts/python.exe scripts/verify_units.py J01 J02           # 단원 제작 완료 판정 (--list: 단원별 상태)
platform/server/.venv/Scripts/python.exe scripts/verify_milestone.py              # 마일스톤 판정
```

## 작성 규칙

- 문서, 주석, 문제 설명, 해설, 오류 설명은 한국어. 코드 식별자는 언어 관례의 영어.
- 텍스트 파일은 UTF-8, LF. Windows에서 CRLF가 섞이면 `scripts/normalize_line_endings.py`를 실행한다.
- 의존성은 정확한 버전으로 고정한다(`requirements.txt`의 `==`, `package.json`의 범위 지정자 없는 버전, Docker 이미지 태그).
- 커밋은 기능 또는 콘텐츠 배치 단위로 하고 메시지에 무엇을 검증했는지 적는다.

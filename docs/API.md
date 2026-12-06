# API: 웹 플랫폼 HTTP 계약

백엔드(FastAPI, `platform/server/devacademy/api`)와 프런트엔드(Next.js, `platform/web`)가 공유하는 계약이다. 이 문서가 원본이며 구현과 어긋나면 문서를 먼저 고친 뒤 양쪽을 맞춘다.

- 기본 주소: `http://127.0.0.1:8000`. 모든 경로는 `/api`로 시작한다.
- 프런트엔드는 브라우저에서 상대 경로 `/api/...`만 호출하고 Next.js rewrites가 백엔드로 전달한다(채점은 수십 초가 걸릴 수 있으므로 프록시 제한 시간을 180초로 둔다).
- 요청·응답 본문은 JSON(UTF-8). 시간은 ISO 8601 UTC 문자열(`2026-12-07T03:15:00Z`).
- 단일 사용자용이다. 인증이 없으므로 서버는 기본적으로 `127.0.0.1`에만 바인딩한다.
- 파일 묶음은 항상 `[{"path": "src/lib.rs", "content": "..."}]` 배열로 주고받는다.

## 오류 형식

```json
{"detail": {"code": "not_found", "message": "문제를 찾을 수 없다: J04-E99"}}
```

| HTTP | code | 의미 |
|---|---|---|
| 400 | `bad_request` | 요청 형식 오류, 제출 파일 누락·크기 초과, 해당 채점 방식에서 지원하지 않는 동작 |
| 403 | `locked` | 해설·모범 답안이 아직 잠겨 있음 |
| 404 | `not_found` | 존재하지 않는 ID. 계획에만 있고 아직 제작되지 않은 콘텐츠는 `not_available` |
| 409 | `conflict` | 힌트를 순서대로 열지 않음 등 |
| 422 | (FastAPI 기본) | 본문 스키마 검증 실패 |
| 503 | `runner_unavailable` | 실행 환경(Docker)을 쓸 수 없음 |

## 공통 타입

```ts
type Track = "java" | "rust";
type ExerciseType = "implementation" | "concept" | "debugging" | "algorithm" | "review" | "testing";
type GradingMode = "stdio" | "unit_test" | "test_quality" | "quiz" | "rubric";
type ItemStatus = "not_started" | "in_progress" | "completed";       // 단원, 강의
type ExerciseStatus = "not_started" | "attempted" | "passed";
type FileEntry = { path: string; content: string };

type UnitProgress = {
  lessons_done: number; lessons_total: number;        // 제작된 강의 기준
  exercises_passed: number; exercises_total: number;  // 제작된 문제 기준
  mastery: number | null;                             // 0~100, 측정된 항목이 없으면 null
  mastery_parts: { practice: number | null; assessment: number | null; independent: number | null; review: number | null };
  status: ItemStatus;
};

type UnitSummary = {
  id: string; track: Track; order: number; title: string; summary: string;
  prerequisites: string[];            // 선수 단원 ID
  weeks: number[];
  planned_lessons: number; planned_exercises: number;
  available: boolean;                 // 콘텐츠가 제작되어 학습 가능한가
  progress: UnitProgress;
};

type TestResult = {
  id: string; name: string; group: "public" | "hidden";
  status: "passed" | "failed" | "error" | "timeout" | "skipped";
  message: string; duration_ms: number;
  stdin?: string; expected?: string; actual?: string;   // stdio 공개 테스트만
};

type GradeResult = {
  status: "passed" | "failed" | "compile_error" | "timeout" | "internal_error";
  score: number;               // 0~100
  passed: number; total: number;
  compile: { ok: boolean; output: string; stage: "source" | "tests" | null };
  tests: TestResult[];
  static_checks: { id: string; description: string; passed: boolean; detail: string }[];
  mutants: { id: string; description: string | null; killed: boolean }[];   // test_quality
  message: string;
  scope: "all" | "public";
  duration_ms: number;
  runner: { mode: string | null; image: string | null };
};

type RunResult = {             // 프로그램 1회 실행
  status: "ok" | "compile_error" | "runtime_error" | "timeout" | "internal_error";
  compile: { ok: boolean; output: string };
  stdout: string; stderr: string; exit_code: number | null;
  timed_out: boolean; truncated: boolean; message: string; duration_ms: number;
  runner: { mode: string | null; image: string | null };
};

type QuizQuestionPublic = {    // 정답과 해설이 제거된 문항
  id: string; type: "single" | "multi" | "text"; prompt: string;   // prompt는 Markdown
  options?: { id: string; text: string }[];                         // text는 Markdown (인라인 코드 가능)
  unit?: string; concept?: string; level?: number;
};
type QuizAnswers = Record<string, string | string[]>;   // single: "A", multi: ["A","C"], text: "출력 문자열"
type QuizQuestionResult = {
  id: string; correct: boolean; given: string | string[] | null;
  answer: string[]; explanation: string; unit?: string | null; concept?: string | null;
};
```

**평가(hidden) 테스트의 가림 규칙**: `group: "hidden"`인 `TestResult`는 서버가 `name`을 `"평가 테스트 N"`으로, `id`를 `"hidden/N"`으로 바꾸고 `message`, `stdin`, `expected`, `actual`을 비운다. 통과 여부와 소요 시간만 남는다. `mutants[].description`은 검출한(`killed: true`) 변이에만 채운다.

## 상태

### `GET /api/health`
```json
{
  "status": "ok", "version": "0.1.0",
  "runner": {"mode": "docker", "available": true, "isolated": true, "images": {"java": true, "rust": true}},
  "content": {"units_available": 2, "units_planned": 44, "lessons": 12, "exercises": 20, "exercises_planned": 300, "load_errors": 0}
}
```

## 교육과정

### `GET /api/curriculum`
전체 교육과정과 선수 학습 관계.
```ts
{
  title: string;
  tracks: { id: Track; title: string; description: string; units: UnitSummary[] }[];
  edges: { from: string; to: string }[];          // from이 to의 선수 단원
  schedule: { week: number; focus: string; items: string[] }[];
  projects: { id: string; track: Track; title: string; summary: string; prerequisites: string[]; level: number; design_first: boolean; available: boolean }[];
  assessments: { id: string; kind: string; track: string; title: string; covers: string[]; available: boolean }[];
  supplements: { id: string; title: string; summary: string; category: string; available: boolean }[];
  totals: { exercises_planned: number; exercises_available: number; lessons_planned: number; lessons_available: number };
}
```

### `GET /api/units/{unit_id}`
```ts
UnitSummary & {
  objectives: string[];
  lessons: { id: string; title: string; summary: string; order: number; estimated_minutes: number | null; available: boolean; completed: boolean }[];
  exercises: { id: string; title: string; type: ExerciseType; level: number; estimated_minutes: number; grading_mode: string;
               available: boolean; status: ExerciseStatus; best_score: number | null }[];
  assessments: { id: string; kind: "unit_pre" | "unit_post"; title: string; available: boolean; last_score: number | null }[];
  prerequisite_units: { id: string; title: string; available: boolean; status: ItemStatus }[];
  next_units: { id: string; title: string }[];     // 이 단원을 선수로 갖는 단원
}
```
제작되지 않은 단원도 404가 아니라 계획 정보로 응답한다(`available: false`, 강의·문제 목록은 계획 기준, 각 항목 `available: false`).

## 이론 교재

### `GET /api/lessons/{lesson_id}`
```ts
{
  id: string; unit: string; unit_title: string; title: string; order: number; summary: string;
  objectives: string[]; estimated_minutes: number;
  prerequisites: { id: string; kind: "unit" | "lesson" | "exercise"; title: string; available: boolean }[];
  related_exercises: { id: string; title: string; available: boolean; status: ExerciseStatus }[];
  references: { title: string; url: string }[];
  body_markdown: string;      // {{example:ID}} 지시문이 그대로 들어 있다. 프런트엔드가 examples로 치환해 그린다
  examples: Record<string, {
    id: string; title: string; kind: "runnable" | "compile_error" | "runtime_error"; language: Track;
    files: FileEntry[]; stdin: string;
    expected: { stdout?: string; error_contains?: string[]; stdout_contains?: string[] };
  }>;
  prev: { id: string; title: string } | null;
  next: { id: string; title: string } | null;
  completed: boolean; completed_at: string | null;
}
```
열람 시 `last_viewed_at`을 기록한다. 계획에만 있는 강의는 404 `not_available`.

본문 Markdown 규칙(프런트엔드 렌더링 요구사항):
- GFM 표, 코드 블록(언어: `java`, `rust`, `text`, `bash` 등), ` ```mermaid ` 블록(도식), KaTeX 수식(`$...$`, `$$...$$`)
- 한 줄을 단독으로 차지하는 `{{example:<ID>}}` → 예제 컴포넌트(소스, 기대 결과, 실행 버튼)
- `<details><summary>…</summary> … </details>` (자기 설명 확인 문제의 모범 설명)
- 내부 링크 `[텍스트](lesson:J04-L02)`, `(exercise:J04-E03)`, `(unit:J05)` → 각각 `/lessons/…`, `/exercises/…`, `/units/…`

### `POST /api/lessons/{lesson_id}/complete`
요청 `{"completed": true}` → 응답 `{"id": "...", "completed": true, "completed_at": "..."}`.

### `GET /api/search?q=<검색어>&limit=20`
```ts
{ query: string; total: number;
  results: { kind: "lesson" | "exercise" | "unit"; id: string; title: string; unit: string; unit_title: string;
             snippet: string; available: boolean; score: number }[] }
```
공백으로 나눈 모든 검색어가 포함된(대소문자 무시, 부분 문자열) 항목을 점수순으로 돌려준다. 검색 대상은 강의 제목·요약·본문(예제 소스 포함), 문제 제목·명세, 단원 제목·요약·목표다. 해설, 모범 답안, 평가 테스트는 검색 대상이 아니다. `q`가 비었거나 1자 미만이면 빈 결과.

## 실습 문제

### `GET /api/exercises/{exercise_id}`
```ts
{
  id: string; title: string; language: Track; unit: string; unit_title: string;
  type: ExerciseType; level: number; estimated_minutes: number; tags: string[];
  objectives: string[];
  prerequisites: { id: string; kind: "unit" | "lesson" | "exercise"; title: string; available: boolean }[];
  related_lessons: { id: string; title: string; available: boolean }[];
  grading: { mode: GradingMode; pass_score: number;
             static_checks: { id: string; description: string }[];
             rubric: { id: string; description: string; checked: boolean }[] };
  limits: { compile_timeout_s: number; run_timeout_s: number; memory_mb: number };
  statement_markdown: string;
  starter: { state: "incomplete" | "compile_error" | "buggy" | "passing" | "none"; files: FileEntry[] };  // 편집 대상 파일의 초기 내용
  readonly_files: FileEntry[];          // 읽기 전용 제공 파일
  public_tests: { name: string; kind: "file" | "case"; path?: string; content?: string; stdin?: string; expected?: string }[];
  quiz: { questions: QuizQuestionPublic[] } | null;      // quiz 방식만
  hints: { total: number; opened: number[] };            // 열람한 힌트 단계
  draft: { files: FileEntry[]; updated_at: string } | null;
  status: ExerciseStatus; best_score: number | null; attempts: number;
  solution_unlocked: boolean;           // 통과했거나 학습자가 열람을 선택함
  prev: { id: string; title: string } | null;
  next: { id: string; title: string } | null;
}
```
- `public_tests`: `unit_test`는 공개 테스트 소스 파일(`kind: "file"`), `stdio`는 공개 케이스(`kind: "case"`, 2,000자 초과분은 잘라 냄), `test_quality`와 `quiz`는 빈 배열.
- 모범 답안, 평가 테스트, 변이 구현, 퀴즈 정답은 이 응답에 절대 포함하지 않는다.

### `PUT /api/exercises/{exercise_id}/draft`
요청 `{"files": FileEntry[]}` → 응답 `{"updated_at": "..."}`. 편집 대상 경로만 저장한다(그 밖의 경로는 400).

### `DELETE /api/exercises/{exercise_id}/draft`
초안을 지우고 시작 코드로 되돌린다. 응답 `{"deleted": true}`.

### `POST /api/exercises/{exercise_id}/run`
요청 `{"files": FileEntry[], "stdin"?: string}`. 채점 기록에 남지 않는 실행.
- `stdio`: 프로그램을 컴파일해 `stdin`(생략 시 첫 공개 케이스의 입력)으로 1회 실행. 응답 `{"kind": "program", "result": RunResult}`
- `unit_test`: 공개 테스트만 실행. 응답 `{"kind": "tests", "result": GradeResult}` (`scope: "public"`)
- `test_quality`: 학습자의 테스트를 올바른 구현에만 실행. 응답 `{"kind": "tests", "result": GradeResult}`
- `quiz`, `rubric`: 400 `bad_request`

### `POST /api/exercises/{exercise_id}/submit`
요청: 코드 문제 `{"files": FileEntry[]}`, 퀴즈 `{"answers": QuizAnswers}`. 제출 내용을 초안으로도 저장하고 제출 기록을 남긴다.
```ts
{
  submission_id: number; created_at: string;
  result: GradeResult | null;                 // 코드 문제
  quiz: { status: "passed" | "failed"; score: number; passed: number; total: number; questions: QuizQuestionResult[] } | null;
  status: ExerciseStatus; best_score: number; first_pass: boolean;
  hints_used: number; solution_unlocked: boolean;
}
```
- 퀴즈는 제출 즉시 문항별 정답과 해설을 돌려준다.
- `rubric` 방식은 제출 시 자가 점검 상태만 기록한다(요청 `{"files": [...]}` 허용, `result: null`).

### `GET /api/exercises/{exercise_id}/submissions`
`{"items": [{"id": 12, "created_at": "...", "status": "failed", "score": 50, "passed": 2, "total": 4}]}` (최신순)

### `GET /api/submissions/{submission_id}`
`{"id", "exercise_id", "created_at", "files": FileEntry[], "answers": QuizAnswers | null, "result": GradeResult | null, "quiz": ... | null}` (가림 규칙 적용 상태로 저장된 결과)

### `POST /api/exercises/{exercise_id}/hints/{level}/open`
`level`은 1~3. 앞 단계를 열지 않았으면 409. 응답 `{"level": 2, "markdown": "...", "opened": [1, 2], "total": 3}`. 이미 연 힌트는 다시 호출해도 같은 내용을 돌려준다. 열람 사실은 "힌트 없는 독립 해결" 숙달도에 반영된다.

### `GET /api/exercises/{exercise_id}/hints`
열어 둔 힌트의 내용. `{"total": 3, "opened": [{"level": 1, "markdown": "..."}]}`

### `POST /api/exercises/{exercise_id}/solution/unlock`
요청 `{"confirm": true}`. 통과 전에 해설을 열람하기로 선택했음을 기록한다. 응답 `{"solution_unlocked": true}`.

### `GET /api/exercises/{exercise_id}/solution`
잠겨 있으면 403 `locked`. 열려 있으면:
```ts
{ files: FileEntry[];                 // 모범 답안 (quiz는 빈 배열)
  explanation_markdown: string; wrong_answers_markdown: string;
  quiz_answers: QuizQuestionResult[] | null;      // quiz: 문항별 정답과 해설 (given은 null)
  mutants: { id: string; description: string }[] }
```

### `PUT /api/exercises/{exercise_id}/rubric`
요청 `{"checked": ["naming", "no-duplication"]}` → 응답 `{"rubric": [{"id", "description", "checked"}]}`.

## 자유 실행

### `POST /api/playground/run`
요청 `{"language": Track, "files": FileEntry[], "stdin"?: string}` → `RunResult`. Java는 `Main.java`(`public class Main`), Rust는 `main.rs` 또는 `src/main.rs`가 진입점이다.

### `POST /api/examples/{example_id}/run`
요청 `{"files"?: FileEntry[], "stdin"?: string}`(생략 시 저장된 예제 그대로) → `{"result": RunResult, "expected": {...}, "matches_expected": boolean}`.

## 진도와 추천

### `GET /api/progress`
```ts
{
  summary: { lessons_done: number; lessons_available: number; exercises_passed: number; exercises_available: number;
             exercises_planned: number; submissions: number; hints_opened: number; independent_solves: number;
             last_activity_at: string | null };
  units: { id: string; title: string; track: Track; available: boolean; progress: UnitProgress }[];   // 제작된 단원 + 시작한 단원
  recent: { kind: "lesson" | "exercise" | "assessment"; id: string; title: string; at: string; detail: string }[];   // 최근 20개
  next: Recommendation;
}
type Recommendation = {
  kind: "diagnostic" | "lesson" | "exercise" | "assessment" | "none";
  id: string | null; title: string; reason: string; unit: string | null;
};
```

### `GET /api/recommendation`
`Recommendation` 단독. 규칙:
1. 진단 평가 기록이 없으면 `DIAG-JAVA`를 권한다.
2. 진단 결과가 있으면 트랙별 시작 단원(아래 진단 규칙)부터, 없으면 교육과정 순서대로, 아직 완료하지 않은 첫 강의 → 그 강의의 관련 문제 → 단원 평가 순으로 권한다.
3. 권할 단원의 콘텐츠가 아직 제작되지 않았으면 제작된 단원 중 교육과정 순서상 가장 앞선 미완료 항목을 권하고 `reason`에 그 사실을 밝힌다.
추천은 안내일 뿐이며 어떤 콘텐츠도 잠그지 않는다.

### 숙달도 산정 (단원별, `UnitProgress.mastery`)
| 항목 | 가중치 | 값 (0~1) | 미측정 조건 |
|---|---:|---|---|
| practice 실습 문제 해결 | 40 | 통과한 문제 수 / 단원의 제작된 문제 수 | 제출 기록이 없음 |
| assessment 단원 평가 | 25 | 최근 단원 학습 후 평가 점수 / 100 | 응시 기록 없음 |
| independent 힌트 없는 독립 해결 | 20 | 힌트를 열지 않고 통과 전 해설도 보지 않은 채 통과한 문제 수 / 제작된 문제 수 | 제출 기록이 없음 |
| review 누적 복습 | 15 | 누적 복습 평가 정답률 | 복습 기록 없음 (Milestone 1에서는 항상 미측정) |

미측정 항목은 0점 처리하지 않고 측정된 항목의 가중치 합으로 나누어 재조정한다: `mastery = 100 × Σ(w·v) / Σ(w)` (측정된 항목만). 측정된 항목이 없으면 `null`.

## 평가

### `GET /api/assessments`
`{"items": [{"id", "kind", "title", "description", "track", "unit": string | null, "questions": number, "attempts": number, "last_score": number | null, "last_attempt_at": string | null}]}`

### `GET /api/assessments/{assessment_id}`
`{"id", "kind", "title", "description", "track", "unit", "covers": string[], "time_limit_minutes": number | null, "questions": QuizQuestionPublic[]}`

### `POST /api/assessments/{assessment_id}/submit`
요청 `{"answers": QuizAnswers}`.
```ts
{
  attempt_id: number; created_at: string;
  score: number; passed: number; total: number;
  questions: QuizQuestionResult[];
  per_unit: { unit: string; title: string; correct: number; total: number; ratio: number;
              classification: "mastered" | "review" | "new" }[];     // 문항의 unit 기준 집계
  recommendation: DiagnosticRecommendation | null;                   // diagnostic만
}
type DiagnosticRecommendation = {
  track: Track; start_unit: string; start_unit_title: string; start_unit_available: boolean;
  mastered: string[]; review: string[]; new: string[];
  reason: string;
};
```
분류: `ratio >= thresholds.mastered` → `mastered`(이미 이해), `>= thresholds.review` → `review`(복습 필요), 그 미만 → `new`(신규 학습). `thresholds`가 없는 평가는 0.8 / 0.5를 쓴다.
시작 단원: 해당 트랙의 교육과정 순서에서 `mastered`가 아닌 첫 단원. 진단이 다루지 않는 단원은 `new`로 본다. 모든 대상 단원이 `mastered`이면 진단 범위 다음 단원.

### `GET /api/assessments/{assessment_id}/latest`
가장 최근 응시 결과(위 submit 응답과 같은 형식). 없으면 404.

## 노트

### `GET /api/notes/{target_id}` / `PUT /api/notes/{target_id}`
단원·강의·문제 ID에 붙는 개인 메모 하나. GET → `{"target_id", "body": string, "updated_at": string | null}`(없으면 빈 body). PUT 요청 `{"body": "..."}`.

## 백업과 복원

### `GET /api/backup/export`
학습자 데이터 전체를 JSON 파일로 내려받는다(`Content-Disposition: attachment; filename="devacademy-backup-<UTC시각>.json"`).
```ts
{
  format: "devacademy-backup"; schema_version: number; app_version: string; created_at: string;
  counts: Record<string, number>;       // 테이블별 행 수
  checksum: string;                     // data를 정규화(JSON, 키 정렬, UTF-8)한 바이트의 SHA-256
  data: Record<string, object[]>;       // 테이블 이름 → 행 목록
}
```

### `POST /api/backup/restore`
요청 본문은 export가 만든 JSON 그대로. 형식, `schema_version`, `checksum`을 검증한 뒤 **현재 학습자 데이터를 전부 대체**한다. 대체 전에 현재 데이터를 `data/backups/pre-restore-<UTC시각>.json`으로 자동 저장한다. 하나의 트랜잭션으로 수행하며 실패하면 기존 데이터가 그대로 남는다.
응답 `{"restored": Record<string, number>, "checksum_ok": true, "safety_backup": "pre-restore-….json"}`. 검증 실패는 400 `bad_request`.

### `GET /api/backup/status`
`{"counts": Record<string, number>, "db_path": string, "schema_version": number, "last_export_at": string | null}`

## 관리

### `POST /api/admin/reload-content`
콘텐츠 디렉터리를 다시 읽는다. 응답은 `/api/health`의 `content`와 같다.

## 구현 세부 (계약의 보완)

위 계약을 구현하면서 확정한 해석이다. 본문과 어긋나 보이면 이 절이 우선한다.

### 값의 범위와 표기
- `UnitProgress.mastery_parts`의 각 값은 0~1의 비율이고 미측정은 `null`이다. `mastery`는 0~100이며 소수 한 자리로 반올림한다.
- 제출 응답과 문제 조회의 `best_score`는 집계된 제출이 없으면 0(조회에서는 `null`)이다.
- 검색 결과의 `score`는 정렬용 상대 가중치다(제목 10, 요약 4, 본문 1). 검색 대상에는 계획만 있는 단원·강의·문제도 `available: false`로 포함되고, 문제는 명세와 함께 학습 목표도 검색한다.

### 목록의 구성
- 제작된 단원의 `GET /api/units/{id}`는 제작된 강의·문제를 먼저, 계획에만 있는 항목을 `available: false`로 뒤에 나열한다.
- 프로젝트와 보충 교재의 `available`은 `content/projects/<ID>`, `content/supplements/<ID>` 디렉터리가 있을 때만 `true`다(Milestone 1에서는 모두 `false`).

### 문제
- 실행·제출 요청의 파일 중 편집 대상이 아닌 경로는 무시하고 읽기 전용 제공 파일은 원본으로 대체한다. 초안 저장(`PUT /draft`)은 편집 대상이 아닌 경로에 400을 돌려준다. 경로 중복, `..`·절대 경로, 파일 40개 초과, 파일 256KB 초과도 400이다.
- `GET /api/submissions/{id}`의 `files`에는 편집 대상 파일만 들어 있다.
- 채점 결과가 `internal_error`인 제출은 이력에 남지만 `status`, `attempts`, `best_score`에 반영하지 않는다.
- 가림 규칙 추가: 평가 테스트와 함께 컴파일하다 실패한 경우(`compile.stage: "tests"`) 컴파일러 출력 중 평가 테스트 파일을 가리키는 진단 블록은 안내 문구 한 줄로 대체한다. 평가 테스트의 소스 줄이 오류 메시지에 인용되어 새어 나가는 것을 막기 위해서다. `message`에도 같은 처리를 한다.
- 힌트: `level`이 1~3 밖이면 400, 문제의 힌트 수를 넘으면 404, 앞 단계를 열지 않았으면 409.
- 해설(`GET /solution`): 퀴즈의 `quiz_answers[]`는 정답 열람용이므로 `given`은 `null`, `correct`는 항상 `false`다. `mutants`는 채점 방식과 무관하게 문제의 모든 변이를 담는다.
- `rubric` 방식: 제출은 시도로 집계한다. 루브릭 항목을 모두 체크하면 `passed`이고 점수는 체크 비율이다. 첫 제출 뒤 해설이 열린다.

### 강의, 메모, 상태
- `POST /api/lessons/{id}/complete`에 `{"completed": false}`를 보내면 완료를 취소한다.
- `POST /api/examples/{id}/run`은 본문 없이 호출할 수 있다.
- 메모는 알려진 단원·강의·문제 ID에만 붙일 수 있다(그 외 404). `PUT` 응답에도 `target_id`와 `body`가 들어 있다.
- `/api/health`의 `runner`에는 `docker`(데몬 버전), `warning`, `error` 같은 추가 키가 올 수 있다.
- 실행 환경 가용성 확인은 10초간 캐시한다. 그 사이 Docker가 내려가면 503 대신 200과 `internal_error` 결과가 올 수 있다.

### 진단과 추천
- 진단 결과의 `mastered`, `review`, `new` 목록에는 문항이 있었던 단원만 들어간다. 대상 단원이 모두 `mastered`이면 진단 범위 다음 단원이, 다음 단원이 없으면 트랙의 마지막 단원이 `start_unit`이다.
- 추천 순서: 단원은 권장 주차, Java 우선, 트랙 내 순서로 정렬한다. 트랙의 진단 시작 단원보다 앞선 단원은 건너뛴다. 시작 단원이 아직 제작되지 않았으면 그 뒤의 제작된 단원에서, 없으면 제작된 단원 전체에서 첫 미완료 항목을 권한다. "완료"는 강의는 완료 표시, 문제는 통과, 단원 학습 후 평가는 1회 이상 응시다.

### 백업
- `checksum`은 `json.dumps(data, sort_keys=True, ensure_ascii=False, separators=(",", ":"))`를 UTF-8로 인코딩한 바이트의 SHA-256(16진수 소문자)이다.
- 복원 본문은 원시 JSON으로 읽으므로 모든 검증 실패가 422가 아니라 400이다. 알 수 없는 테이블·열, `counts` 불일치도 거부한다.
- `learner.db`의 스키마 버전이 프로그램이 지원하는 버전보다 높으면 서버는 시작을 거부한다(데이터 손상 방지).

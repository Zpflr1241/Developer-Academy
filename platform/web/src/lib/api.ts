// docs/API.md의 HTTP 계약을 그대로 옮긴 타입과 호출 함수.
// 브라우저는 상대 경로 /api/... 만 호출한다(next.config.ts의 rewrites가 백엔드로 전달).

// ---------- 공통 타입 ----------
export type Track = "java" | "rust";
export type ExerciseType = "implementation" | "concept" | "debugging" | "algorithm" | "review" | "testing";
export type GradingMode = "stdio" | "unit_test" | "test_quality" | "quiz" | "rubric";
export type ItemStatus = "not_started" | "in_progress" | "completed";
export type ExerciseStatus = "not_started" | "attempted" | "passed";
export type FileEntry = { path: string; content: string };

export type MasteryParts = {
  practice: number | null;
  assessment: number | null;
  independent: number | null;
  review: number | null;
};

export type UnitProgress = {
  lessons_done: number;
  lessons_total: number;
  exercises_passed: number;
  exercises_total: number;
  mastery: number | null;
  mastery_parts: MasteryParts;
  status: ItemStatus;
};

export type UnitSummary = {
  id: string;
  track: Track;
  order: number;
  title: string;
  summary: string;
  prerequisites: string[];
  weeks: number[];
  planned_lessons: number;
  planned_exercises: number;
  available: boolean;
  progress: UnitProgress;
};

export type TestResult = {
  id: string;
  name: string;
  group: "public" | "hidden";
  status: "passed" | "failed" | "error" | "timeout" | "skipped";
  message: string;
  duration_ms: number;
  stdin?: string;
  expected?: string;
  actual?: string;
};

export type GradeResult = {
  status: "passed" | "failed" | "compile_error" | "timeout" | "internal_error";
  score: number;
  passed: number;
  total: number;
  compile: { ok: boolean; output: string; stage: "source" | "tests" | null };
  tests: TestResult[];
  static_checks: { id: string; description: string; passed: boolean; detail: string }[];
  mutants: { id: string; description: string | null; killed: boolean }[];
  message: string;
  scope: "all" | "public";
  duration_ms: number;
  runner: { mode: string | null; image: string | null };
};

export type RunResult = {
  status: "ok" | "compile_error" | "runtime_error" | "timeout" | "internal_error";
  compile: { ok: boolean; output: string };
  stdout: string;
  stderr: string;
  exit_code: number | null;
  timed_out: boolean;
  truncated: boolean;
  message: string;
  duration_ms: number;
  runner: { mode: string | null; image: string | null };
};

export type QuizQuestionPublic = {
  id: string;
  type: "single" | "multi" | "text";
  prompt: string;
  options?: { id: string; text: string }[];
  unit?: string;
  concept?: string;
  level?: number;
};
export type QuizAnswers = Record<string, string | string[]>;
export type QuizQuestionResult = {
  id: string;
  correct: boolean;
  given: string | string[] | null;
  answer: string[];
  explanation: string;
  unit?: string | null;
  concept?: string | null;
};

// ---------- 상태 ----------
export type Health = {
  status: string;
  version: string;
  runner: {
    mode: string | null;
    available: boolean;
    isolated: boolean;
    images: Record<string, boolean>;
    // 서버가 추가로 보낼 수 있는 키
    docker?: string | null;
    warning?: string | null;
    error?: string | null;
  };
  content: ContentStats;
};
export type ContentStats = {
  units_available: number;
  units_planned: number;
  lessons: number;
  exercises: number;
  exercises_planned: number;
  load_errors: number;
};

// ---------- 교육과정 ----------
export type Curriculum = {
  title: string;
  tracks: { id: Track; title: string; description: string; units: UnitSummary[] }[];
  edges: { from: string; to: string }[];
  schedule: { week: number; focus: string; items: string[] }[];
  projects: {
    id: string;
    track: Track;
    title: string;
    summary: string;
    prerequisites: string[];
    level: number;
    design_first: boolean;
    available: boolean;
  }[];
  assessments: { id: string; kind: string; track: string; title: string; covers: string[]; available: boolean }[];
  supplements: { id: string; title: string; summary: string; category: string; available: boolean }[];
  totals: { exercises_planned: number; exercises_available: number; lessons_planned: number; lessons_available: number };
};

export type UnitDetail = UnitSummary & {
  objectives: string[];
  lessons: {
    id: string;
    title: string;
    summary: string;
    order: number;
    estimated_minutes: number | null;
    available: boolean;
    completed: boolean;
  }[];
  exercises: {
    id: string;
    title: string;
    type: ExerciseType;
    level: number;
    estimated_minutes: number;
    grading_mode: string;
    available: boolean;
    status: ExerciseStatus;
    best_score: number | null;
  }[];
  assessments: { id: string; kind: "unit_pre" | "unit_post"; title: string; available: boolean; last_score: number | null }[];
  prerequisite_units: { id: string; title: string; available: boolean; status: ItemStatus }[];
  next_units: { id: string; title: string }[];
};

// ---------- 이론 교재 ----------
export type RefItem = { id: string; kind: "unit" | "lesson" | "exercise"; title: string; available: boolean };
export type NavLink = { id: string; title: string } | null;

export type LessonExample = {
  id: string;
  title: string;
  kind: "runnable" | "compile_error" | "runtime_error";
  language: Track;
  files: FileEntry[];
  stdin: string;
  expected: { stdout?: string; error_contains?: string[]; stdout_contains?: string[] };
};

export type Lesson = {
  id: string;
  unit: string;
  unit_title: string;
  title: string;
  order: number;
  summary: string;
  objectives: string[];
  estimated_minutes: number;
  prerequisites: RefItem[];
  related_exercises: { id: string; title: string; available: boolean; status: ExerciseStatus }[];
  references: { title: string; url: string }[];
  body_markdown: string;
  examples: Record<string, LessonExample>;
  prev: NavLink;
  next: NavLink;
  completed: boolean;
  completed_at: string | null;
};

export type SearchResponse = {
  query: string;
  total: number;
  results: {
    kind: "lesson" | "exercise" | "unit";
    id: string;
    title: string;
    unit: string;
    unit_title: string;
    snippet: string;
    available: boolean;
    score: number;
  }[];
};

// ---------- 실습 문제 ----------
export type PublicTest = {
  name: string;
  kind: "file" | "case";
  path?: string;
  content?: string;
  stdin?: string;
  expected?: string;
};

export type Exercise = {
  id: string;
  title: string;
  language: Track;
  unit: string;
  unit_title: string;
  type: ExerciseType;
  level: number;
  estimated_minutes: number;
  tags: string[];
  objectives: string[];
  prerequisites: RefItem[];
  related_lessons: { id: string; title: string; available: boolean }[];
  grading: {
    mode: GradingMode;
    pass_score: number;
    static_checks: { id: string; description: string }[];
    rubric: { id: string; description: string; checked: boolean }[];
  };
  limits: { compile_timeout_s: number; run_timeout_s: number; memory_mb: number };
  statement_markdown: string;
  starter: { state: "incomplete" | "compile_error" | "buggy" | "passing" | "none"; files: FileEntry[] };
  readonly_files: FileEntry[];
  public_tests: PublicTest[];
  quiz: { questions: QuizQuestionPublic[] } | null;
  hints: { total: number; opened: number[] };
  draft: { files: FileEntry[]; updated_at: string } | null;
  status: ExerciseStatus;
  best_score: number | null;
  attempts: number;
  solution_unlocked: boolean;
  prev: NavLink;
  next: NavLink;
};

export type RunResponse = { kind: "program"; result: RunResult } | { kind: "tests"; result: GradeResult };

export type QuizOutcome = {
  status: "passed" | "failed";
  score: number;
  passed: number;
  total: number;
  questions: QuizQuestionResult[];
};

export type SubmitResponse = {
  submission_id: number;
  created_at: string;
  result: GradeResult | null;
  quiz: QuizOutcome | null;
  status: ExerciseStatus;
  best_score: number;
  first_pass: boolean;
  hints_used: number;
  solution_unlocked: boolean;
};

export type SubmissionSummary = {
  id: number;
  created_at: string;
  status: string;
  score: number;
  passed: number;
  total: number;
};

export type SubmissionDetail = {
  id: number;
  exercise_id: string;
  created_at: string;
  files: FileEntry[];
  answers: QuizAnswers | null;
  result: GradeResult | null;
  quiz: QuizOutcome | null;
};

export type HintOpenResponse = { level: number; markdown: string; opened: number[]; total: number };
export type HintsResponse = { total: number; opened: { level: number; markdown: string }[] };

export type Solution = {
  files: FileEntry[];
  explanation_markdown: string;
  wrong_answers_markdown: string;
  quiz_answers: QuizQuestionResult[] | null;
  mutants: { id: string; description: string }[];
};

export type ExampleRunResponse = {
  result: RunResult;
  expected: LessonExample["expected"];
  matches_expected: boolean;
};

// ---------- 진도와 추천 ----------
export type Recommendation = {
  kind: "diagnostic" | "lesson" | "exercise" | "assessment" | "none";
  id: string | null;
  title: string;
  reason: string;
  unit: string | null;
};

export type Progress = {
  summary: {
    lessons_done: number;
    lessons_available: number;
    exercises_passed: number;
    exercises_available: number;
    exercises_planned: number;
    submissions: number;
    hints_opened: number;
    independent_solves: number;
    last_activity_at: string | null;
  };
  units: { id: string; title: string; track: Track; available: boolean; progress: UnitProgress }[];
  recent: { kind: "lesson" | "exercise" | "assessment"; id: string; title: string; at: string; detail: string }[];
  next: Recommendation;
};

// ---------- 평가 ----------
export type AssessmentListItem = {
  id: string;
  kind: string;
  title: string;
  description: string;
  track: string;
  unit: string | null;
  questions: number;
  attempts: number;
  last_score: number | null;
  last_attempt_at: string | null;
};

export type Assessment = {
  id: string;
  kind: string;
  title: string;
  description: string;
  track: string;
  unit: string | null;
  covers: string[];
  time_limit_minutes: number | null;
  questions: QuizQuestionPublic[];
};

export type DiagnosticRecommendation = {
  track: Track;
  start_unit: string;
  start_unit_title: string;
  start_unit_available: boolean;
  mastered: string[];
  review: string[];
  new: string[];
  reason: string;
};

export type AssessmentResult = {
  attempt_id: number;
  created_at: string;
  score: number;
  passed: number;
  total: number;
  questions: QuizQuestionResult[];
  per_unit: {
    unit: string;
    title: string;
    correct: number;
    total: number;
    ratio: number;
    classification: "mastered" | "review" | "new";
  }[];
  recommendation: DiagnosticRecommendation | null;
};

// ---------- 노트, 백업 ----------
export type Note = { target_id: string; body: string; updated_at: string | null };

export type BackupStatus = {
  counts: Record<string, number>;
  db_path: string;
  schema_version: number;
  last_export_at: string | null;
};

export type BackupFile = {
  format: "devacademy-backup";
  schema_version: number;
  app_version: string;
  created_at: string;
  counts: Record<string, number>;
  checksum: string;
  data: Record<string, object[]>;
};

export type RestoreResponse = {
  restored: Record<string, number>;
  checksum_ok: boolean;
  safety_backup: string;
};

// ---------- 호출 ----------
export class ApiError extends Error {
  readonly status: number;
  readonly code: string;
  constructor(status: number, code: string, message: string) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.code = code;
  }
}

/** 오류 응답 본문에서 표시할 메시지를 뽑는다. {"detail": {"code", "message"}} 형식 외에 FastAPI 422 배열도 처리한다. */
export function parseErrorBody(status: number, body: unknown): { code: string; message: string } {
  const fallback = { code: `http_${status}`, message: `요청이 실패했다 (HTTP ${status}).` };
  if (!body || typeof body !== "object") return fallback;
  const detail = (body as { detail?: unknown }).detail;
  if (typeof detail === "string") return { code: fallback.code, message: detail };
  if (Array.isArray(detail)) {
    const parts = detail
      .map((d) => {
        if (d && typeof d === "object") {
          const loc = Array.isArray((d as { loc?: unknown }).loc) ? ((d as { loc: unknown[] }).loc.join(".")) : "";
          const msg = String((d as { msg?: unknown }).msg ?? "");
          return loc ? `${loc}: ${msg}` : msg;
        }
        return String(d);
      })
      .filter(Boolean);
    return { code: "validation_error", message: parts.length ? `요청 형식 오류: ${parts.join("; ")}` : fallback.message };
  }
  if (detail && typeof detail === "object") {
    const d = detail as { code?: unknown; message?: unknown };
    return {
      code: typeof d.code === "string" ? d.code : fallback.code,
      message: typeof d.message === "string" && d.message ? d.message : fallback.message,
    };
  }
  return fallback;
}

export async function apiFetch<T>(path: string, init?: RequestInit & { json?: unknown }): Promise<T> {
  const { json, headers, ...rest } = init ?? {};
  let res: Response;
  try {
    res = await fetch(path, {
      ...rest,
      headers: {
        Accept: "application/json",
        ...(json !== undefined ? { "Content-Type": "application/json" } : {}),
        ...headers,
      },
      body: json !== undefined ? JSON.stringify(json) : rest.body,
      cache: "no-store",
    });
  } catch {
    throw new ApiError(0, "network_error", "백엔드 서버에 연결할 수 없다. 서버가 실행 중인지 확인한다.");
  }
  const text = await res.text();
  let body: unknown = null;
  if (text) {
    try {
      body = JSON.parse(text);
    } catch {
      body = null;
    }
  }
  if (!res.ok) {
    if (res.status >= 500 && body === null) {
      throw new ApiError(res.status, "proxy_error", `백엔드 응답을 받지 못했다 (HTTP ${res.status}). 서버 상태를 확인한다.`);
    }
    const { code, message } = parseErrorBody(res.status, body);
    throw new ApiError(res.status, code, message);
  }
  return body as T;
}

const enc = encodeURIComponent;

export const api = {
  health: () => apiFetch<Health>("/api/health"),
  curriculum: () => apiFetch<Curriculum>("/api/curriculum"),
  unit: (id: string) => apiFetch<UnitDetail>(`/api/units/${enc(id)}`),
  lesson: (id: string) => apiFetch<Lesson>(`/api/lessons/${enc(id)}`),
  setLessonComplete: (id: string, completed: boolean) =>
    apiFetch<{ id: string; completed: boolean; completed_at: string | null }>(`/api/lessons/${enc(id)}/complete`, {
      method: "POST",
      json: { completed },
    }),
  search: (q: string, limit = 20) => apiFetch<SearchResponse>(`/api/search?q=${enc(q)}&limit=${limit}`),

  exercise: (id: string) => apiFetch<Exercise>(`/api/exercises/${enc(id)}`),
  saveDraft: (id: string, files: FileEntry[]) =>
    apiFetch<{ updated_at: string }>(`/api/exercises/${enc(id)}/draft`, { method: "PUT", json: { files } }),
  deleteDraft: (id: string) => apiFetch<{ deleted: boolean }>(`/api/exercises/${enc(id)}/draft`, { method: "DELETE" }),
  run: (id: string, files: FileEntry[], stdin?: string) =>
    apiFetch<RunResponse>(`/api/exercises/${enc(id)}/run`, {
      method: "POST",
      json: stdin === undefined ? { files } : { files, stdin },
    }),
  submitCode: (id: string, files: FileEntry[]) =>
    apiFetch<SubmitResponse>(`/api/exercises/${enc(id)}/submit`, { method: "POST", json: { files } }),
  submitQuiz: (id: string, answers: QuizAnswers) =>
    apiFetch<SubmitResponse>(`/api/exercises/${enc(id)}/submit`, { method: "POST", json: { answers } }),
  submissions: (id: string) => apiFetch<{ items: SubmissionSummary[] }>(`/api/exercises/${enc(id)}/submissions`),
  submission: (submissionId: number) => apiFetch<SubmissionDetail>(`/api/submissions/${submissionId}`),
  openHint: (id: string, level: number) =>
    apiFetch<HintOpenResponse>(`/api/exercises/${enc(id)}/hints/${level}/open`, { method: "POST" }),
  hints: (id: string) => apiFetch<HintsResponse>(`/api/exercises/${enc(id)}/hints`),
  unlockSolution: (id: string) =>
    apiFetch<{ solution_unlocked: boolean }>(`/api/exercises/${enc(id)}/solution/unlock`, {
      method: "POST",
      json: { confirm: true },
    }),
  solution: (id: string) => apiFetch<Solution>(`/api/exercises/${enc(id)}/solution`),
  saveRubric: (id: string, checked: string[]) =>
    apiFetch<{ rubric: { id: string; description: string; checked: boolean }[] }>(`/api/exercises/${enc(id)}/rubric`, {
      method: "PUT",
      json: { checked },
    }),

  runExample: (exampleId: string, body: { files?: FileEntry[]; stdin?: string } = {}) =>
    apiFetch<ExampleRunResponse>(`/api/examples/${enc(exampleId)}/run`, { method: "POST", json: body }),

  progress: () => apiFetch<Progress>("/api/progress"),
  recommendation: () => apiFetch<Recommendation>("/api/recommendation"),

  assessments: () => apiFetch<{ items: AssessmentListItem[] }>("/api/assessments"),
  assessment: (id: string) => apiFetch<Assessment>(`/api/assessments/${enc(id)}`),
  submitAssessment: (id: string, answers: QuizAnswers) =>
    apiFetch<AssessmentResult>(`/api/assessments/${enc(id)}/submit`, { method: "POST", json: { answers } }),
  latestAssessment: (id: string) => apiFetch<AssessmentResult>(`/api/assessments/${enc(id)}/latest`),

  note: (targetId: string) => apiFetch<Note>(`/api/notes/${enc(targetId)}`),
  saveNote: (targetId: string, body: string) =>
    apiFetch<Note>(`/api/notes/${enc(targetId)}`, { method: "PUT", json: { body } }),

  backupStatus: () => apiFetch<BackupStatus>("/api/backup/status"),
  restoreBackup: (raw: string) =>
    apiFetch<RestoreResponse>("/api/backup/restore", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: raw,
    }),
};

export const BACKUP_EXPORT_URL = "/api/backup/export";

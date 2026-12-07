// 상태 값 → 한국어 라벨과 색조(tone) 매핑 (단위 테스트 대상).
// 색만으로 상태를 구분하지 않도록 항상 텍스트 라벨과 함께 쓴다.

export type Tone = "success" | "danger" | "warning" | "neutral" | "info";
export type StatusLabel = { label: string; tone: Tone };

const GRADE: Record<string, StatusLabel> = {
  passed: { label: "통과", tone: "success" },
  failed: { label: "실패", tone: "danger" },
  compile_error: { label: "컴파일 오류", tone: "danger" },
  timeout: { label: "시간 초과", tone: "warning" },
  internal_error: { label: "내부 오류", tone: "warning" },
};

const TEST: Record<string, StatusLabel> = {
  passed: { label: "통과", tone: "success" },
  failed: { label: "실패", tone: "danger" },
  error: { label: "오류", tone: "danger" },
  timeout: { label: "시간 초과", tone: "warning" },
  skipped: { label: "건너뜀", tone: "neutral" },
};

const RUN: Record<string, StatusLabel> = {
  ok: { label: "정상 종료", tone: "success" },
  compile_error: { label: "컴파일 오류", tone: "danger" },
  runtime_error: { label: "실행 오류", tone: "danger" },
  timeout: { label: "시간 초과", tone: "warning" },
  internal_error: { label: "내부 오류", tone: "warning" },
};

const EXERCISE_STATUS: Record<string, StatusLabel> = {
  not_started: { label: "시작 전", tone: "neutral" },
  attempted: { label: "시도함", tone: "warning" },
  passed: { label: "통과", tone: "success" },
};

const ITEM_STATUS: Record<string, StatusLabel> = {
  not_started: { label: "시작 전", tone: "neutral" },
  in_progress: { label: "진행 중", tone: "info" },
  completed: { label: "완료", tone: "success" },
};

const CLASSIFICATION: Record<string, StatusLabel> = {
  mastered: { label: "이미 이해", tone: "success" },
  review: { label: "복습 필요", tone: "warning" },
  new: { label: "신규 학습", tone: "info" },
};

function pick(map: Record<string, StatusLabel>, key: string | null | undefined): StatusLabel {
  if (key && map[key]) return map[key];
  return { label: key ? `알 수 없음(${key})` : "알 수 없음", tone: "neutral" };
}

export const gradeStatus = (s: string | null | undefined) => pick(GRADE, s);
export const testStatus = (s: string | null | undefined) => pick(TEST, s);
export const runStatus = (s: string | null | undefined) => pick(RUN, s);
export const exerciseStatus = (s: string | null | undefined) => pick(EXERCISE_STATUS, s);
export const itemStatus = (s: string | null | undefined) => pick(ITEM_STATUS, s);
export const classification = (s: string | null | undefined) => pick(CLASSIFICATION, s);

export const EXERCISE_TYPE_LABEL: Record<string, string> = {
  implementation: "구현",
  concept: "개념",
  debugging: "디버깅",
  algorithm: "알고리즘",
  review: "코드 리뷰",
  testing: "테스트 작성",
};

export const GRADING_MODE_LABEL: Record<string, string> = {
  stdio: "표준 입출력",
  unit_test: "단위 테스트",
  test_quality: "테스트 품질",
  quiz: "퀴즈",
  rubric: "자가 점검",
};

export const TRACK_LABEL: Record<string, string> = { java: "Java", rust: "Rust" };

export const ASSESSMENT_KIND_LABEL: Record<string, string> = {
  diagnostic: "진단 평가",
  unit_pre: "단원 사전 평가",
  unit_post: "단원 사후 평가",
  cumulative: "누적 평가",
  review: "복습 평가",
};

export const EXAMPLE_KIND_LABEL: Record<string, string> = {
  runnable: "실행 예제",
  compile_error: "컴파일 오류 예제",
  runtime_error: "실행 오류 예제",
};

export const RECOMMENDATION_KIND_LABEL: Record<string, string> = {
  diagnostic: "진단 평가",
  lesson: "강의",
  exercise: "실습 문제",
  assessment: "단원 평가",
  none: "추천 없음",
};

export const SEARCH_KIND_LABEL: Record<string, string> = {
  lesson: "강의",
  exercise: "문제",
  unit: "단원",
};

export const RECENT_KIND_LABEL: Record<string, string> = {
  lesson: "강의",
  exercise: "문제",
  assessment: "평가",
};

export const MASTERY_PARTS: { key: "practice" | "assessment" | "independent" | "review"; label: string; short: string; weight: number }[] = [
  { key: "practice", label: "실습 문제 해결", short: "실습", weight: 40 },
  { key: "assessment", label: "단원 평가", short: "평가", weight: 25 },
  { key: "independent", label: "힌트 없는 독립 해결", short: "독립", weight: 20 },
  { key: "review", label: "누적 복습", short: "복습", weight: 15 },
];

/** 추천 항목의 앱 내 경로. 대상이 없으면 null. */
export function recommendationHref(kind: string, id: string | null): string | null {
  if (!id) return null;
  switch (kind) {
    case "diagnostic":
    case "assessment":
      return `/assessments/${encodeURIComponent(id)}`;
    case "lesson":
      return `/lessons/${encodeURIComponent(id)}`;
    case "exercise":
      return `/exercises/${encodeURIComponent(id)}`;
    default:
      return null;
  }
}

/** 0~1 또는 0~100 값을 백분율 문자열로. null이면 "미측정". */
export function formatPercent(value: number | null | undefined, scale: 1 | 100 = 100): string {
  if (value === null || value === undefined || Number.isNaN(value)) return "미측정";
  // mastery는 0~100(소수 한 자리), mastery_parts·비율은 0~1로 온다.
  const pct = scale === 1 ? value * 100 : value;
  return `${Math.round(pct * 10) / 10}%`;
}

export function formatDateTime(iso: string | null | undefined): string {
  if (!iso) return "-";
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  const pad = (n: number) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`;
}

export function formatDuration(ms: number | null | undefined): string {
  if (ms === null || ms === undefined) return "-";
  if (ms < 1000) return `${Math.round(ms)}ms`;
  return `${(ms / 1000).toFixed(ms < 10_000 ? 2 : 1)}초`;
}

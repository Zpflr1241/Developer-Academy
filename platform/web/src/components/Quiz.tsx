"use client";

import type { QuizAnswers, QuizQuestionPublic, QuizQuestionResult } from "@/lib/api";
import { InlineMarkdown, Markdown } from "./Markdown";
import { Badge, StatusBadge, cx } from "./ui";

const TYPE_LABEL: Record<string, string> = { single: "하나 선택", multi: "모두 선택", text: "단답" };

/** 응답하지 않은 문항 수. text는 공백만 있으면 미응답, multi는 하나도 고르지 않으면 미응답. */
export function countUnanswered(questions: QuizQuestionPublic[], answers: QuizAnswers): number {
  return questions.filter((q) => {
    const a = answers[q.id];
    if (a === undefined) return true;
    if (Array.isArray(a)) return a.length === 0;
    return a.trim() === "";
  }).length;
}

/** 서버에 보낼 응답: 미응답 문항은 제외한다. */
export function cleanAnswers(questions: QuizQuestionPublic[], answers: QuizAnswers): QuizAnswers {
  const out: QuizAnswers = {};
  for (const q of questions) {
    const a = answers[q.id];
    if (a === undefined) continue;
    if (Array.isArray(a)) {
      if (a.length) out[q.id] = a;
    } else if (a.trim() !== "") {
      out[q.id] = a;
    }
  }
  return out;
}

function Question({
  q,
  index,
  value,
  onChange,
  disabled,
  result,
}: {
  q: QuizQuestionPublic;
  index: number;
  value: string | string[] | undefined;
  onChange: (v: string | string[]) => void;
  disabled?: boolean;
  result?: QuizQuestionResult;
}) {
  const name = `q-${q.id}`;
  const answered = Array.isArray(value) ? value.length > 0 : !!value && value.trim() !== "";
  return (
    <fieldset
      className={cx(
        "rounded-lg border bg-surface p-4",
        result ? (result.correct ? "border-success/50" : "border-danger/50") : "border-border",
      )}
      data-testid={`quiz-question-${q.id}`}
      data-answered={answered ? "true" : "false"}
    >
      <legend className="sr-only">문항 {index + 1}</legend>
      <div className="mb-2 flex flex-wrap items-center gap-2 text-xs text-muted">
        <span className="font-semibold text-fg">문항 {index + 1}</span>
        <Badge>{TYPE_LABEL[q.type] ?? q.type}</Badge>
        {q.concept ? <span>{q.concept}</span> : null}
        {q.unit ? <span className="font-mono">{q.unit}</span> : null}
        {result ? (
          <StatusBadge
            status={result.correct ? { label: "정답", tone: "success" } : { label: "오답", tone: "danger" }}
            data-testid={`quiz-verdict-${q.id}`}
            className="ml-auto"
          />
        ) : !answered ? (
          <span className="ml-auto text-warning">미응답</span>
        ) : null}
      </div>
      <Markdown compact>{q.prompt}</Markdown>
      <div className="mt-3">
        {q.type === "text" ? (
          <>
            <label htmlFor={name} className="mb-1 block text-xs text-muted">
              답 (출력이라면 줄바꿈까지 그대로 입력한다)
            </label>
            <textarea
              id={name}
              value={typeof value === "string" ? value : ""}
              onChange={(e) => onChange(e.target.value)}
              disabled={disabled}
              rows={3}
              spellCheck={false}
              className="w-full resize-y rounded-md border border-border-strong bg-bg p-2 font-mono text-sm"
              data-testid={`quiz-input-${q.id}`}
            />
          </>
        ) : (
          <div className="space-y-1.5" role={q.type === "single" ? "radiogroup" : "group"}>
            {(q.options ?? []).map((o) => {
              const checked = q.type === "single" ? value === o.id : Array.isArray(value) && value.includes(o.id);
              const isAnswer = result?.answer.includes(o.id);
              return (
                <label
                  key={o.id}
                  className={cx(
                    "flex cursor-pointer items-start gap-2.5 rounded-md border px-3 py-2 text-sm",
                    checked ? "border-accent bg-accent-soft" : "border-border hover:bg-surface-2",
                    result && isAnswer && "outline outline-1 outline-success",
                    disabled && "cursor-default",
                  )}
                >
                  <input
                    type={q.type === "single" ? "radio" : "checkbox"}
                    name={name}
                    value={o.id}
                    checked={checked}
                    disabled={disabled}
                    className="mt-1 accent-[var(--accent)]"
                    data-testid={`quiz-option-${q.id}-${o.id}`}
                    onChange={(e) => {
                      if (q.type === "single") onChange(o.id);
                      else {
                        const cur = Array.isArray(value) ? value : [];
                        onChange(e.target.checked ? [...cur, o.id].sort() : cur.filter((x) => x !== o.id));
                      }
                    }}
                  />
                  <span className="font-mono text-xs text-muted">{o.id}</span>
                  <span className="min-w-0 flex-1">
                    <InlineMarkdown>{o.text}</InlineMarkdown>
                  </span>
                  {result && isAnswer ? <span className="shrink-0 text-xs font-medium text-success">정답</span> : null}
                </label>
              );
            })}
          </div>
        )}
      </div>
      {result ? <ResultDetail q={q} r={result} /> : null}
    </fieldset>
  );
}

function show(v: string | string[] | null): string {
  if (v === null || v === undefined) return "(미응답)";
  if (Array.isArray(v)) return v.length ? v.join(", ") : "(미응답)";
  return v === "" ? "(미응답)" : v;
}

function ResultDetail({ q, r }: { q: QuizQuestionPublic; r: QuizQuestionResult }) {
  return (
    <div className="mt-3 space-y-2 border-t border-border pt-3 text-sm" data-testid={`quiz-feedback-${q.id}`}>
      <div className="grid gap-2 md:grid-cols-2">
        <div>
          <div className="text-xs text-muted">내 답</div>
          <pre className="output-block">{show(r.given)}</pre>
        </div>
        <div>
          <div className="text-xs text-muted">정답</div>
          <pre className="output-block">{r.answer.join(q.type === "text" ? "\n또는\n" : ", ")}</pre>
        </div>
      </div>
      {r.explanation ? (
        <div>
          <div className="text-xs text-muted">해설</div>
          <Markdown compact>{r.explanation}</Markdown>
        </div>
      ) : null}
    </div>
  );
}

/** 퀴즈·평가 공통 문항 목록. results가 있으면 문항별 정오와 해설을 함께 보여 준다. */
export function QuizQuestions({
  questions,
  answers,
  onChange,
  results,
  disabled,
}: {
  questions: QuizQuestionPublic[];
  answers: QuizAnswers;
  onChange: (next: QuizAnswers) => void;
  results?: QuizQuestionResult[] | null;
  disabled?: boolean;
}) {
  const byId = new Map((results ?? []).map((r) => [r.id, r]));
  return (
    <div className="space-y-4">
      {questions.map((q, i) => (
        <Question
          key={q.id}
          q={q}
          index={i}
          value={answers[q.id]}
          disabled={disabled}
          result={byId.get(q.id)}
          onChange={(v) => onChange({ ...answers, [q.id]: v })}
        />
      ))}
    </div>
  );
}

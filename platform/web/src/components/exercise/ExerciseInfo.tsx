"use client";

import Link from "next/link";
import { useState } from "react";
import { ApiError, api, type Exercise } from "@/lib/api";
import { codeBlock, languageForPath } from "@/lib/markdown";
import { EXERCISE_TYPE_LABEL, GRADING_MODE_LABEL, TRACK_LABEL, exerciseStatus } from "@/lib/labels";
import { Markdown } from "../Markdown";
import { Badge, Button, ContentLink, EmptyState, StatusBadge } from "../ui";

export type ExerciseLive = {
  status: Exercise["status"];
  best_score: number | null;
  attempts: number;
  solution_unlocked: boolean;
};

export function ExerciseHeader({ ex, live }: { ex: Exercise; live: ExerciseLive }) {
  return (
    <header className="mb-3">
      <div className="flex flex-wrap items-center gap-x-2 gap-y-1 text-xs text-muted">
        <Link href={`/units/${ex.unit}`} className="hover:underline">
          <span className="font-mono">{ex.unit}</span> {ex.unit_title}
        </Link>
        <span aria-hidden="true">/</span>
        <span className="font-mono">{ex.id}</span>
        <span className="ml-auto flex gap-2">
          {ex.prev ? (
            <Link href={`/exercises/${ex.prev.id}`} className="hover:underline" title={ex.prev.title}>
              이전 문제
            </Link>
          ) : null}
          {ex.next ? (
            <Link href={`/exercises/${ex.next.id}`} className="hover:underline" title={ex.next.title}>
              다음 문제
            </Link>
          ) : null}
        </span>
      </div>
      <h1 className="mt-1 text-xl font-bold tracking-tight">{ex.title}</h1>
      <div className="mt-2 flex flex-wrap items-center gap-1.5 text-xs">
        <StatusBadge status={exerciseStatus(live.status)} data-testid="exercise-status" />
        <Badge>{TRACK_LABEL[ex.language] ?? ex.language}</Badge>
        <Badge>{EXERCISE_TYPE_LABEL[ex.type] ?? ex.type}</Badge>
        <Badge>{GRADING_MODE_LABEL[ex.grading.mode] ?? ex.grading.mode}</Badge>
        <Badge>난이도 {ex.level}</Badge>
        <span className="text-muted">예상 {ex.estimated_minutes}분</span>
        <span className="text-muted">· 최고 점수 {live.best_score ?? "-"}</span>
        <span className="text-muted">· 제출 {live.attempts}회</span>
      </div>
    </header>
  );
}

function RubricChecklist({ ex }: { ex: Exercise }) {
  const [items, setItems] = useState(ex.grading.rubric);
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState<string | null>(null);
  const save = async () => {
    setBusy(true);
    setMsg(null);
    try {
      const r = await api.saveRubric(
        ex.id,
        items.filter((i) => i.checked).map((i) => i.id),
      );
      setItems(r.rubric);
      setMsg("자가 점검 결과를 저장했다.");
    } catch (e) {
      setMsg(e instanceof ApiError ? `저장 실패: ${e.message}` : String(e));
    } finally {
      setBusy(false);
    }
  };
  return (
    <section className="mt-6" aria-labelledby="rubric-title">
      <h2 id="rubric-title" className="mb-2 text-sm font-semibold">
        자가 점검 체크리스트
      </h2>
      <p className="mb-2 text-xs text-muted">자동 채점하지 않는다. 제출 후 모범 답안과 비교하며 스스로 점검한다.</p>
      <ul className="space-y-1.5">
        {items.map((r) => (
          <li key={r.id}>
            <label className="flex items-start gap-2 text-sm">
              <input
                type="checkbox"
                className="mt-1 accent-[var(--accent)]"
                checked={r.checked}
                onChange={(e) => setItems(items.map((x) => (x.id === r.id ? { ...x, checked: e.target.checked } : x)))}
              />
              {r.description}
            </label>
          </li>
        ))}
      </ul>
      <div className="mt-2 flex items-center gap-2">
        <Button size="sm" onClick={() => void save()} busy={busy}>
          점검 결과 저장
        </Button>
        {msg ? <span className="text-xs text-muted">{msg}</span> : null}
      </div>
    </section>
  );
}

/** 문제 명세 탭: 명세, 학습 목표, 정적 검사 조건, 제한, 관련 강의, 자가 점검. */
export function StatementPanel({ ex }: { ex: Exercise }) {
  return (
    <div data-testid="statement-panel">
      <Markdown compact testId="exercise-statement">
        {ex.statement_markdown}
      </Markdown>
      {ex.grading.static_checks.length ? (
        <section className="mt-6">
          <h2 className="mb-1 text-sm font-semibold">코드 조건 (정적 검사)</h2>
          <ul className="list-disc space-y-0.5 pl-5 text-sm">
            {ex.grading.static_checks.map((c) => (
              <li key={c.id}>{c.description}</li>
            ))}
          </ul>
        </section>
      ) : null}
      {ex.objectives.length ? (
        <section className="mt-6">
          <h2 className="mb-1 text-sm font-semibold">학습 목표</h2>
          <ul className="list-disc space-y-0.5 pl-5 text-sm text-muted">
            {ex.objectives.map((o, i) => (
              <li key={i}>{o}</li>
            ))}
          </ul>
        </section>
      ) : null}
      <section className="mt-6 grid gap-4 text-sm sm:grid-cols-2">
        {ex.grading.mode !== "quiz" ? (
          <div>
            <h2 className="mb-1 text-sm font-semibold">실행 제한</h2>
            <p className="text-muted">
              컴파일 {ex.limits.compile_timeout_s}초 · 실행 {ex.limits.run_timeout_s}초 · 메모리 {ex.limits.memory_mb}MB
            </p>
            <p className="text-muted">통과 기준 {ex.grading.pass_score}점</p>
          </div>
        ) : null}
        {ex.related_lessons.length || ex.prerequisites.length ? (
          <div>
            <h2 className="mb-1 text-sm font-semibold">관련 학습</h2>
            <ul className="space-y-0.5">
              {ex.related_lessons.map((l) => (
                <li key={l.id}>
                  <ContentLink href={`/lessons/${l.id}`} available={l.available}>
                    {l.title}
                  </ContentLink>
                </li>
              ))}
              {ex.prerequisites
                .filter((p) => !ex.related_lessons.some((l) => l.id === p.id))
                .map((p) => (
                  <li key={p.id} className="text-muted">
                    선수:{" "}
                    <ContentLink
                      href={p.kind === "unit" ? `/units/${p.id}` : p.kind === "lesson" ? `/lessons/${p.id}` : `/exercises/${p.id}`}
                      available={p.available || p.kind === "unit"}
                    >
                      {p.title || p.id}
                    </ContentLink>
                  </li>
                ))}
            </ul>
          </div>
        ) : null}
      </section>
      {ex.grading.rubric.length ? <RubricChecklist ex={ex} /> : null}
    </div>
  );
}

/** 공개 테스트 탭. stdio 케이스는 "이 입력으로 실행"을 제공한다. */
export function PublicTestsPanel({ ex, onUseStdin }: { ex: Exercise; onUseStdin?: (stdin: string) => void }) {
  if (!ex.public_tests.length) {
    return (
      <EmptyState>
        {ex.grading.mode === "test_quality"
          ? "이 문제는 학습자가 테스트를 작성한다. 채점기는 작성한 테스트를 올바른 구현과 결함 구현(변이)에 실행한다."
          : "공개 테스트가 없다."}
      </EmptyState>
    );
  }
  return (
    <div className="space-y-4" data-testid="public-tests">
      {ex.public_tests.map((t, i) =>
        t.kind === "file" ? (
          <div key={t.path ?? i}>
            <div className="font-mono text-xs text-muted">{t.path ?? t.name}</div>
            <Markdown compact>{codeBlock(t.content ?? "", languageForPath(t.path ?? t.name))}</Markdown>
          </div>
        ) : (
          <div key={t.name} className="rounded-md border border-border bg-surface p-3">
            <div className="mb-2 flex items-center justify-between gap-2">
              <span className="font-mono text-sm">{t.name}</span>
              {onUseStdin ? (
                <Button size="sm" onClick={() => onUseStdin(t.stdin ?? "")}>
                  이 입력으로 실행 준비
                </Button>
              ) : null}
            </div>
            <div className="grid gap-2 md:grid-cols-2">
              <div>
                <div className="mb-1 text-xs text-muted">입력</div>
                <pre className="output-block">{t.stdin || <span className="text-subtle">(빈 입력)</span>}</pre>
              </div>
              <div>
                <div className="mb-1 text-xs text-muted">기대 출력</div>
                <pre className="output-block">{t.expected}</pre>
              </div>
            </div>
          </div>
        ),
      )}
    </div>
  );
}

"use client";

import { useState } from "react";
import { ApiError, api } from "@/lib/api";
import { useApi } from "@/lib/hooks";
import { codeBlock, languageForPath } from "@/lib/markdown";
import { useConfirm } from "../ConfirmDialog";
import { Markdown } from "../Markdown";
import { Badge, Button, ErrorBox, Loading, StatusBadge, Tabs } from "../ui";

function SolutionContent({ exerciseId }: { exerciseId: string }) {
  const { data, error, loading, reload } = useApi(`solution:${exerciseId}`, () => api.solution(exerciseId));
  const [file, setFile] = useState<string | null>(null);
  if (loading) return <Loading label="해설을 불러오는 중" />;
  if (error) return <ErrorBox title="해설을 불러오지 못했다" error={error} onRetry={reload} />;
  if (!data) return null;
  const current = data.files.find((f) => f.path === file) ?? data.files[0];
  return (
    <div className="space-y-6" data-testid="solution-body">
      {data.explanation_markdown ? (
        <section>
          <h3 className="mb-2 text-sm font-semibold text-muted">해설</h3>
          <Markdown compact>{data.explanation_markdown}</Markdown>
        </section>
      ) : null}
      {data.files.length ? (
        <section>
          <h3 className="mb-2 text-sm font-semibold text-muted">모범 답안</h3>
          {data.files.length > 1 ? (
            <Tabs
              label="모범 답안 파일"
              size="sm"
              tabs={data.files.map((f) => ({ id: f.path, label: <span className="font-mono">{f.path}</span> }))}
              active={current?.path ?? ""}
              onChange={setFile}
            />
          ) : (
            <div className="font-mono text-xs text-muted">{current?.path}</div>
          )}
          {current ? <Markdown compact>{codeBlock(current.content, languageForPath(current.path))}</Markdown> : null}
        </section>
      ) : null}
      {data.quiz_answers?.length ? (
        <section>
          <h3 className="mb-2 text-sm font-semibold text-muted">문항별 정답</h3>
          <ol className="space-y-3">
            {data.quiz_answers.map((q) => (
              <li key={q.id} className="rounded-md border border-border p-3">
                <div className="mb-1 text-sm">
                  <span className="font-mono text-xs text-muted">{q.id}</span> 정답: <code className="font-mono">{q.answer.join(", ")}</code>
                </div>
                {q.explanation ? <Markdown compact>{q.explanation}</Markdown> : null}
              </li>
            ))}
          </ol>
        </section>
      ) : null}
      {data.wrong_answers_markdown ? (
        <section>
          <h3 className="mb-2 text-sm font-semibold text-muted">대표 오답</h3>
          <Markdown compact>{data.wrong_answers_markdown}</Markdown>
        </section>
      ) : null}
      {data.mutants.length ? (
        <section>
          <h3 className="mb-2 text-sm font-semibold text-muted">채점에 쓰인 변이(대표 결함)</h3>
          <ul className="space-y-1 text-sm">
            {data.mutants.map((m) => (
              <li key={m.id}>
                <Badge className="mr-2">{m.id}</Badge>
                {m.description}
              </li>
            ))}
          </ul>
        </section>
      ) : null}
    </div>
  );
}

/** 해설 탭. 통과 전에는 잠겨 있고, 학습자가 확인하면 열린다(기록에 남음). */
export function SolutionPanel({ exerciseId, unlocked, passed, onUnlocked }: { exerciseId: string; unlocked: boolean; passed: boolean; onUnlocked: () => void }) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<ApiError | null>(null);
  const [dialog, confirm] = useConfirm();

  if (unlocked) {
    return <SolutionContent exerciseId={exerciseId} />;
  }

  const unlock = async () => {
    const ok = await confirm({
      title: "해설과 모범 답안을 연다",
      body: (
        <>
          아직 이 문제를 통과하지 않았다. 지금 해설을 열면 열람 기록이 남고, 이후 통과해도 <strong>힌트 없는 독립 해결</strong>로 인정되지 않는다. 계속하겠는가?
        </>
      ),
      confirmLabel: "해설 열람",
      danger: true,
    });
    if (!ok) return;
    setBusy(true);
    setError(null);
    try {
      await api.unlockSolution(exerciseId);
      onUnlocked();
    } catch (e) {
      setError(e instanceof ApiError ? e : new ApiError(0, "unknown", String(e)));
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="rounded-md border border-border bg-surface p-4" data-testid="solution-locked">
      {dialog}
      <div className="flex items-center gap-2">
        <StatusBadge status={{ label: "잠김", tone: "neutral" }} />
        <span className="text-sm font-semibold">해설과 모범 답안이 잠겨 있다</span>
      </div>
      <p className="mt-2 text-sm text-muted">
        {passed
          ? "통과 기록을 확인하는 중이다. 새로 고치면 열린다."
          : "문제를 통과하면 자동으로 열린다. 먼저 힌트를 단계적으로 활용해 스스로 해결해 본다."}
      </p>
      {error ? <ErrorBox title="해설을 열지 못했다" error={error} /> : null}
      <Button className="mt-3" variant="danger" onClick={() => void unlock()} busy={busy} data-testid="solution-unlock">
        해설 열람
      </Button>
    </div>
  );
}

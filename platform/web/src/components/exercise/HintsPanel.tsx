"use client";

import { useEffect, useState } from "react";
import { ApiError, api } from "@/lib/api";
import { useConfirm } from "../ConfirmDialog";
import { Markdown } from "../Markdown";
import { Button, ErrorBox, Notice } from "../ui";

/** 힌트: 순서대로만 열리고, 열기 전에 기록이 남는다는 확인을 받는다. */
export function HintsPanel({ exerciseId, total, opened: initialOpened, onOpened }: { exerciseId: string; total: number; opened: number[]; onOpened?: (opened: number[]) => void }) {
  const [opened, setOpened] = useState<number[]>(initialOpened);
  const [bodies, setBodies] = useState<Record<number, string>>({});
  const [busy, setBusy] = useState<number | null>(null);
  const [error, setError] = useState<ApiError | null>(null);
  const [dialog, confirm] = useConfirm();

  useEffect(() => {
    if (!initialOpened.length) return;
    let cancelled = false;
    api.hints(exerciseId).then(
      (h) => {
        if (cancelled) return;
        setBodies(Object.fromEntries(h.opened.map((o) => [o.level, o.markdown])));
        setOpened(h.opened.map((o) => o.level));
      },
      (e: unknown) => {
        if (!cancelled) setError(e instanceof ApiError ? e : new ApiError(0, "unknown", String(e)));
      },
    );
    return () => {
      cancelled = true;
    };
    // 처음 한 번만 열어 둔 힌트 내용을 불러온다.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [exerciseId]);

  const nextLevel = Math.max(0, ...opened) + 1;

  const open = async (level: number) => {
    const ok = await confirm({
      title: `힌트 ${level}을(를) 연다`,
      body: (
        <>
          힌트를 열면 열람 기록이 남고, 이 문제는 <strong>힌트 없는 독립 해결</strong>로 인정되지 않는다(숙달도의 독립 해결 항목에 반영). 그래도 열겠는가?
        </>
      ),
      confirmLabel: "힌트 열기",
      confirmTestId: "confirm-ok",
    });
    if (!ok) return;
    setBusy(level);
    setError(null);
    try {
      const r = await api.openHint(exerciseId, level);
      setBodies((b) => ({ ...b, [r.level]: r.markdown }));
      setOpened(r.opened);
      onOpened?.(r.opened);
    } catch (e) {
      setError(e instanceof ApiError ? e : new ApiError(0, "unknown", String(e)));
    } finally {
      setBusy(null);
    }
  };

  if (total === 0) return <Notice>이 문제에는 힌트가 없다.</Notice>;

  return (
    <div className="space-y-3" data-testid="hints-panel">
      {dialog}
      <p className="text-xs text-muted">
        힌트는 방향 → 접근 → 구조 순서로 점점 구체적이 된다. 앞 단계를 열어야 다음 단계를 열 수 있다. 연 힌트: {opened.length}/{total}
      </p>
      {error ? <ErrorBox title="힌트를 처리하지 못했다" error={error} /> : null}
      {Array.from({ length: total }, (_, i) => i + 1).map((level) => {
        const isOpen = opened.includes(level);
        return (
          <div key={level} className="rounded-md border border-border bg-surface">
            <div className="flex items-center justify-between gap-2 border-b border-border px-3 py-2">
              <span className="text-sm font-semibold">힌트 {level}</span>
              {isOpen ? (
                <span className="text-xs text-muted">열람함</span>
              ) : (
                <Button
                  size="sm"
                  variant={level === nextLevel ? "primary" : "secondary"}
                  disabled={level !== nextLevel}
                  busy={busy === level}
                  onClick={() => void open(level)}
                  data-testid={`hint-open-${level}`}
                  title={level !== nextLevel ? "앞 단계 힌트를 먼저 연다" : undefined}
                >
                  {level === nextLevel ? `힌트 ${level} 열기` : "잠김"}
                </Button>
              )}
            </div>
            {isOpen ? (
              <div className="px-3 py-2" data-testid={`hint-body-${level}`}>
                {bodies[level] !== undefined ? <Markdown compact>{bodies[level]}</Markdown> : <p className="text-sm text-muted">불러오는 중</p>}
              </div>
            ) : null}
          </div>
        );
      })}
    </div>
  );
}

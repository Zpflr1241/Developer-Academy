"use client";

import { useState } from "react";
import { ApiError, api, type SubmissionDetail } from "@/lib/api";
import { useApi } from "@/lib/hooks";
import { formatDateTime, gradeStatus } from "@/lib/labels";
import { EmptyState, ErrorBox, Loading, StatusBadge, cx } from "../ui";

/** 제출 이력(최신순). 항목을 누르면 그 제출의 결과와 코드를 불러온다. */
export function SubmissionsPanel({ exerciseId, version, onSelect }: { exerciseId: string; version: number; onSelect?: (s: SubmissionDetail) => void }) {
  const { data, error, loading, reload } = useApi(`subs:${exerciseId}:${version}`, () => api.submissions(exerciseId));
  const [busy, setBusy] = useState<number | null>(null);
  const [err, setErr] = useState<ApiError | null>(null);
  const [selected, setSelected] = useState<number | null>(null);

  if (loading) return <Loading label="제출 이력을 불러오는 중" />;
  if (error) return <ErrorBox title="제출 이력을 불러오지 못했다" error={error} onRetry={reload} />;
  if (!data) return null;
  if (!data.items.length) return <EmptyState>아직 제출 기록이 없다.</EmptyState>;

  const pick = async (id: number) => {
    if (!onSelect) return;
    setBusy(id);
    setErr(null);
    try {
      const d = await api.submission(id);
      setSelected(id);
      onSelect(d);
    } catch (e) {
      setErr(e instanceof ApiError ? e : new ApiError(0, "unknown", String(e)));
    } finally {
      setBusy(null);
    }
  };

  return (
    <div data-testid="submissions-panel">
      {err ? <ErrorBox title="제출 내용을 불러오지 못했다" error={err} /> : null}
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-border text-left text-xs text-muted">
            <th className="py-1.5 pr-2 font-medium">#</th>
            <th className="py-1.5 pr-2 font-medium">제출 시각</th>
            <th className="py-1.5 pr-2 font-medium">결과</th>
            <th className="py-1.5 pr-2 text-right font-medium">점수</th>
            <th className="py-1.5 text-right font-medium">테스트</th>
          </tr>
        </thead>
        <tbody>
          {data.items.map((s) => (
            <tr key={s.id} className={cx("border-b border-border", selected === s.id && "bg-accent-soft")} data-testid="submission-row">
              <td className="py-1.5 pr-2 font-mono text-xs">
                {onSelect ? (
                  <button type="button" className="text-accent hover:underline" onClick={() => void pick(s.id)} disabled={busy !== null} aria-label={`제출 ${s.id} 결과 보기`}>
                    {s.id}
                  </button>
                ) : (
                  s.id
                )}
              </td>
              <td className="py-1.5 pr-2 font-mono text-xs">{formatDateTime(s.created_at)}</td>
              <td className="py-1.5 pr-2">
                <StatusBadge status={gradeStatus(s.status)} />
              </td>
              <td className="py-1.5 pr-2 text-right tabular-nums">{s.score}</td>
              <td className="py-1.5 text-right font-mono text-xs">
                {s.passed}/{s.total}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      {onSelect ? <p className="mt-2 text-xs text-subtle">번호를 누르면 해당 제출의 결과를 결과 패널에 표시한다.</p> : null}
    </div>
  );
}

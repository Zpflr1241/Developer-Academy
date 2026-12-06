"use client";

import { useRef, useState, type ChangeEvent } from "react";
import { HealthPanel } from "@/components/HealthPanel";
import { Button, ErrorBox, KeyValue, Loading, Notice, PageHeader, Section } from "@/components/ui";
import { ApiError, BACKUP_EXPORT_URL, api, type BackupFile, type RestoreResponse } from "@/lib/api";
import { useApi } from "@/lib/hooks";
import { formatDateTime } from "@/lib/labels";

function CountsTable({ counts, testId }: { counts: Record<string, number>; testId?: string }) {
  const entries = Object.entries(counts).sort(([a], [b]) => a.localeCompare(b));
  if (!entries.length) return <p className="text-sm text-muted">기록이 없다.</p>;
  return (
    <table className="w-full max-w-md text-sm" data-testid={testId}>
      <thead>
        <tr className="border-b border-border text-left text-xs text-muted">
          <th className="py-1 pr-3 font-medium">테이블</th>
          <th className="py-1 text-right font-medium">건수</th>
        </tr>
      </thead>
      <tbody>
        {entries.map(([k, v]) => (
          <tr key={k} className="border-b border-border">
            <td className="py-1 pr-3 font-mono text-xs">{k}</td>
            <td className="py-1 text-right tabular-nums">{v}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

type Picked = { name: string; size: number; raw: string; parsed: Partial<BackupFile> | null; problem: string | null };

function RestoreSection({ onRestored }: { onRestored: () => void }) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [picked, setPicked] = useState<Picked | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<ApiError | null>(null);
  const [done, setDone] = useState<RestoreResponse | null>(null);

  const onPick = async (e: ChangeEvent<HTMLInputElement>) => {
    setError(null);
    setDone(null);
    const file = e.target.files?.[0];
    if (!file) {
      setPicked(null);
      return;
    }
    const raw = await file.text();
    let parsed: Partial<BackupFile> | null = null;
    let problem: string | null = null;
    try {
      parsed = JSON.parse(raw) as Partial<BackupFile>;
      if (parsed?.format !== "devacademy-backup") problem = "Developer Academy 백업 파일 형식이 아니다(format 필드가 다르다).";
    } catch {
      problem = "JSON으로 읽을 수 없는 파일이다.";
    }
    setPicked({ name: file.name, size: file.size, raw, parsed, problem });
  };

  const restore = async () => {
    if (!picked) return;
    setBusy(true);
    setError(null);
    try {
      const r = await api.restoreBackup(picked.raw);
      setDone(r);
      setPicked(null);
      if (inputRef.current) inputRef.current.value = "";
      onRestored();
    } catch (e) {
      setError(e instanceof ApiError ? e : new ApiError(0, "unknown", String(e)));
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="space-y-3">
      <div>
        <label htmlFor="restore-file" className="mb-1 block text-sm font-medium">
          백업 파일 선택
        </label>
        <input
          ref={inputRef}
          id="restore-file"
          type="file"
          accept="application/json,.json"
          onChange={(e) => void onPick(e)}
          className="block text-sm file:mr-3 file:rounded-md file:border file:border-border-strong file:bg-surface file:px-3 file:py-1.5 file:text-sm"
          data-testid="backup-restore-input"
        />
      </div>
      {picked ? (
        <div className="rounded-md border border-warning/50 bg-warning-soft p-4 text-sm" data-testid="backup-restore-preview">
          <p className="font-semibold">
            {picked.name} ({Math.ceil(picked.size / 1024)}KB)
          </p>
          {picked.problem ? (
            <p className="mt-1 text-danger">{picked.problem}</p>
          ) : (
            <>
              <p className="mt-1">
                백업 시각 {formatDateTime(picked.parsed?.created_at)} · 앱 {picked.parsed?.app_version ?? "-"} · 스키마 {picked.parsed?.schema_version ?? "-"}
              </p>
              {picked.parsed?.counts ? (
                <div className="mt-2">
                  <CountsTable counts={picked.parsed.counts} />
                </div>
              ) : null}
            </>
          )}
          <p className="mt-3 font-medium">
            복원하면 현재 학습 기록(진도, 제출, 초안, 메모, 평가 기록)이 이 파일의 내용으로 <strong>전부 대체</strong>된다. 대체 전에 서버가 현재 데이터를 자동으로 백업해 둔다.
          </p>
          <div className="mt-3 flex gap-2">
            <Button variant="danger" onClick={() => void restore()} busy={busy} disabled={!!picked.problem} data-testid="backup-restore-confirm">
              현재 데이터를 대체하고 복원
            </Button>
            <Button
              onClick={() => {
                setPicked(null);
                if (inputRef.current) inputRef.current.value = "";
              }}
            >
              취소
            </Button>
          </div>
        </div>
      ) : null}
      {error ? <ErrorBox title="복원하지 못했다. 기존 데이터는 그대로 남아 있다." error={error} /> : null}
      {done ? (
        <div data-testid="backup-restore-result">
          <Notice tone="success" title="복원을 완료했다">
            <p>
              체크섬 검증 {done.checksum_ok ? "통과" : "실패"} · 복원 전 자동 백업: <span className="font-mono text-xs">{done.safety_backup}</span>
            </p>
          </Notice>
          <CountsTable counts={done.restored} testId="backup-restored-counts" />
        </div>
      ) : null}
    </div>
  );
}

export default function SettingsPage() {
  const { data: status, error, loading, reload } = useApi("backup-status", api.backupStatus);
  return (
    <div className="mx-auto max-w-4xl">
      <PageHeader title="설정" />

      <Section title="학습 데이터 백업">
        <p className="mb-3 text-sm text-muted">
          진도, 제출 코드, 초안, 메모, 평가 기록 전체를 JSON 파일 하나로 내려받는다. 교육 콘텐츠는 포함하지 않는다.
        </p>
        <a
          href={BACKUP_EXPORT_URL}
          download
          onClick={() => setTimeout(reload, 1500)}
          className="inline-flex h-9 items-center rounded-md border border-accent bg-accent px-4 text-sm font-medium text-accent-fg hover:opacity-90"
          data-testid="backup-export"
        >
          백업 내려받기
        </a>
      </Section>

      <Section title="백업에서 복원">
        <RestoreSection onRestored={reload} />
      </Section>

      <Section title="현재 데이터">
        {loading ? <Loading /> : null}
        {error ? <ErrorBox title="데이터 상태를 불러오지 못했다" error={error} onRetry={reload} /> : null}
        {status ? (
          <div className="space-y-3" data-testid="backup-status">
            <KeyValue
              items={[
                ["데이터베이스", <span key="db" className="break-all font-mono text-xs">{status.db_path}</span>],
                ["스키마 버전", String(status.schema_version)],
                ["마지막 백업", formatDateTime(status.last_export_at)],
              ]}
            />
            <CountsTable counts={status.counts} testId="backup-status-counts" />
          </div>
        ) : null}
      </Section>

      <Section title="실행 환경">
        <HealthPanel />
      </Section>
    </div>
  );
}

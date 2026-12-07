"use client";

import Link from "next/link";
import { HealthPanel } from "@/components/HealthPanel";
import { Badge, EmptyState, ErrorBox, Loading, PageHeader, ProgressBar, Section, StatusBadge } from "@/components/ui";
import { api, type Progress } from "@/lib/api";
import { useApi } from "@/lib/hooks";
import {
  MASTERY_PARTS,
  RECENT_KIND_LABEL,
  RECOMMENDATION_KIND_LABEL,
  TRACK_LABEL,
  formatDateTime,
  formatPercent,
  itemStatus,
  recommendationHref,
} from "@/lib/labels";

function NextCard({ next }: { next: Progress["next"] }) {
  const href = recommendationHref(next.kind, next.id);
  return (
    <div className="rounded-lg border border-accent/40 bg-accent-soft p-5" data-testid="next-recommendation">
      <div className="text-xs font-semibold uppercase tracking-wide text-accent">다음 학습</div>
      <div className="mt-1 flex flex-wrap items-baseline gap-2">
        <Badge tone="info">{RECOMMENDATION_KIND_LABEL[next.kind] ?? next.kind}</Badge>
        <h2 className="text-lg font-semibold">{next.title || "추천할 항목이 없다"}</h2>
        {next.id ? <span className="font-mono text-xs text-muted">{next.id}</span> : null}
      </div>
      {next.reason ? <p className="mt-2 text-sm text-fg">{next.reason}</p> : null}
      {href ? (
        <Link href={href} className="mt-3 inline-flex h-9 items-center rounded-md bg-accent px-4 text-sm font-medium text-accent-fg hover:opacity-90">
          {next.kind === "diagnostic" ? "진단 평가 시작" : "이어서 학습"}
        </Link>
      ) : null}
    </div>
  );
}

function Summary({ s }: { s: Progress["summary"] }) {
  const items: [string, string, string?][] = [
    ["완료한 강의", `${s.lessons_done} / ${s.lessons_available}`, "제작된 강의 기준"],
    ["통과한 문제", `${s.exercises_passed} / ${s.exercises_available}`, `계획 ${s.exercises_planned}문제`],
    ["제출 횟수", String(s.submissions)],
    ["힌트 열람", String(s.hints_opened)],
    ["독립 해결", String(s.independent_solves), "힌트·해설 없이 통과"],
    ["마지막 활동", formatDateTime(s.last_activity_at)],
  ];
  return (
    <dl className="grid grid-cols-2 gap-px overflow-hidden rounded-lg border border-border bg-border sm:grid-cols-3" data-testid="progress-summary">
      {items.map(([k, v, sub]) => (
        <div key={k} className="bg-surface px-4 py-3">
          <dt className="text-xs text-muted">{k}</dt>
          <dd className="mt-0.5 text-lg font-semibold tabular-nums" data-testid={`summary-${k}`}>
            {v}
          </dd>
          {sub ? <dd className="text-xs text-subtle">{sub}</dd> : null}
        </div>
      ))}
    </dl>
  );
}

function UnitTable({ units }: { units: Progress["units"] }) {
  if (!units.length) return <EmptyState>아직 진도 기록이 있는 단원이 없다.</EmptyState>;
  return (
    <div className="overflow-x-auto">
      <table className="w-full min-w-[760px] text-sm">
        <thead>
          <tr className="border-b border-border text-left text-xs text-muted">
            <th className="py-2 pr-3 font-medium">단원</th>
            <th className="py-2 pr-3 font-medium">상태</th>
            <th className="w-32 py-2 pr-3 font-medium">강의</th>
            <th className="w-32 py-2 pr-3 font-medium">문제</th>
            <th className="whitespace-nowrap py-2 pr-3 font-medium">숙달도</th>
            <th className="py-2 font-medium">구성</th>
          </tr>
        </thead>
        <tbody>
          {units.map((u) => (
            <tr key={u.id} className="border-b border-border align-middle" data-testid={`progress-unit-${u.id}`}>
              <td className="py-2 pr-3">
                <Link href={`/units/${u.id}`} className="whitespace-nowrap hover:underline">
                  <span className="mr-1.5 font-mono text-xs text-muted">{u.id}</span>
                  {u.title}
                </Link>
                <span className="ml-1.5 text-xs text-subtle">{TRACK_LABEL[u.track]}</span>
              </td>
              <td className="py-2 pr-3">
                <StatusBadge status={itemStatus(u.progress.status)} />
              </td>
              <td className="py-2 pr-3">
                <ProgressBar value={u.progress.lessons_done} max={u.progress.lessons_total} label={`${u.id} 강의 진도`} />
              </td>
              <td className="py-2 pr-3">
                <ProgressBar value={u.progress.exercises_passed} max={u.progress.exercises_total} label={`${u.id} 문제 진도`} />
              </td>
              <td className="whitespace-nowrap py-2 pr-3 font-semibold tabular-nums">{formatPercent(u.progress.mastery)}</td>
              <td className="py-2 text-xs text-muted">
                {MASTERY_PARTS.map((p) => `${p.short} ${formatPercent(u.progress.mastery_parts[p.key], 1)}`).join(" · ")}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function Recent({ items }: { items: Progress["recent"] }) {
  if (!items.length) return <EmptyState>최근 활동이 없다.</EmptyState>;
  return (
    <ol className="divide-y divide-border text-sm">
      {items.map((r, i) => {
        const href = r.kind === "lesson" ? `/lessons/${r.id}` : r.kind === "exercise" ? `/exercises/${r.id}` : `/assessments/${r.id}`;
        return (
          <li key={`${r.id}-${r.at}-${i}`} className="flex items-baseline gap-2 py-2">
            <span className="w-10 shrink-0 text-xs text-muted">{RECENT_KIND_LABEL[r.kind] ?? r.kind}</span>
            <Link href={href} className="min-w-0 flex-1 truncate hover:underline">
              {r.title}
            </Link>
            <span className="shrink-0 text-xs text-muted">{r.detail}</span>
            <time className="shrink-0 font-mono text-xs text-subtle" dateTime={r.at}>
              {formatDateTime(r.at)}
            </time>
          </li>
        );
      })}
    </ol>
  );
}

export default function DashboardPage() {
  const { data, error, loading, reload } = useApi("progress", api.progress);
  return (
    <div className="mx-auto max-w-7xl">
      <PageHeader title="대시보드" />
      {loading ? <Loading /> : null}
      {error ? <ErrorBox title="진도 정보를 불러오지 못했다" error={error} onRetry={reload} /> : null}
      {data ? (
        <div className="grid gap-8 xl:grid-cols-[minmax(0,1fr)_320px]">
          <div className="min-w-0">
            <div className="mb-6">
              <NextCard next={data.next} />
            </div>
            <Section title="전체 진도">
              <Summary s={data.summary} />
            </Section>
            <Section title="단원별 진도와 숙달도" actions={<Link href="/curriculum" className="text-sm text-accent hover:underline">전체 교육과정</Link>}>
              <UnitTable units={data.units} />
            </Section>
          </div>
          <aside className="min-w-0">
            <Section title="실행 환경">
              <HealthPanel compact />
            </Section>
            <Section title="최근 활동">
              <Recent items={data.recent} />
            </Section>
          </aside>
        </div>
      ) : null}
    </div>
  );
}

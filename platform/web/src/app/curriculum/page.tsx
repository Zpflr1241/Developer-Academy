"use client";

import Link from "next/link";
import { useMemo, useState } from "react";
import { Badge, EmptyState, ErrorBox, Loading, PageHeader, PendingBadge, Section, StatusBadge, cx } from "@/components/ui";
import { api, type Curriculum, type UnitSummary } from "@/lib/api";
import { RELATION_LABEL, relationsFor, type Relation } from "@/lib/graph";
import { useApi } from "@/lib/hooks";
import { ASSESSMENT_KIND_LABEL, TRACK_LABEL, formatPercent, itemStatus } from "@/lib/labels";

// 관계는 텍스트 배지가 알려 준다. 배경 농도는 직접 관계(진함)와 간접 관계(옅음)를 구분하는 보조 표시다.
// 한쪽 면만 굵게 칠하는 강조 테두리는 쓰지 않는다.
const RELATION_CLASS: Record<Relation, string> = {
  selected: "bg-accent-soft ring-1 ring-inset ring-accent/35",
  prerequisite: "bg-warning-soft",
  "prerequisite-indirect": "bg-warning-soft/45",
  successor: "bg-success-soft",
  "successor-indirect": "bg-success-soft/45",
  none: "",
};

function UnitCard({ unit, relation, dimmed, onSelect, selected }: { unit: UnitSummary; relation: Relation; dimmed: boolean; selected: boolean; onSelect: () => void }) {
  const p = unit.progress;
  return (
    <li
      data-testid={`unit-card-${unit.id}`}
      data-relation={relation}
      className={cx(
        "flex gap-3 border-b border-b-border px-3 py-2.5 transition-opacity",
        RELATION_CLASS[relation],
        dimmed && "opacity-55",
      )}
    >
      <span className="w-6 shrink-0 pt-0.5 text-right font-mono text-xs text-subtle">{unit.order}</span>
      <div className="min-w-0 flex-1">
        <div className="flex flex-wrap items-center gap-x-2 gap-y-1">
          <Link href={`/units/${unit.id}`} className="font-medium hover:underline" data-testid={`unit-link-${unit.id}`}>
            <span className="mr-1.5 font-mono text-xs text-muted">{unit.id}</span>
            {unit.title}
          </Link>
          {unit.available ? <StatusBadge status={itemStatus(p.status)} /> : <PendingBadge />}
          {relation !== "none" && relation !== "selected" ? (
            <Badge tone={relation.startsWith("prerequisite") ? "warning" : "success"}>{RELATION_LABEL[relation]}</Badge>
          ) : null}
        </div>
        <p className="mt-0.5 line-clamp-2 text-[13px] text-muted">{unit.summary}</p>
        <div className="mt-1 flex flex-wrap gap-x-3 text-xs text-subtle">
          <span>{unit.weeks.length ? `${unit.weeks[0]}${unit.weeks.length > 1 ? `~${unit.weeks[unit.weeks.length - 1]}` : ""}주차` : "주차 미정"}</span>
          <span>
            강의 {unit.available ? `${p.lessons_done}/${p.lessons_total}` : unit.planned_lessons}
          </span>
          <span>
            문제 {unit.available ? `${p.exercises_passed}/${p.exercises_total}` : unit.planned_exercises}
            {unit.available && p.exercises_total !== unit.planned_exercises ? ` (계획 ${unit.planned_exercises})` : ""}
          </span>
          {unit.available ? <span>숙달도 {formatPercent(p.mastery)}</span> : null}
          {unit.prerequisites.length ? <span>선수: {unit.prerequisites.join(", ")}</span> : null}
        </div>
      </div>
      <div className="shrink-0 self-center">
        <button
          type="button"
          aria-pressed={selected}
          onClick={onSelect}
          data-testid={`unit-select-${unit.id}`}
          className={cx(
            "rounded-md border px-2 py-1 text-xs",
            selected ? "border-accent bg-accent text-accent-fg" : "border-border-strong text-muted hover:text-fg",
          )}
        >
          {selected ? "선택됨" : "관계 보기"}
        </button>
      </div>
    </li>
  );
}

function Explorer({ data, selected, relations, onSelect }: { data: Curriculum; selected: string | null; relations: Map<string, Relation>; onSelect: (id: string | null) => void }) {
  const byId = useMemo(() => {
    const m = new Map<string, UnitSummary>();
    for (const t of data.tracks) for (const u of t.units) m.set(u.id, u);
    return m;
  }, [data]);
  if (!selected) {
    return (
      <p className="text-sm text-muted">
        단원의 <strong>관계 보기</strong>를 누르면 선수 단원(먼저 배워야 하는 단원)과 후속 단원(이 단원을 바탕으로 하는 단원)을 목록에서 강조하고 여기에 계층으로 정리한다.
      </p>
    );
  }
  const unit = byId.get(selected);
  const group = (rel: Relation) =>
    [...relations.entries()]
      .filter(([, r]) => r === rel)
      .map(([id]) => byId.get(id))
      .filter((u): u is UnitSummary => !!u)
      .sort((a, b) => (a.track === b.track ? a.order - b.order : a.track.localeCompare(b.track)));
  const rows: { rel: Relation; units: UnitSummary[] }[] = [
    { rel: "prerequisite-indirect", units: group("prerequisite-indirect") },
    { rel: "prerequisite", units: group("prerequisite") },
    { rel: "selected", units: unit ? [unit] : [] },
    { rel: "successor", units: group("successor") },
    { rel: "successor-indirect", units: group("successor-indirect") },
  ];
  return (
    <div data-testid="prereq-explorer">
      <ol className="space-y-1.5">
        {rows.map(({ rel, units }, i) => (
          <li key={rel}>
            <div className="text-xs font-medium text-muted">{RELATION_LABEL[rel]}</div>
            {units.length ? (
              <ul className="mt-1 flex flex-wrap gap-1.5">
                {units.map((u) => (
                  <li key={u.id}>
                    <button
                      type="button"
                      onClick={() => onSelect(u.id)}
                      data-testid={`graph-node-${u.id}`}
                      data-relation={rel}
                      className={cx(
                        "rounded border px-2 py-1 text-left text-xs",
                        rel === "selected"
                          ? "border-accent bg-accent text-accent-fg"
                          : rel.startsWith("prerequisite")
                            ? "border-warning/50 bg-warning-soft"
                            : "border-success/50 bg-success-soft",
                      )}
                      title={u.title}
                    >
                      <span className="font-mono">{u.id}</span> <span className="opacity-80">{u.title}</span>
                      {!u.available ? <span className="ml-1 opacity-70">(준비 중)</span> : null}
                    </button>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="mt-1 text-xs text-subtle">없음</p>
            )}
            {i < rows.length - 1 ? (
              <div aria-hidden="true" className="ml-3 mt-1 h-3 border-l border-border-strong" />
            ) : null}
          </li>
        ))}
      </ol>
      <div className="mt-3 flex gap-2">
        {unit ? (
          <Link href={`/units/${unit.id}`} className="text-sm text-accent hover:underline" data-testid="explorer-unit-link">
            {unit.id} 단원 상세 보기
          </Link>
        ) : null}
        <button type="button" onClick={() => onSelect(null)} className="ml-auto text-sm text-muted hover:text-fg">
          선택 해제
        </button>
      </div>
    </div>
  );
}

function PlanTables({ data }: { data: Curriculum }) {
  return (
    <>
      <Section title="26주 학습 일정" id="schedule">
        {data.schedule.length ? (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[640px] text-sm">
              <thead>
                <tr className="border-b border-border text-left text-xs text-muted">
                  <th className="w-16 py-2 pr-3 font-medium">주차</th>
                  <th className="w-64 py-2 pr-3 font-medium">초점</th>
                  <th className="py-2 font-medium">항목</th>
                </tr>
              </thead>
              <tbody>
                {data.schedule.map((w) => (
                  <tr key={w.week} className="border-b border-border align-top">
                    <td className="py-1.5 pr-3 font-mono text-xs">{w.week}주</td>
                    <td className="py-1.5 pr-3">{w.focus}</td>
                    <td className="py-1.5 text-muted">{w.items.join(", ")}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <EmptyState>일정 정보가 없다.</EmptyState>
        )}
      </Section>
      <div className="grid gap-8 lg:grid-cols-2">
        <Section title="프로젝트 계획" id="projects">
          {data.projects.length ? (
            <ul className="divide-y divide-border text-sm">
              {data.projects.map((p) => (
                <li key={p.id} className="py-2">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="font-mono text-xs text-muted">{p.id}</span>
                    <span className="font-medium">{p.title}</span>
                    <Badge>{TRACK_LABEL[p.track] ?? p.track}</Badge>
                    <span className="text-xs text-subtle">수준 {p.level}</span>
                    {p.design_first ? <Badge tone="info">설계 우선</Badge> : null}
                    {!p.available ? <PendingBadge /> : null}
                  </div>
                  <p className="mt-0.5 text-[13px] text-muted">{p.summary}</p>
                  {p.prerequisites.length ? <p className="text-xs text-subtle">선수: {p.prerequisites.join(", ")}</p> : null}
                </li>
              ))}
            </ul>
          ) : (
            <EmptyState>프로젝트 계획이 없다.</EmptyState>
          )}
        </Section>
        <div>
          <Section title="평가 계획" id="assessment-plan">
            {data.assessments.length ? (
              <ul className="divide-y divide-border text-sm">
                {data.assessments.map((a) => (
                  <li key={a.id} className="flex flex-wrap items-center gap-2 py-1.5">
                    <Badge>{ASSESSMENT_KIND_LABEL[a.kind] ?? a.kind}</Badge>
                    {a.available ? (
                      <Link href={`/assessments/${a.id}`} className="hover:underline">
                        {a.title}
                      </Link>
                    ) : (
                      <span className="text-muted">{a.title}</span>
                    )}
                    {!a.available ? <PendingBadge /> : null}
                    {a.covers.length ? <span className="text-xs text-subtle">범위: {a.covers.join(", ")}</span> : null}
                  </li>
                ))}
              </ul>
            ) : (
              <EmptyState>평가 계획이 없다.</EmptyState>
            )}
          </Section>
          <Section title="보충 교재 계획" id="supplements">
            {data.supplements.length ? (
              <ul className="divide-y divide-border text-sm">
                {data.supplements.map((s) => (
                  <li key={s.id} className="py-1.5">
                    <div className="flex flex-wrap items-center gap-2">
                      <Badge>{s.category}</Badge>
                      <span className="font-medium">{s.title}</span>
                      {!s.available ? <PendingBadge /> : null}
                    </div>
                    <p className="text-[13px] text-muted">{s.summary}</p>
                  </li>
                ))}
              </ul>
            ) : (
              <EmptyState>보충 교재 계획이 없다.</EmptyState>
            )}
          </Section>
        </div>
      </div>
    </>
  );
}

export default function CurriculumPage() {
  const { data, error, loading, reload } = useApi("curriculum", api.curriculum);
  const [selected, setSelected] = useState<string | null>(null);
  const relations = useMemo(() => relationsFor(selected, data?.edges ?? []), [selected, data]);

  return (
    <div className="mx-auto max-w-[1400px]">
      <PageHeader title={data?.title ?? "교육과정"}>
        {data ? (
          <span className="text-sm">
            강의 {data.totals.lessons_available}/{data.totals.lessons_planned} 제작 · 문제 {data.totals.exercises_available}/{data.totals.exercises_planned} 제작
          </span>
        ) : null}
      </PageHeader>
      {loading ? <Loading /> : null}
      {error ? <ErrorBox title="교육과정을 불러오지 못했다" error={error} onRetry={reload} /> : null}
      {data ? (
        <>
          <div className="grid gap-6 xl:grid-cols-[minmax(0,1fr)_360px]">
            <div className="grid min-w-0 gap-6 lg:grid-cols-2">
              {data.tracks.map((t) => (
                <section key={t.id} aria-labelledby={`track-${t.id}`} data-testid={`track-${t.id}`} className="min-w-0">
                  <h2 id={`track-${t.id}`} className="text-lg font-semibold">
                    {t.title}
                  </h2>
                  <p className="mb-2 text-sm text-muted">{t.description}</p>
                  <ul className="overflow-hidden rounded-md border border-border bg-surface">
                    {t.units.map((u) => {
                      const rel = relations.get(u.id) ?? "none";
                      return (
                        <UnitCard
                          key={u.id}
                          unit={u}
                          relation={rel}
                          selected={selected === u.id}
                          dimmed={selected !== null && rel === "none"}
                          onSelect={() => setSelected(selected === u.id ? null : u.id)}
                        />
                      );
                    })}
                  </ul>
                </section>
              ))}
            </div>
            <aside className="min-w-0">
              <div className="rounded-md border border-border bg-surface p-4 xl:sticky xl:top-20">
                <h2 className="mb-2 text-base font-semibold">선수 학습 관계</h2>
                <Explorer data={data} selected={selected} relations={relations} onSelect={setSelected} />
              </div>
            </aside>
          </div>
          <div className="mt-10">
            <PlanTables data={data} />
          </div>
        </>
      ) : null}
    </div>
  );
}

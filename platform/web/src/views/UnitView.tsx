"use client";

import Link from "next/link";
import { NotesPanel } from "@/components/NotesPanel";
import { Badge, ContentLink, EmptyState, ErrorBox, Loading, Notice, PageHeader, PendingBadge, ProgressBar, Section, StatusBadge } from "@/components/ui";
import { api, type UnitDetail } from "@/lib/api";
import { useApi } from "@/lib/hooks";
import {
  ASSESSMENT_KIND_LABEL,
  EXERCISE_TYPE_LABEL,
  GRADING_MODE_LABEL,
  MASTERY_PARTS,
  TRACK_LABEL,
  exerciseStatus,
  formatPercent,
  itemStatus,
} from "@/lib/labels";

function Mastery({ unit }: { unit: UnitDetail }) {
  const parts = unit.progress.mastery_parts;
  return (
    <div data-testid="mastery">
      <div className="mb-2 flex items-baseline gap-2">
        <span className="text-3xl font-bold tabular-nums">{formatPercent(unit.progress.mastery)}</span>
        <span className="text-sm text-muted">숙달도</span>
      </div>
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-border text-left text-xs text-muted">
            <th className="py-1.5 font-medium">항목</th>
            <th className="py-1.5 text-right font-medium">가중치</th>
            <th className="py-1.5 text-right font-medium">값</th>
          </tr>
        </thead>
        <tbody>
          {MASTERY_PARTS.map((p) => (
            <tr key={p.key} className="border-b border-border">
              <td className="py-1.5">{p.label}</td>
              <td className="py-1.5 text-right font-mono text-xs text-muted">{p.weight}</td>
              <td className="py-1.5 text-right tabular-nums">{formatPercent(parts[p.key], 1)}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <p className="mt-2 text-xs text-subtle">미측정 항목은 0점으로 계산하지 않고, 측정된 항목의 가중치만으로 재조정한다.</p>
    </div>
  );
}

export function UnitView({ id }: { id: string }) {
  const { data: unit, error, loading, reload } = useApi(`unit:${id}`, () => api.unit(id));
  if (loading) return <Loading />;
  if (error) return <ErrorBox title="단원을 불러오지 못했다" error={error} onRetry={reload} />;
  if (!unit) return null;
  const p = unit.progress;

  return (
    <div className="mx-auto max-w-6xl">
      <PageHeader
        eyebrow={
          <span className="flex flex-wrap items-center gap-2">
            <Link href="/curriculum" className="hover:underline">
              교육과정
            </Link>
            <span aria-hidden="true">/</span>
            <span>{TRACK_LABEL[unit.track]}</span>
            <span className="font-mono">{unit.id}</span>
          </span>
        }
        title={
          <span className="flex flex-wrap items-center gap-3">
            {unit.title}
            {unit.available ? <StatusBadge status={itemStatus(p.status)} /> : <PendingBadge />}
          </span>
        }
      >
        <p>{unit.summary}</p>
        <p className="mt-1 text-xs text-subtle">
          {unit.weeks.length ? `${unit.weeks.join(", ")}주차` : "주차 미정"} · 계획: 강의 {unit.planned_lessons}개, 문제 {unit.planned_exercises}개
        </p>
      </PageHeader>

      {!unit.available ? (
        <Notice title="준비 중인 단원">
          이 단원의 강의와 문제는 아직 제작되지 않았다. 아래는 교육과정 계획 정보이다.
        </Notice>
      ) : null}

      <div className="grid gap-8 lg:grid-cols-[minmax(0,1fr)_320px]">
        <div className="min-w-0">
          <Section title="학습 목표">
            {unit.objectives.length ? (
              <ul className="list-disc space-y-1 pl-5 text-[15px]">
                {unit.objectives.map((o, i) => (
                  <li key={i}>{o}</li>
                ))}
              </ul>
            ) : (
              <EmptyState>학습 목표가 정의되지 않았다.</EmptyState>
            )}
          </Section>

          <Section title="강의" actions={unit.available ? <span className="w-48"><ProgressBar value={p.lessons_done} max={p.lessons_total} label="강의 진도" /></span> : null}>
            {unit.lessons.length ? (
              <ol className="divide-y divide-border rounded-md border border-border bg-surface">
                {unit.lessons.map((l) => (
                  <li key={l.id} className="flex items-start gap-3 px-3 py-2.5" data-testid={`unit-lesson-${l.id}`}>
                    <span className="w-6 pt-0.5 text-right font-mono text-xs text-subtle">{l.order}</span>
                    <div className="min-w-0 flex-1">
                      <ContentLink href={`/lessons/${l.id}`} available={l.available} className="font-medium">
                        {l.title}
                      </ContentLink>
                      {l.summary ? <p className="mt-0.5 line-clamp-2 text-[13px] text-muted">{l.summary}</p> : null}
                    </div>
                    <span className="shrink-0 text-xs text-subtle">{l.estimated_minutes ? `${l.estimated_minutes}분` : ""}</span>
                    {l.available ? (
                      <StatusBadge status={l.completed ? { label: "완료", tone: "success" } : { label: "미완료", tone: "neutral" }} />
                    ) : null}
                  </li>
                ))}
              </ol>
            ) : (
              <EmptyState>강의 계획이 없다.</EmptyState>
            )}
          </Section>

          <Section title="실습 문제" actions={unit.available ? <span className="w-48"><ProgressBar value={p.exercises_passed} max={p.exercises_total} label="문제 진도" /></span> : null}>
            {unit.exercises.length ? (
              <div className="overflow-x-auto">
                <table className="w-full min-w-[640px] text-sm">
                  <thead>
                    <tr className="border-b border-border text-left text-xs text-muted">
                      <th className="py-2 pr-3 font-medium">문제</th>
                      <th className="py-2 pr-3 font-medium">유형</th>
                      <th className="py-2 pr-3 font-medium">난이도</th>
                      <th className="py-2 pr-3 font-medium">채점</th>
                      <th className="py-2 pr-3 font-medium">예상</th>
                      <th className="py-2 pr-3 font-medium">상태</th>
                      <th className="py-2 text-right font-medium">최고 점수</th>
                    </tr>
                  </thead>
                  <tbody>
                    {unit.exercises.map((e) => (
                      <tr key={e.id} className="border-b border-border" data-testid={`unit-exercise-${e.id}`}>
                        <td className="py-2 pr-3">
                          <span className="mr-1.5 font-mono text-xs text-muted">{e.id}</span>
                          <ContentLink href={`/exercises/${e.id}`} available={e.available}>
                            {e.title}
                          </ContentLink>
                        </td>
                        <td className="py-2 pr-3">{EXERCISE_TYPE_LABEL[e.type] ?? e.type}</td>
                        <td className="py-2 pr-3 font-mono text-xs">{"L" + e.level}</td>
                        <td className="py-2 pr-3 text-xs text-muted">{GRADING_MODE_LABEL[e.grading_mode] ?? e.grading_mode}</td>
                        <td className="py-2 pr-3 text-xs text-muted">{e.estimated_minutes}분</td>
                        <td className="py-2 pr-3">{e.available ? <StatusBadge status={exerciseStatus(e.status)} /> : null}</td>
                        <td className="py-2 text-right tabular-nums">{e.best_score ?? "-"}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <EmptyState>문제 계획이 없다.</EmptyState>
            )}
          </Section>

          <Section title="단원 평가">
            {unit.assessments.length ? (
              <ul className="divide-y divide-border text-sm">
                {unit.assessments.map((a) => (
                  <li key={a.id} className="flex flex-wrap items-center gap-2 py-2">
                    <Badge>{ASSESSMENT_KIND_LABEL[a.kind] ?? a.kind}</Badge>
                    <ContentLink href={`/assessments/${a.id}`} available={a.available}>
                      {a.title}
                    </ContentLink>
                    <span className="ml-auto text-xs text-muted">{a.last_score === null ? "응시 기록 없음" : `최근 점수 ${a.last_score}`}</span>
                  </li>
                ))}
              </ul>
            ) : (
              <EmptyState>이 단원의 평가가 없다.</EmptyState>
            )}
          </Section>
        </div>

        <aside className="min-w-0">
          <Section title="숙달도">
            <Mastery unit={unit} />
          </Section>
          <Section title="선수 단원">
            {unit.prerequisite_units.length ? (
              <ul className="space-y-1 text-sm" data-testid="unit-prerequisites">
                {unit.prerequisite_units.map((u) => (
                  <li key={u.id} className="flex items-center gap-2">
                    <Link href={`/units/${u.id}`} className="hover:underline">
                      <span className="mr-1 font-mono text-xs text-muted">{u.id}</span>
                      {u.title}
                    </Link>
                    {u.available ? <StatusBadge status={itemStatus(u.status)} /> : <PendingBadge />}
                  </li>
                ))}
              </ul>
            ) : (
              <p className="text-sm text-muted">선수 단원이 없다.</p>
            )}
          </Section>
          <Section title="후속 단원">
            {unit.next_units.length ? (
              <ul className="space-y-1 text-sm" data-testid="unit-next">
                {unit.next_units.map((u) => (
                  <li key={u.id}>
                    <Link href={`/units/${u.id}`} className="hover:underline">
                      <span className="mr-1 font-mono text-xs text-muted">{u.id}</span>
                      {u.title}
                    </Link>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="text-sm text-muted">후속 단원이 없다.</p>
            )}
          </Section>
          {unit.available ? (
            <Section title="메모">
              <NotesPanel targetId={unit.id} />
            </Section>
          ) : null}
        </aside>
      </div>
    </div>
  );
}

"use client";

import Link from "next/link";
import { Badge, EmptyState, ErrorBox, Loading, PageHeader, Section } from "@/components/ui";
import { api, type AssessmentListItem } from "@/lib/api";
import { useApi } from "@/lib/hooks";
import { ASSESSMENT_KIND_LABEL, TRACK_LABEL, formatDateTime } from "@/lib/labels";

const GROUPS: { title: string; kinds: string[] }[] = [
  { title: "진단 평가", kinds: ["diagnostic"] },
  { title: "단원 평가", kinds: ["unit_pre", "unit_post"] },
];

function Row({ a }: { a: AssessmentListItem }) {
  return (
    <tr className="border-b border-border" data-testid={`assessment-row-${a.id}`}>
      <td className="py-2 pr-3">
        <Link href={`/assessments/${a.id}`} className="font-medium hover:underline">
          {a.title}
        </Link>
        <div className="font-mono text-xs text-subtle">{a.id}</div>
        {a.description ? <p className="mt-0.5 line-clamp-2 text-[13px] text-muted">{a.description}</p> : null}
      </td>
      <td className="py-2 pr-3">
        <Badge>{ASSESSMENT_KIND_LABEL[a.kind] ?? a.kind}</Badge>
      </td>
      <td className="py-2 pr-3 text-sm">
        {TRACK_LABEL[a.track] ?? a.track}
        {a.unit ? <span className="ml-1 font-mono text-xs text-muted">{a.unit}</span> : null}
      </td>
      <td className="py-2 pr-3 text-right tabular-nums">{a.questions}</td>
      <td className="py-2 pr-3 text-right tabular-nums">{a.attempts}</td>
      <td className="py-2 pr-3 text-right tabular-nums">{a.last_score ?? "-"}</td>
      <td className="py-2 font-mono text-xs text-muted">{formatDateTime(a.last_attempt_at)}</td>
    </tr>
  );
}

export default function AssessmentsPage() {
  const { data, error, loading, reload } = useApi("assessments", api.assessments);
  const items = data?.items ?? [];
  const grouped = GROUPS.map((g) => ({ ...g, items: items.filter((a) => g.kinds.includes(a.kind)) }));
  const others = items.filter((a) => !GROUPS.some((g) => g.kinds.includes(a.kind)));
  if (others.length) grouped.push({ title: "기타 평가", kinds: [], items: others });

  return (
    <div className="mx-auto max-w-6xl">
      <PageHeader title="평가">
        진단 평가로 시작점을 찾고, 단원 사전·사후 평가로 학습 전후의 이해도를 확인한다. 평가는 콘텐츠를 잠그지 않는다.
      </PageHeader>
      {loading ? <Loading /> : null}
      {error ? <ErrorBox title="평가 목록을 불러오지 못했다" error={error} onRetry={reload} /> : null}
      {data && !items.length ? <EmptyState>응시할 수 있는 평가가 아직 없다.</EmptyState> : null}
      {grouped
        .filter((g) => g.items.length)
        .map((g) => (
          <Section key={g.title} title={g.title}>
            <div className="overflow-x-auto">
              <table className="w-full min-w-[720px] text-sm">
                <thead>
                  <tr className="border-b border-border text-left text-xs text-muted">
                    <th className="py-2 pr-3 font-medium">평가</th>
                    <th className="py-2 pr-3 font-medium">종류</th>
                    <th className="py-2 pr-3 font-medium">트랙</th>
                    <th className="py-2 pr-3 text-right font-medium">문항</th>
                    <th className="py-2 pr-3 text-right font-medium">응시</th>
                    <th className="py-2 pr-3 text-right font-medium">최근 점수</th>
                    <th className="py-2 font-medium">최근 응시</th>
                  </tr>
                </thead>
                <tbody>
                  {g.items.map((a) => (
                    <Row key={a.id} a={a} />
                  ))}
                </tbody>
              </table>
            </div>
          </Section>
        ))}
    </div>
  );
}

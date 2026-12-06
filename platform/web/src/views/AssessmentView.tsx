"use client";

import Link from "next/link";
import { useState } from "react";
import { useConfirm } from "@/components/ConfirmDialog";
import { QuizQuestions, cleanAnswers, countUnanswered } from "@/components/Quiz";
import { Badge, Button, ErrorBox, Loading, Notice, PageHeader, PendingBadge, Section, StatusBadge } from "@/components/ui";
import { ApiError, api, type AssessmentResult, type QuizAnswers } from "@/lib/api";
import { useApi } from "@/lib/hooks";
import { ASSESSMENT_KIND_LABEL, TRACK_LABEL, classification, formatDateTime, formatPercent } from "@/lib/labels";

function ResultSummary({ result, isDiagnostic }: { result: AssessmentResult; isDiagnostic: boolean }) {
  const rec = result.recommendation;
  return (
    <div className="space-y-6" data-testid="assessment-result">
      <div className="flex flex-wrap items-baseline gap-3 rounded-md border border-border bg-surface p-4">
        <span className="text-3xl font-bold tabular-nums" data-testid="assessment-score">
          {result.score}점
        </span>
        <span className="text-sm text-muted">
          {result.passed}/{result.total} 문항 정답
        </span>
        <span className="ml-auto text-xs text-subtle">응시 {formatDateTime(result.created_at)}</span>
      </div>

      {rec ? (
        <section className="rounded-lg border border-accent/40 bg-accent-soft p-5" data-testid="recommendation">
          <div className="text-xs font-semibold text-accent">추천 시작점 ({TRACK_LABEL[rec.track] ?? rec.track})</div>
          <div className="mt-1 flex flex-wrap items-center gap-2">
            <span className="font-mono text-sm">{rec.start_unit}</span>
            <span className="text-lg font-semibold">{rec.start_unit_title}</span>
            {!rec.start_unit_available ? <PendingBadge /> : null}
          </div>
          <p className="mt-2 text-sm">{rec.reason}</p>
          <div className="mt-3 grid gap-2 text-sm sm:grid-cols-3">
            <div>
              <span className="text-xs text-muted">이미 이해</span>
              <p className="font-mono text-xs">{rec.mastered.join(", ") || "-"}</p>
            </div>
            <div>
              <span className="text-xs text-muted">복습 필요</span>
              <p className="font-mono text-xs">{rec.review.join(", ") || "-"}</p>
            </div>
            <div>
              <span className="text-xs text-muted">신규 학습</span>
              <p className="font-mono text-xs">{rec.new.join(", ") || "-"}</p>
            </div>
          </div>
          <Link
            href={`/units/${rec.start_unit}`}
            className="mt-4 inline-flex h-9 items-center rounded-md bg-accent px-4 text-sm font-medium text-accent-fg hover:opacity-90"
            data-testid="recommendation-link"
          >
            {rec.start_unit} 단원으로 이동
          </Link>
          {!rec.start_unit_available ? (
            <p className="mt-2 text-xs text-muted">이 단원은 아직 제작 중이다. 단원 페이지에서 계획을 확인하고, 대시보드의 다음 학습 추천을 따른다.</p>
          ) : null}
        </section>
      ) : isDiagnostic ? (
        <Notice>시작점 추천 정보가 없다.</Notice>
      ) : null}

      {result.per_unit.length ? (
        <Section title="단원별 분류">
          <table className="w-full text-sm" data-testid="per-unit">
            <thead>
              <tr className="border-b border-border text-left text-xs text-muted">
                <th className="py-1.5 pr-3 font-medium">단원</th>
                <th className="py-1.5 pr-3 text-right font-medium">정답</th>
                <th className="py-1.5 pr-3 text-right font-medium">비율</th>
                <th className="py-1.5 font-medium">분류</th>
              </tr>
            </thead>
            <tbody>
              {result.per_unit.map((u) => (
                <tr key={u.unit} className="border-b border-border">
                  <td className="py-1.5 pr-3">
                    <Link href={`/units/${u.unit}`} className="hover:underline">
                      <span className="mr-1 font-mono text-xs text-muted">{u.unit}</span>
                      {u.title}
                    </Link>
                  </td>
                  <td className="py-1.5 pr-3 text-right font-mono text-xs">
                    {u.correct}/{u.total}
                  </td>
                  <td className="py-1.5 pr-3 text-right tabular-nums">{formatPercent(u.ratio, 1)}</td>
                  <td className="py-1.5">
                    <StatusBadge status={classification(u.classification)} />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </Section>
      ) : null}
    </div>
  );
}

export function AssessmentView({ id }: { id: string }) {
  const { data: a, error, loading, reload } = useApi(`assessment:${id}`, () => api.assessment(id));
  const [answers, setAnswers] = useState<QuizAnswers>({});
  const [result, setResult] = useState<AssessmentResult | null>(null);
  const [busy, setBusy] = useState(false);
  const [submitError, setSubmitError] = useState<ApiError | null>(null);
  const [latestMsg, setLatestMsg] = useState<string | null>(null);
  const [dialog, confirm] = useConfirm();

  if (loading) return <Loading />;
  if (error) return <ErrorBox title="평가를 불러오지 못했다" error={error} onRetry={reload} />;
  if (!a) return null;

  const unanswered = countUnanswered(a.questions, answers);
  const isDiagnostic = a.kind === "diagnostic";

  const submit = async () => {
    if (unanswered > 0) {
      const ok = await confirm({
        title: "미응답 문항이 있다",
        body: `${unanswered}문항에 응답하지 않았다. 미응답 문항은 오답으로 처리된다. 그래도 제출하겠는가?`,
        confirmLabel: "제출",
      });
      if (!ok) return;
    }
    setBusy(true);
    setSubmitError(null);
    try {
      setResult(await api.submitAssessment(a.id, cleanAnswers(a.questions, answers)));
      window.scrollTo({ top: 0 });
    } catch (e) {
      setSubmitError(e instanceof ApiError ? e : new ApiError(0, "unknown", String(e)));
    } finally {
      setBusy(false);
    }
  };

  const showLatest = async () => {
    setLatestMsg(null);
    try {
      setResult(await api.latestAssessment(a.id));
    } catch (e) {
      setLatestMsg(e instanceof ApiError && e.status === 404 ? "이전 응시 기록이 없다." : e instanceof Error ? e.message : String(e));
    }
  };

  return (
    <div className="mx-auto max-w-[860px]">
      {dialog}
      <PageHeader
        eyebrow={
          <span className="flex flex-wrap items-center gap-2">
            <Link href="/assessments" className="hover:underline">
              평가
            </Link>
            <span aria-hidden="true">/</span>
            <Badge>{ASSESSMENT_KIND_LABEL[a.kind] ?? a.kind}</Badge>
            <span>{TRACK_LABEL[a.track] ?? a.track}</span>
            {a.unit ? <span className="font-mono">{a.unit}</span> : null}
          </span>
        }
        title={a.title}
      >
        <p>{a.description}</p>
        <p className="mt-1 text-xs text-subtle">
          {a.questions.length}문항{a.time_limit_minutes ? ` · 권장 시간 ${a.time_limit_minutes}분` : ""}
          {a.covers.length ? ` · 범위 ${a.covers.join(", ")}` : ""}
        </p>
      </PageHeader>

      {result ? (
        <>
          <ResultSummary result={result} isDiagnostic={isDiagnostic} />
          <Section title="문항별 결과와 해설" className="mt-8">
            <QuizQuestions questions={a.questions} answers={answers} onChange={() => undefined} results={result.questions} disabled />
          </Section>
          <Button
            onClick={() => {
              setResult(null);
              setAnswers({});
            }}
          >
            다시 응시
          </Button>
        </>
      ) : (
        <>
          {isDiagnostic ? (
            <Notice>
              진단 평가는 이미 이해한 단원과 처음부터 배워야 할 단원을 가려 시작점을 추천한다. 모르는 문항은 비워 두어도 된다. 추측으로 맞히면 추천이 부정확해진다.
            </Notice>
          ) : null}
          <div className="mb-4 flex justify-end">
            <Button size="sm" variant="ghost" onClick={() => void showLatest()}>
              지난 응시 결과 보기
            </Button>
          </div>
          {latestMsg ? <p className="mb-3 text-right text-xs text-muted">{latestMsg}</p> : null}
          <QuizQuestions questions={a.questions} answers={answers} onChange={setAnswers} />
          <div className="sticky bottom-0 mt-4 flex flex-wrap items-center gap-3 border-t border-border bg-bg py-3">
            <Button variant="primary" onClick={() => void submit()} busy={busy} data-testid="assessment-submit">
              제출
            </Button>
            <span className={unanswered ? "text-sm text-warning" : "text-sm text-muted"} data-testid="assessment-unanswered">
              {unanswered ? `미응답 ${unanswered}문항 / 전체 ${a.questions.length}문항` : `전체 ${a.questions.length}문항 응답`}
            </span>
          </div>
          {submitError ? <ErrorBox title="제출하지 못했다" error={submitError} /> : null}
        </>
      )}
    </div>
  );
}

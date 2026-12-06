"use client";

import { useState } from "react";
import { ApiError, api, type Exercise, type QuizAnswers, type QuizOutcome, type SubmissionDetail } from "@/lib/api";
import { formatDateTime } from "@/lib/labels";
import { Markdown } from "../Markdown";
import { QuizQuestions, cleanAnswers, countUnanswered } from "../Quiz";
import { Button, ErrorBox, Notice, StatusBadge, TabPanel, Tabs } from "../ui";
import { ExerciseHeader, type ExerciseLive } from "./ExerciseInfo";
import { HintsPanel } from "./HintsPanel";
import { SolutionPanel } from "./SolutionPanel";
import { SubmissionsPanel } from "./SubmissionsPanel";

/** 채점 방식이 quiz인 문제: 편집기 대신 문항 UI. 제출 후 문항별 정오·정답·해설을 보여 준다. */
export function QuizExercise({ ex }: { ex: Exercise }) {
  const questions = ex.quiz?.questions ?? [];
  const [answers, setAnswers] = useState<QuizAnswers>({});
  const [outcome, setOutcome] = useState<{ quiz: QuizOutcome; at: string; firstPass?: boolean; fromHistory?: boolean } | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<ApiError | null>(null);
  const [live, setLive] = useState<ExerciseLive>({
    status: ex.status,
    best_score: ex.best_score,
    attempts: ex.attempts,
    solution_unlocked: ex.solution_unlocked,
  });
  const [hintsOpened, setHintsOpened] = useState(ex.hints.opened);
  const [tab, setTab] = useState("hints");
  const [subsVersion, setSubsVersion] = useState(0);
  const unanswered = countUnanswered(questions, answers);

  const submit = async () => {
    setBusy(true);
    setError(null);
    try {
      const r = await api.submitQuiz(ex.id, cleanAnswers(questions, answers));
      if (r.quiz) setOutcome({ quiz: r.quiz, at: r.created_at, firstPass: r.first_pass });
      setLive((l) => ({ status: r.status, best_score: r.best_score, attempts: l.attempts + 1, solution_unlocked: r.solution_unlocked }));
      setSubsVersion((v) => v + 1);
    } catch (e) {
      setError(e instanceof ApiError ? e : new ApiError(0, "unknown", String(e)));
    } finally {
      setBusy(false);
    }
  };

  const loadHistory = (d: SubmissionDetail) => {
    if (d.answers) setAnswers(d.answers);
    if (d.quiz) setOutcome({ quiz: d.quiz, at: d.created_at, fromHistory: true });
  };

  return (
    <div className="mx-auto grid max-w-[1320px] gap-8 xl:grid-cols-[minmax(0,780px)_minmax(0,1fr)]">
      <div className="min-w-0">
        <ExerciseHeader ex={ex} live={live} />
        <Markdown compact testId="exercise-statement">
          {ex.statement_markdown}
        </Markdown>
        <div className="mt-6">
          <QuizQuestions
            questions={questions}
            answers={answers}
            onChange={(a) => {
              setAnswers(a);
              if (outcome) setOutcome(null);
            }}
            results={outcome?.quiz.questions}
          />
        </div>
        <div className="sticky bottom-0 mt-4 flex flex-wrap items-center gap-3 border-t border-border bg-bg py-3">
          <Button variant="primary" onClick={() => void submit()} busy={busy} disabled={questions.length === 0} data-testid="quiz-submit">
            제출
          </Button>
          <span className={unanswered ? "text-sm text-warning" : "text-sm text-muted"} data-testid="quiz-unanswered">
            {unanswered ? `미응답 ${unanswered}문항` : "모든 문항에 응답했다"}
          </span>
        </div>
        {error ? <ErrorBox title="제출하지 못했다" error={error} /> : null}
        {outcome ? (
          <section className="mt-4 rounded-md border border-border bg-surface p-4" data-testid="quiz-result" aria-live="polite">
            <div className="flex flex-wrap items-center gap-3">
              <StatusBadge
                status={outcome.quiz.status === "passed" ? { label: "통과", tone: "success" } : { label: "실패", tone: "danger" }}
                data-testid="result-status"
              />
              <span className="font-semibold tabular-nums" data-testid="result-score">
                {outcome.quiz.score}점
              </span>
              <span className="text-sm text-muted">
                {outcome.quiz.passed}/{outcome.quiz.total} 문항 정답
              </span>
              <span className="text-xs text-subtle">
                {outcome.fromHistory ? "제출 이력" : "제출"} {formatDateTime(outcome.at)}
              </span>
            </div>
            {outcome.firstPass ? <Notice tone="success" title="처음으로 통과했다">해설 탭에서 전체 해설을 볼 수 있다.</Notice> : null}
            <p className="mt-2 text-sm text-muted">문항별 정답과 해설은 위의 각 문항 아래에 표시된다. 답을 고치면 결과 표시가 사라지고 다시 제출할 수 있다.</p>
          </section>
        ) : null}
      </div>
      <aside className="min-w-0">
        <Tabs
          label="문제 보조 정보"
          active={tab}
          onChange={setTab}
          tabs={[
            { id: "hints", label: `힌트 ${hintsOpened.length}/${ex.hints.total}`, testId: "tab-hints" },
            { id: "solution", label: live.solution_unlocked ? "해설" : "해설 (잠김)", testId: "tab-solution" },
            { id: "history", label: "제출 이력", testId: "tab-history" },
          ]}
        />
        <TabPanel className="py-4">
          {tab === "hints" ? <HintsPanel exerciseId={ex.id} total={ex.hints.total} opened={hintsOpened} onOpened={setHintsOpened} /> : null}
          {tab === "solution" ? (
            <SolutionPanel
              exerciseId={ex.id}
              unlocked={live.solution_unlocked}
              passed={live.status === "passed"}
              onUnlocked={() => setLive((l) => ({ ...l, solution_unlocked: true }))}
            />
          ) : null}
          {tab === "history" ? <SubmissionsPanel exerciseId={ex.id} version={subsVersion} onSelect={loadHistory} /> : null}
        </TabPanel>
      </aside>
    </div>
  );
}

"use client";

import { useState } from "react";
import type { GradeResult, PublicTest, RunResult, TestResult } from "@/lib/api";
import { formatDuration, gradeStatus, runStatus, testStatus } from "@/lib/labels";
import { Badge, StatusBadge, cx } from "./ui";

function Output({ label, text, testId, emptyText = "(출력 없음)" }: { label: string; text: string; testId?: string; emptyText?: string }) {
  return (
    <div className="min-w-0">
      <div className="mb-1 text-xs font-medium text-muted">{label}</div>
      <pre className="output-block" data-testid={testId}>
        {text === "" ? <span className="text-subtle">{emptyText}</span> : text}
      </pre>
    </div>
  );
}

function RunnerLine({ runner, duration }: { runner: { mode: string | null; image: string | null }; duration: number }) {
  return (
    <span className="text-xs text-subtle">
      {formatDuration(duration)}
      {runner.mode ? ` · ${runner.mode}` : ""}
      {runner.image ? ` · ${runner.image}` : ""}
    </span>
  );
}

/** 프로그램 1회 실행 결과. expectedStdout이 주어지면 기대 출력과 나란히 비교한다. */
export function RunResultView({ result, expectedStdout, testIdPrefix }: { result: RunResult; expectedStdout?: string; testIdPrefix?: string }) {
  const st = runStatus(result.status);
  return (
    <div className="space-y-3" data-testid={testIdPrefix ? `${testIdPrefix}-run` : undefined}>
      <div className="flex flex-wrap items-center gap-2">
        <StatusBadge status={st} data-testid="result-status" />
        {result.exit_code !== null ? <span className="font-mono text-xs text-muted">종료 코드 {result.exit_code}</span> : null}
        {result.timed_out ? <Badge tone="warning">시간 제한 초과</Badge> : null}
        {result.truncated ? <Badge tone="warning">출력이 잘림</Badge> : null}
        <RunnerLine runner={result.runner} duration={result.duration_ms} />
      </div>
      {result.message ? <p className="text-sm">{result.message}</p> : null}
      {!result.compile.ok || result.compile.output ? (
        <Output label={result.compile.ok ? "컴파일 메시지" : "컴파일 오류"} text={result.compile.output} testId="run-compile-output" />
      ) : null}
      {result.compile.ok ? (
        expectedStdout !== undefined ? (
          <div className="grid gap-3 md:grid-cols-2">
            <Output label="기대 출력" text={expectedStdout} />
            <Output label="실제 출력 (stdout)" text={result.stdout} testId="run-stdout" />
          </div>
        ) : (
          <Output label="표준 출력 (stdout)" text={result.stdout} testId="run-stdout" />
        )
      ) : null}
      {result.stderr ? <Output label="표준 오류 (stderr)" text={result.stderr} testId="run-stderr" /> : null}
    </div>
  );
}

function TestRow({ t }: { t: TestResult }) {
  const st = testStatus(t.status);
  const hasIo = t.stdin !== undefined || t.expected !== undefined || t.actual !== undefined;
  const [open, setOpen] = useState(t.status !== "passed" && (!!t.message || hasIo));
  const expandable = !!t.message || hasIo;
  return (
    <li data-testid="test-row" data-status={t.status} data-group={t.group} className="border-b border-border last:border-b-0">
      <div className="flex items-center gap-2 px-3 py-1.5">
        <StatusBadge status={st} className="shrink-0" />
        <span className="min-w-0 flex-1 truncate text-sm" title={t.name}>
          {t.name}
        </span>
        <Badge tone="neutral" className="shrink-0">
          {t.group === "public" ? "공개" : "평가"}
        </Badge>
        <span className="w-14 shrink-0 text-right font-mono text-xs text-subtle">{formatDuration(t.duration_ms)}</span>
        {expandable ? (
          <button type="button" onClick={() => setOpen(!open)} aria-expanded={open} className="shrink-0 text-xs text-accent hover:underline">
            {open ? "접기" : "자세히"}
          </button>
        ) : (
          <span className="w-8 shrink-0" />
        )}
      </div>
      {open && expandable ? (
        <div className="space-y-2 px-3 pb-3">
          {t.message ? <pre className="output-block">{t.message}</pre> : null}
          {hasIo ? (
            <div className="grid gap-2 md:grid-cols-3">
              <Output label="입력" text={t.stdin ?? ""} emptyText="(빈 입력)" />
              <Output label="기대 출력" text={t.expected ?? ""} />
              <Output label="실제 출력" text={t.actual ?? ""} />
            </div>
          ) : null}
        </div>
      ) : null}
    </li>
  );
}

/** 채점 결과(공개 테스트 실행 또는 제출). */
export function GradeResultView({ result, passScore }: { result: GradeResult; passScore?: number }) {
  const st = gradeStatus(result.status);
  const publicTests = result.tests.filter((t) => t.group === "public");
  const hiddenTests = result.tests.filter((t) => t.group === "hidden");
  const killed = result.mutants.filter((m) => m.killed).length;
  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center gap-3">
        <StatusBadge status={st} data-testid="result-status" className="text-sm" />
        <span className="text-sm font-semibold tabular-nums" data-testid="result-score">
          {result.score}점
        </span>
        <span className="text-sm text-muted">
          테스트 {result.passed}/{result.total} 통과
        </span>
        <Badge tone="neutral">{result.scope === "public" ? "공개 테스트만 실행" : "전체 채점"}</Badge>
        {passScore !== undefined ? <span className="text-xs text-subtle">통과 기준 {passScore}점</span> : null}
        <RunnerLine runner={result.runner} duration={result.duration_ms} />
      </div>
      {result.message ? <p className="text-sm">{result.message}</p> : null}
      {!result.compile.ok || result.compile.output ? (
        <Output
          label={
            result.compile.ok
              ? "컴파일 메시지"
              : result.compile.stage === "tests"
                ? "컴파일 오류 (테스트 코드와 함께 컴파일하는 단계)"
                : "컴파일 오류"
          }
          text={result.compile.output}
          testId="compile-output"
        />
      ) : null}
      {!result.compile.ok && result.compile.stage === "tests" ? (
        <p className="text-sm text-warning" data-testid="compile-stage-tests">
          제출 코드는 컴파일되지만 테스트가 요구하는 이름·시그니처와 맞지 않는다. 문제 명세의 클래스·메서드(함수) 이름, 매개변수와 반환 타입을 확인한다.
        </p>
      ) : null}
      {result.status === "internal_error" ? (
        <p className="text-sm text-warning" data-testid="internal-error-hint">
          실행 환경 오류로 채점하지 못했다. 이 결과는 진도와 점수에 반영되지 않는다. 잠시 뒤 다시 시도한다.
        </p>
      ) : null}
      {result.tests.length ? (
        <div>
          <div className="mb-1 text-xs font-medium text-muted">
            테스트 (공개 {publicTests.length} · 평가 {hiddenTests.length})
          </div>
          <ul className="rounded-md border border-border bg-surface" data-testid="test-list">
            {[...publicTests, ...hiddenTests].map((t) => (
              <TestRow key={t.id} t={t} />
            ))}
          </ul>
          {hiddenTests.length ? <p className="mt-1 text-xs text-subtle">평가 테스트는 통과 여부와 소요 시간만 표시한다.</p> : null}
        </div>
      ) : null}
      {result.static_checks.length ? (
        <div data-testid="static-checks">
          <div className="mb-1 text-xs font-medium text-muted">정적 검사</div>
          <ul className="space-y-1 text-sm">
            {result.static_checks.map((c) => (
              <li key={c.id} className="flex flex-wrap items-baseline gap-2">
                <StatusBadge status={c.passed ? { label: "충족", tone: "success" } : { label: "위반", tone: "danger" }} />
                <span>{c.description}</span>
                {c.detail ? <span className="text-xs text-muted">{c.detail}</span> : null}
              </li>
            ))}
          </ul>
        </div>
      ) : null}
      {result.mutants.length ? (
        <div data-testid="mutants">
          <div className="mb-1 text-xs font-medium text-muted">
            변이 검출 {killed}/{result.mutants.length}
          </div>
          <ul className="space-y-1 text-sm">
            {result.mutants.map((m) => (
              <li key={m.id} className="flex flex-wrap items-baseline gap-2">
                <StatusBadge status={m.killed ? { label: "검출", tone: "success" } : { label: "미검출", tone: "danger" }} />
                <span className="font-mono text-xs text-muted">{m.id}</span>
                <span className={cx(!m.description && "text-subtle")}>{m.description ?? "검출하면 설명이 표시된다"}</span>
              </li>
            ))}
          </ul>
        </div>
      ) : null}
    </div>
  );
}

/** stdio 공개 케이스 중 입력이 같은 케이스의 기대 출력. */
export function expectedForStdin(tests: PublicTest[], stdin: string): string | undefined {
  const norm = (s: string) => s.replace(/\r\n?/g, "\n").replace(/\s+$/, "");
  const hit = tests.find((t) => t.kind === "case" && t.stdin !== undefined && norm(t.stdin) === norm(stdin));
  return hit?.expected;
}

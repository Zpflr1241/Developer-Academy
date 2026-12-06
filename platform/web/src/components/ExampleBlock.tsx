"use client";

import { useState } from "react";
import { ApiError, api, type ExampleRunResponse, type LessonExample } from "@/lib/api";
import { EXAMPLE_KIND_LABEL } from "@/lib/labels";
import { codeBlock, languageForPath } from "@/lib/markdown";
import { Markdown } from "./Markdown";
import { RunResultView } from "./Results";
import { Badge, Button, ErrorBox, StatusBadge, Tabs } from "./ui";

/** 강의 본문의 {{example:ID}} 자리에 들어가는 예제: 소스, 기대 결과, 실행 버튼, 실제 결과. */
export function ExampleBlock({ id, example }: { id: string; example: LessonExample | undefined }) {
  const [file, setFile] = useState(example?.files[0]?.path ?? "");
  const [running, setRunning] = useState(false);
  const [res, setRes] = useState<ExampleRunResponse | null>(null);
  const [err, setErr] = useState<ApiError | null>(null);

  if (!example) {
    return (
      <div className="my-5 rounded-md border border-warning/40 bg-warning-soft px-4 py-3 text-sm" data-testid={`example-${id}`}>
        예제 <code className="font-mono">{id}</code>의 정보를 찾을 수 없다.
      </div>
    );
  }

  const current = example.files.find((f) => f.path === file) ?? example.files[0];
  const exp = example.expected;
  const run = async () => {
    setRunning(true);
    setErr(null);
    try {
      setRes(await api.runExample(id));
    } catch (e) {
      setErr(e instanceof ApiError ? e : new ApiError(0, "unknown", String(e)));
    } finally {
      setRunning(false);
    }
  };

  return (
    <figure className="my-6 overflow-hidden rounded-lg border border-border-strong bg-surface" data-testid={`example-${id}`}>
      <figcaption className="flex flex-wrap items-center gap-2 border-b border-border bg-surface-2 px-3 py-2">
        <Badge tone={example.kind === "runnable" ? "info" : "warning"}>{EXAMPLE_KIND_LABEL[example.kind] ?? example.kind}</Badge>
        <span className="min-w-0 flex-1 text-sm font-semibold">{example.title}</span>
        <span className="font-mono text-xs text-subtle">{id}</span>
        <Button size="sm" variant="primary" onClick={run} busy={running} data-testid={`example-run-${id}`}>
          {running ? "실행 중" : "실행"}
        </Button>
      </figcaption>
      {example.files.length > 1 ? (
        <Tabs
          label={`${example.title} 파일`}
          size="sm"
          className="px-2"
          tabs={example.files.map((f) => ({ id: f.path, label: <span className="font-mono">{f.path}</span> }))}
          active={current?.path ?? ""}
          onChange={setFile}
        />
      ) : current ? (
        <div className="border-b border-border px-3 py-1 font-mono text-xs text-muted">{current.path}</div>
      ) : null}
      {current ? (
        <div className="px-3 [&_.prose-da_pre]:my-2 [&_.prose-da_pre]:max-h-[520px]">
          <Markdown compact>{codeBlock(current.content, languageForPath(current.path))}</Markdown>
        </div>
      ) : null}
      <div className="grid gap-3 border-t border-border px-3 py-3 md:grid-cols-2">
        {example.stdin ? (
          <div>
            <div className="mb-1 text-xs font-medium text-muted">표준 입력</div>
            <pre className="output-block">{example.stdin}</pre>
          </div>
        ) : null}
        {exp.stdout !== undefined ? (
          <div>
            <div className="mb-1 text-xs font-medium text-muted">기대 출력</div>
            <pre className="output-block">{exp.stdout}</pre>
          </div>
        ) : null}
        {exp.stdout_contains?.length ? (
          <div>
            <div className="mb-1 text-xs font-medium text-muted">출력에 포함되어야 하는 문자열</div>
            <ul className="space-y-1">
              {exp.stdout_contains.map((s) => (
                <li key={s}>
                  <code className="rounded bg-code-bg px-1 font-mono text-xs">{s}</code>
                </li>
              ))}
            </ul>
          </div>
        ) : null}
        {exp.error_contains?.length ? (
          <div>
            <div className="mb-1 text-xs font-medium text-muted">
              기대 오류 ({example.kind === "compile_error" ? "컴파일러 메시지" : "표준 오류"}에 포함)
            </div>
            <ul className="space-y-1">
              {exp.error_contains.map((s) => (
                <li key={s}>
                  <code className="rounded bg-code-bg px-1 font-mono text-xs">{s}</code>
                </li>
              ))}
            </ul>
          </div>
        ) : null}
      </div>
      {err || res ? (
        <div className="border-t border-border px-3 py-3" data-testid={`example-output-${id}`} aria-live="polite">
          {err ? <ErrorBox title="예제를 실행하지 못했다" error={err} /> : null}
          {res ? (
            <div className="space-y-2">
              <div className="flex items-center gap-2 text-sm">
                <span className="font-medium">실행 결과</span>
                <StatusBadge
                  status={res.matches_expected ? { label: "기대 결과와 일치", tone: "success" } : { label: "기대 결과와 다름", tone: "danger" }}
                  data-testid={`example-match-${id}`}
                />
              </div>
              <RunResultView result={res.result} />
            </div>
          ) : null}
        </div>
      ) : null}
    </figure>
  );
}

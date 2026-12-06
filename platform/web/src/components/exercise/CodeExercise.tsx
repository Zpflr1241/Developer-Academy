"use client";

import dynamic from "next/dynamic";
import { useCallback, useEffect, useRef, useState } from "react";
import { ApiError, api, type Exercise, type FileEntry, type GradeResult, type RunResult, type SubmissionDetail } from "@/lib/api";
import { formatDateTime } from "@/lib/labels";
import { useConfirm } from "../ConfirmDialog";
import { GradeResultView, RunResultView, expectedForStdin } from "../Results";
import { Button, ErrorBox, Loading, Notice, Spinner, TabPanel, Tabs, cx } from "../ui";
import { ExerciseHeader, PublicTestsPanel, StatementPanel, type ExerciseLive } from "./ExerciseInfo";
import { HintsPanel } from "./HintsPanel";
import { SolutionPanel } from "./SolutionPanel";
import { SubmissionsPanel } from "./SubmissionsPanel";

const CodeEditor = dynamic(() => import("../CodeEditor"), {
  ssr: false,
  loading: () => <Loading label="편집기를 불러오는 중" />,
});

type SaveState =
  | { kind: "clean"; at: string | null; note?: string }
  | { kind: "dirty" }
  | { kind: "saving" }
  | { kind: "saved"; at: string }
  | { kind: "error"; message: string };

type ResultState =
  | { source: "run"; kind: "program"; run: RunResult; stdin: string }
  | { source: "run"; kind: "tests"; grade: GradeResult }
  | { source: "submit"; grade: GradeResult | null; submissionId: number; firstPass: boolean; createdAt: string }
  | { source: "history"; detail: SubmissionDetail };

type EditorHook = {
  paths: () => string[];
  getValue: (path: string) => string | null;
  setValue: (path: string, text: string) => boolean;
  save: () => Promise<void>;
};

declare global {
  interface Window {
    __daEditor?: EditorHook;
  }
}

function initialFiles(ex: Exercise): FileEntry[] {
  const draft = new Map((ex.draft?.files ?? []).map((f) => [f.path, f.content]));
  return ex.starter.files.map((f) => ({ path: f.path, content: draft.get(f.path) ?? f.content }));
}

const AUTOSAVE_MS = 1500;

export function CodeExercise({ ex }: { ex: Exercise }) {
  const [files, setFiles] = useState<FileEntry[]>(() => initialFiles(ex));
  const filesRef = useRef(files);
  const [active, setActive] = useState<string>(ex.starter.files[0]?.path ?? ex.readonly_files[0]?.path ?? "");
  const [save, setSave] = useState<SaveState>({ kind: "clean", at: ex.draft?.updated_at ?? null, note: ex.draft ? undefined : "시작 코드" });
  const saveTimer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const dirtyRef = useRef(false);
  const isStdio = ex.grading.mode === "stdio";
  const firstCase = ex.public_tests.find((t) => t.kind === "case");
  const [stdin, setStdin] = useState(firstCase?.stdin ?? "");
  const [busy, setBusy] = useState<"run" | "submit" | null>(null);
  const [busySince, setBusySince] = useState(0);
  const [now, setNow] = useState(0);
  const [result, setResult] = useState<ResultState | null>(null);
  const [error, setError] = useState<ApiError | null>(null);
  const [live, setLive] = useState<ExerciseLive>({
    status: ex.status,
    best_score: ex.best_score,
    attempts: ex.attempts,
    solution_unlocked: ex.solution_unlocked,
  });
  const [hintsOpened, setHintsOpened] = useState(ex.hints.opened);
  const [leftTab, setLeftTab] = useState("statement");
  const [subsVersion, setSubsVersion] = useState(0);
  const [dialog, confirm] = useConfirm();
  const canRun = ex.grading.mode !== "rubric";

  const editablePaths = new Set(ex.starter.files.map((f) => f.path));
  const readonlyByPath = new Map(ex.readonly_files.map((f) => [f.path, f.content]));

  // ---------- 저장 ----------
  const doSave = useCallback(async () => {
    if (saveTimer.current) {
      clearTimeout(saveTimer.current);
      saveTimer.current = null;
    }
    const snapshot = filesRef.current;
    setSave({ kind: "saving" });
    try {
      const r = await api.saveDraft(ex.id, snapshot);
      if (filesRef.current === snapshot) {
        dirtyRef.current = false;
        setSave({ kind: "saved", at: r.updated_at });
      } else {
        setSave({ kind: "dirty" });
      }
    } catch (e) {
      setSave({ kind: "error", message: e instanceof ApiError ? e.message : String(e) });
    }
  }, [ex.id]);

  const [syncKey, setSyncKey] = useState(0);
  const updateFile = useCallback(
    (path: string, content: string, external = false) => {
      const cur = filesRef.current;
      const idx = cur.findIndex((f) => f.path === path);
      if (idx < 0 || cur[idx].content === content) return idx >= 0;
      const next = cur.map((f) => (f.path === path ? { ...f, content } : f));
      filesRef.current = next;
      dirtyRef.current = true;
      setFiles(next);
      if (external) setSyncKey((k) => k + 1);
      setSave({ kind: "dirty" });
      if (saveTimer.current) clearTimeout(saveTimer.current);
      saveTimer.current = setTimeout(() => void doSave(), AUTOSAVE_MS);
      return true;
    },
    [doSave],
  );

  // 페이지를 떠날 때 저장하지 않은 초안을 keepalive 요청으로 보낸다.
  useEffect(() => {
    const flush = () => {
      if (!dirtyRef.current) return;
      try {
        void fetch(`/api/exercises/${encodeURIComponent(ex.id)}/draft`, {
          method: "PUT",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ files: filesRef.current }),
          keepalive: true,
        });
        dirtyRef.current = false;
      } catch {
        // 무시: 다음 방문 때 마지막 저장본이 남아 있다.
      }
    };
    window.addEventListener("pagehide", flush);
    return () => {
      window.removeEventListener("pagehide", flush);
      flush();
      if (saveTimer.current) clearTimeout(saveTimer.current);
    };
  }, [ex.id]);

  // ---------- 실행·제출 ----------
  const startBusy = useCallback((kind: "run" | "submit") => {
    const t = Date.now();
    setBusy(kind);
    setBusySince(t);
    setNow(t);
    setError(null);
  }, []);

  const run = useCallback(async () => {
    if (busy || !canRun) return;
    startBusy("run");
    try {
      const r = await api.run(ex.id, filesRef.current, isStdio ? stdin : undefined);
      setResult(r.kind === "program" ? { source: "run", kind: "program", run: r.result, stdin } : { source: "run", kind: "tests", grade: r.result });
    } catch (e) {
      setError(e instanceof ApiError ? e : new ApiError(0, "unknown", String(e)));
    } finally {
      setBusy(null);
    }
  }, [busy, canRun, ex.id, isStdio, stdin, startBusy]);

  const submit = useCallback(async () => {
    if (busy) return;
    startBusy("submit");
    if (saveTimer.current) {
      clearTimeout(saveTimer.current);
      saveTimer.current = null;
    }
    const snapshot = filesRef.current;
    try {
      const r = await api.submitCode(ex.id, snapshot);
      setResult({ source: "submit", grade: r.result, submissionId: r.submission_id, firstPass: r.first_pass, createdAt: r.created_at });
      // internal_error 제출은 이력에만 남고 상태·시도 수·최고 점수를 바꾸지 않는다.
      if (r.result?.status === "internal_error") {
        setLive((l) => ({ ...l, solution_unlocked: r.solution_unlocked }));
      } else {
        setLive((l) => ({ status: r.status, best_score: r.best_score, attempts: l.attempts + 1, solution_unlocked: r.solution_unlocked }));
      }
      if (filesRef.current === snapshot) {
        dirtyRef.current = false;
        setSave({ kind: "saved", at: r.created_at });
      }
      setSubsVersion((v) => v + 1);
    } catch (e) {
      setError(e instanceof ApiError ? e : new ApiError(0, "unknown", String(e)));
    } finally {
      setBusy(null);
    }
  }, [busy, ex.id, startBusy]);

  const reset = async () => {
    const ok = await confirm({
      title: "시작 코드로 되돌린다",
      body: "저장된 초안을 지우고 편집 중인 모든 파일을 시작 코드로 바꾼다. 제출 기록은 남는다. 되돌릴 수 없다.",
      confirmLabel: "되돌리기",
      danger: true,
    });
    if (!ok) return;
    if (saveTimer.current) {
      clearTimeout(saveTimer.current);
      saveTimer.current = null;
    }
    try {
      await api.deleteDraft(ex.id);
      const starter = ex.starter.files.map((f) => ({ ...f }));
      filesRef.current = starter;
      dirtyRef.current = false;
      setFiles(starter);
      setSyncKey((k) => k + 1);
      setSave({ kind: "clean", at: null, note: "시작 코드" });
    } catch (e) {
      setError(e instanceof ApiError ? e : new ApiError(0, "unknown", String(e)));
    }
  };

  // 경과 시간 표시
  useEffect(() => {
    if (!busy) return;
    const t = setInterval(() => setNow(Date.now()), 1000);
    return () => clearInterval(t);
  }, [busy]);

  // 편집기 밖(표준 입력 칸 등)에서도 Ctrl+S, Ctrl+Enter를 처리한다. 편집기 안은 Monaco 액션이 처리한다.
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.defaultPrevented || !(e.ctrlKey || e.metaKey)) return;
      if (e.key === "s" || e.key === "S") {
        e.preventDefault();
        void doSave();
      } else if (e.key === "Enter") {
        e.preventDefault();
        void run();
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [doSave, run]);

  // E2E·개발용 편집기 훅: window.__daEditor.getValue(path) / setValue(path, text)
  useEffect(() => {
    window.__daEditor = {
      paths: () => filesRef.current.map((f) => f.path),
      getValue: (path) => filesRef.current.find((f) => f.path === path)?.content ?? null,
      setValue: (path, text) => updateFile(path, text, true),
      save: () => doSave(),
    };
    return () => {
      delete window.__daEditor;
    };
  }, [updateFile, doSave]);

  const loadSubmission = (d: SubmissionDetail) => {
    setResult({ source: "history", detail: d });
    setError(null);
  };
  const restoreSubmissionFiles = (d: SubmissionDetail) => {
    for (const f of d.files) if (editablePaths.has(f.path)) updateFile(f.path, f.content, true);
  };

  // ---------- 화면 ----------
  const activeReadonly = !editablePaths.has(active);
  const activeContent = activeReadonly ? (readonlyByPath.get(active) ?? "") : (files.find((f) => f.path === active)?.content ?? "");
  const saveLabel =
    save.kind === "dirty"
      ? "변경 사항 있음"
      : save.kind === "saving"
        ? "저장 중"
        : save.kind === "saved"
          ? `초안 저장됨 ${formatDateTime(save.at)}`
          : save.kind === "error"
            ? `저장 실패: ${save.message}`
            : save.note
              ? save.note
              : `초안 ${formatDateTime(save.at)}`;
  const elapsed = busy ? Math.max(0, Math.round((now - busySince) / 1000)) : 0;
  const passed = live.status === "passed";

  const leftTabs = [
    { id: "statement", label: "문제" },
    { id: "tests", label: "공개 테스트" },
    { id: "hints", label: `힌트 ${hintsOpened.length}/${ex.hints.total}`, testId: "tab-hints" },
    { id: "solution", label: live.solution_unlocked ? "해설" : "해설 (잠김)", testId: "tab-solution" },
    { id: "history", label: "제출 이력", testId: "tab-history" },
  ];

  return (
    <div className="flex flex-col gap-4 xl:h-[calc(100vh-6.5rem)] xl:flex-row">
      {dialog}
      {/* 왼쪽: 문제 정보 */}
      <div className="flex min-w-0 flex-col xl:w-[42%] xl:min-w-[420px]">
        <ExerciseHeader ex={ex} live={live} />
        <Tabs label="문제 정보" tabs={leftTabs} active={leftTab} onChange={setLeftTab} />
        <TabPanel className="min-h-0 flex-1 overflow-y-auto py-4 pr-1">
          {leftTab === "statement" ? <StatementPanel ex={ex} /> : null}
          {leftTab === "tests" ? (
            <PublicTestsPanel
              ex={ex}
              onUseStdin={
                isStdio
                  ? (s) => {
                      setStdin(s);
                    }
                  : undefined
              }
            />
          ) : null}
          {leftTab === "hints" ? (
            <HintsPanel exerciseId={ex.id} total={ex.hints.total} opened={hintsOpened} onOpened={setHintsOpened} />
          ) : null}
          {leftTab === "solution" ? (
            <SolutionPanel
              exerciseId={ex.id}
              unlocked={live.solution_unlocked}
              passed={passed}
              onUnlocked={() => setLive((l) => ({ ...l, solution_unlocked: true }))}
            />
          ) : null}
          {leftTab === "history" ? <SubmissionsPanel exerciseId={ex.id} version={subsVersion} onSelect={loadSubmission} /> : null}
        </TabPanel>
      </div>

      {/* 오른쪽: 편집기와 결과 */}
      <div className="flex min-w-0 flex-1 flex-col gap-2">
        <div className="flex flex-wrap items-center gap-2">
          <Button size="sm" onClick={() => void doSave()} disabled={save.kind === "saving"} data-testid="btn-save" title="저장 (Ctrl+S)">
            저장
          </Button>
          {canRun ? (
            <Button size="sm" onClick={() => void run()} busy={busy === "run"} disabled={busy !== null} data-testid="btn-run" title="실행 (Ctrl+Enter)">
              {ex.grading.mode === "stdio" ? "실행" : "공개 테스트 실행"}
            </Button>
          ) : null}
          <Button size="sm" variant="primary" onClick={() => void submit()} busy={busy === "submit"} disabled={busy !== null} data-testid="btn-submit">
            제출
          </Button>
          <Button size="sm" variant="ghost" onClick={() => void reset()} disabled={busy !== null} data-testid="btn-reset">
            시작 코드로 되돌리기
          </Button>
          <span
            className={cx("ml-auto text-xs", save.kind === "error" ? "text-danger" : save.kind === "dirty" ? "text-warning" : "text-muted")}
            data-testid="save-status"
            data-state={save.kind}
            aria-live="polite"
          >
            {saveLabel}
          </span>
        </div>

        <div className="flex min-h-[420px] flex-1 flex-col overflow-hidden rounded-md border border-border bg-surface" data-testid="exercise-editor">
          <Tabs
            label="편집 파일"
            size="sm"
            className="px-1"
            active={active}
            onChange={setActive}
            tabs={[
              ...ex.starter.files.map((f) => ({ id: f.path, label: <span className="font-mono">{f.path}</span>, testId: `file-tab-${f.path}` })),
              ...ex.readonly_files.map((f) => ({
                id: f.path,
                label: (
                  <span className="font-mono">
                    {f.path} <span className="font-sans text-[11px] text-subtle">읽기 전용</span>
                  </span>
                ),
                testId: `file-tab-${f.path}`,
              })),
            ]}
          />
          <div className="min-h-0 flex-1" style={{ height: 1 }}>
            {active ? (
              <CodeEditor
                modelPath={`file:///${ex.id}/${activeReadonly ? "readonly/" : ""}${active}`}
                filePath={active}
                value={activeContent}
                readOnly={activeReadonly}
                onChange={activeReadonly ? undefined : (v) => updateFile(active, v)}
                onSave={() => void doSave()}
                onRun={() => void run()}
                syncKey={syncKey}
              />
            ) : (
              <p className="p-4 text-sm text-muted">편집할 파일이 없다.</p>
            )}
          </div>
        </div>

        {isStdio ? (
          <div>
            <label htmlFor="stdin-input" className="mb-1 block text-xs font-medium text-muted">
              실행할 때 쓸 표준 입력
            </label>
            <textarea
              id="stdin-input"
              value={stdin}
              onChange={(e) => setStdin(e.target.value)}
              rows={3}
              spellCheck={false}
              className="w-full resize-y rounded-md border border-border bg-surface p-2 font-mono text-[13px]"
              data-testid="stdin-input"
            />
          </div>
        ) : null}

        <section
          aria-label="결과"
          className="min-h-[160px] overflow-y-auto rounded-md border border-border bg-surface p-3 xl:max-h-[42%] xl:shrink-0"
          data-testid="result-panel"
          aria-busy={busy !== null}
        >
          <ResultPanelBody
            busy={busy}
            elapsed={elapsed}
            error={error}
            result={result}
            ex={ex}
            onRestoreFiles={restoreSubmissionFiles}
          />
        </section>
      </div>
    </div>
  );
}

function ResultPanelBody({
  busy,
  elapsed,
  error,
  result,
  ex,
  onRestoreFiles,
}: {
  busy: "run" | "submit" | null;
  elapsed: number;
  error: ApiError | null;
  result: ResultState | null;
  ex: Exercise;
  onRestoreFiles: (d: SubmissionDetail) => void;
}) {
  if (busy) {
    return (
      <div role="status" className="flex items-center gap-2 text-sm text-muted">
        <Spinner />
        {busy === "run" ? "실행 중" : "채점 중"} ({elapsed}초 경과). 컴파일과 테스트에 수십 초에서 몇 분이 걸릴 수 있다.
      </div>
    );
  }
  if (error) {
    return (
      <ErrorBox
        title={error.code === "runner_unavailable" ? "실행 환경(Docker)을 쓸 수 없다" : "요청을 처리하지 못했다"}
        error={error}
      />
    );
  }
  if (!result) {
    return (
      <p className="text-sm text-muted">
        {ex.grading.mode === "stdio" ? "실행" : "공개 테스트 실행"}(Ctrl+Enter)은 기록에 남지 않는다. 제출하면 평가 테스트까지 채점하고 기록에 남긴다.
      </p>
    );
  }
  if (result.source === "run") {
    return (
      <div>
        <h2 className="mb-2 text-sm font-semibold">실행 결과 <span className="font-normal text-muted">(기록되지 않음)</span></h2>
        {result.kind === "program" ? (
          <RunResultView result={result.run} expectedStdout={expectedForStdin(ex.public_tests, result.stdin)} />
        ) : (
          <GradeResultView result={result.grade} />
        )}
      </div>
    );
  }
  if (result.source === "submit") {
    return (
      <div>
        <h2 className="mb-2 text-sm font-semibold">
          제출 결과 <span className="font-normal text-muted">#{result.submissionId} · {formatDateTime(result.createdAt)}</span>
        </h2>
        {result.firstPass ? <Notice tone="success" title="처음으로 통과했다">해설 탭에서 모범 답안과 해설을 볼 수 있다.</Notice> : null}
        {result.grade ? (
          <GradeResultView result={result.grade} passScore={ex.grading.pass_score} />
        ) : (
          <p className="text-sm">제출을 기록했다. 자가 점검 체크리스트로 스스로 평가한다.</p>
        )}
      </div>
    );
  }
  const d = result.detail;
  return (
    <div>
      <div className="mb-2 flex flex-wrap items-center gap-2">
        <h2 className="text-sm font-semibold">
          제출 이력 <span className="font-normal text-muted">#{d.id} · {formatDateTime(d.created_at)}</span>
        </h2>
        {d.files.length ? (
          <Button size="sm" className="ml-auto" onClick={() => onRestoreFiles(d)}>
            이 제출의 코드를 편집기로 불러오기
          </Button>
        ) : null}
      </div>
      {d.result ? <GradeResultView result={d.result} passScore={ex.grading.pass_score} /> : <p className="text-sm text-muted">채점 결과가 없는 제출이다.</p>}
    </div>
  );
}

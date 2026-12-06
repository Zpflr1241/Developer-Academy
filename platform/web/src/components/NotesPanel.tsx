"use client";

import { useEffect, useRef, useState } from "react";
import { ApiError, api } from "@/lib/api";
import { formatDateTime } from "@/lib/labels";
import { Button } from "./ui";

type SaveState = { kind: "idle" | "dirty" | "saving" | "saved" | "error"; message?: string; at?: string | null };

/** 단원·강의·문제에 붙는 개인 메모 하나(/api/notes). 입력을 멈추고 1.5초 뒤 자동 저장한다. */
export function NotesPanel({ targetId }: { targetId: string }) {
  const [body, setBody] = useState("");
  const [loaded, setLoaded] = useState(false);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [save, setSave] = useState<SaveState>({ kind: "idle" });
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const latest = useRef("");

  useEffect(() => {
    let cancelled = false;
    api.note(targetId).then(
      (n) => {
        if (cancelled) return;
        setBody(n.body ?? "");
        latest.current = n.body ?? "";
        setSave({ kind: "idle", at: n.updated_at });
        setLoaded(true);
      },
      (e: unknown) => {
        if (cancelled) return;
        setLoadError(e instanceof ApiError ? e.message : String(e));
        setLoaded(true);
      },
    );
    return () => {
      cancelled = true;
      if (timer.current) clearTimeout(timer.current);
    };
  }, [targetId]);

  const doSave = async () => {
    if (timer.current) clearTimeout(timer.current);
    const text = latest.current;
    setSave({ kind: "saving" });
    try {
      const n = await api.saveNote(targetId, text);
      setSave(latest.current === text ? { kind: "saved", at: n.updated_at } : { kind: "dirty" });
    } catch (e) {
      setSave({ kind: "error", message: e instanceof ApiError ? e.message : String(e) });
    }
  };

  const onChange = (v: string) => {
    setBody(v);
    latest.current = v;
    setSave({ kind: "dirty" });
    if (timer.current) clearTimeout(timer.current);
    timer.current = setTimeout(() => void doSave(), 1500);
  };

  const status =
    save.kind === "dirty"
      ? "변경 사항 있음"
      : save.kind === "saving"
        ? "저장 중"
        : save.kind === "saved"
          ? `저장됨 ${formatDateTime(save.at)}`
          : save.kind === "error"
            ? `저장 실패: ${save.message}`
            : save.at
              ? `마지막 저장 ${formatDateTime(save.at)}`
              : "";

  return (
    <div data-testid="notes-panel">
      <label htmlFor={`note-${targetId}`} className="mb-1 block text-sm font-medium">
        개인 메모
      </label>
      {loadError ? <p className="mb-1 text-xs text-danger">메모를 불러오지 못했다: {loadError}</p> : null}
      <textarea
        id={`note-${targetId}`}
        value={body}
        disabled={!loaded}
        onChange={(e) => onChange(e.target.value)}
        rows={6}
        placeholder="이 내용에 대해 기억할 점, 헷갈린 부분을 적는다."
        className="w-full resize-y rounded-md border border-border bg-surface p-2 text-sm leading-relaxed"
        data-testid="notes-input"
      />
      <div className="mt-1 flex items-center justify-between gap-2">
        <span className={save.kind === "error" ? "text-xs text-danger" : "text-xs text-muted"} aria-live="polite">
          {status}
        </span>
        <Button size="sm" onClick={() => void doSave()} disabled={!loaded || save.kind === "saving"}>
          저장
        </Button>
      </div>
    </div>
  );
}

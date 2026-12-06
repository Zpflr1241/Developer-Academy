"use client";

import Editor, { loader, type OnMount } from "@monaco-editor/react";
import type { editor as MonacoEditorNs } from "monaco-editor";
import { useEffect, useRef } from "react";
import { usePrefersDark } from "@/lib/hooks";
import { Loading } from "./ui";

// @monaco-editor/react의 기본 로더는 jsdelivr CDN에서 Monaco를 받는다.
// 외부 네트워크에 의존하지 않도록 scripts/copy-monaco.mjs가 복사한 로컬 자산(/monaco/vs)을 쓴다.
loader.config({ paths: { vs: "/monaco/vs" } });

export function monacoLanguage(path: string): string {
  const p = path.toLowerCase();
  if (p.endsWith(".java")) return "java";
  if (p.endsWith(".rs")) return "rust";
  if (p.endsWith(".toml")) return "ini";
  if (p.endsWith(".md")) return "markdown";
  if (p.endsWith(".json")) return "json";
  if (p.endsWith(".yaml") || p.endsWith(".yml")) return "yaml";
  return "plaintext";
}

export type CodeEditorProps = {
  modelPath: string;
  filePath: string;
  value: string;
  readOnly?: boolean;
  onChange?: (value: string) => void;
  onSave?: () => void;
  onRun?: () => void;
  height?: string;
  /** 바깥에서 내용을 바꿨을 때(되돌리기, 제출 코드 불러오기, 테스트 훅) 증가시킨다. 이때만 value를 편집기에 반영한다. */
  syncKey?: number;
};

/** Monaco 편집기. Ctrl+S(저장), Ctrl+Enter(실행) 단축키를 편집기 안에서도 처리한다. */
export default function CodeEditor({ modelPath, filePath, value, readOnly, onChange, onSave, onRun, height = "100%", syncKey = 0 }: CodeEditorProps) {
  const dark = usePrefersDark();
  const saveRef = useRef(onSave);
  const runRef = useRef(onRun);
  const valueRef = useRef(value);
  const editorRef = useRef<MonacoEditorNs.IStandaloneCodeEditor | null>(null);
  useEffect(() => {
    saveRef.current = onSave;
    runRef.current = onRun;
    valueRef.current = value;
  }, [onSave, onRun, value]);

  // 편집기는 비제어(defaultValue)로 쓴다. value를 매 입력마다 되먹이면 빠른 입력 중 늦게 도착한 값이
  // 모델을 덮어써 글자가 사라진다. 바깥에서 바꾼 경우(syncKey 증가)와 파일 전환 때만 모델과 맞춘다.
  useEffect(() => {
    const model = editorRef.current?.getModel();
    if (!model) return;
    const next = valueRef.current;
    if (model.getValue() !== next) {
      model.pushEditOperations([], [{ range: model.getFullModelRange(), text: next }], () => null);
    }
  }, [syncKey, modelPath]);

  const onMount: OnMount = (editor, monaco) => {
    editorRef.current = editor;
    editor.addAction({
      id: "devacademy.save",
      label: "저장",
      keybindings: [monaco.KeyMod.CtrlCmd | monaco.KeyCode.KeyS],
      run: () => saveRef.current?.(),
    });
    editor.addAction({
      id: "devacademy.run",
      label: "실행",
      keybindings: [monaco.KeyMod.CtrlCmd | monaco.KeyCode.Enter],
      run: () => runRef.current?.(),
    });
  };

  return (
    <Editor
      height={height}
      path={modelPath}
      language={monacoLanguage(filePath)}
      defaultValue={value}
      theme={dark ? "vs-dark" : "vs"}
      onChange={(v) => onChange?.(v ?? "")}
      onMount={onMount}
      loading={<Loading label="편집기를 불러오는 중" />}
      options={{
        readOnly,
        domReadOnly: readOnly,
        readOnlyMessage: { value: "읽기 전용 파일이다. 제출 시 원본으로 고정된다." },
        fontFamily: '"JetBrains Mono", "D2Coding", Consolas, monospace',
        fontSize: 14,
        lineHeight: 21,
        minimap: { enabled: false },
        scrollBeyondLastLine: false,
        automaticLayout: true,
        tabSize: 4,
        renderWhitespace: "selection",
        wordWrap: "off",
        fixedOverflowWidgets: true,
        ariaLabel: `${filePath} 코드 편집기${readOnly ? " (읽기 전용)" : ""}`,
      }}
    />
  );
}

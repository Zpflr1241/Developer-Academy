"use client";

import { useEffect, useId, useState } from "react";
import { usePrefersDark } from "@/lib/hooks";

type MermaidState = { key: string; svg: string | null; error: string | null };

let renderQueue: Promise<unknown> = Promise.resolve();

/** Mermaid 도식. 클라이언트에서 mermaid를 동적으로 불러와 SVG로 그린다. 문법 오류면 원본 코드와 안내를 보여 준다. */
export function Mermaid({ code }: { code: string }) {
  const dark = usePrefersDark();
  const rawId = useId();
  const key = `${dark ? "dark" : "light"}:${code}`;
  const [state, setState] = useState<MermaidState>({ key: "", svg: null, error: null });

  useEffect(() => {
    let cancelled = false;
    const domId = `mmd-${rawId.replace(/[^a-zA-Z0-9]/g, "")}-${Math.random().toString(36).slice(2, 8)}`;
    // mermaid는 전역 설정을 쓰므로 렌더링을 직렬화한다.
    const job = renderQueue.then(async () => {
      try {
        const mermaid = (await import("mermaid")).default;
        mermaid.initialize({
          startOnLoad: false,
          securityLevel: "strict",
          theme: dark ? "dark" : "default",
          fontFamily: '"Pretendard", "Apple SD Gothic Neo", "Malgun Gothic", "Noto Sans KR", system-ui, sans-serif',
          suppressErrorRendering: true,
        });
        const { svg } = await mermaid.render(domId, code);
        if (!cancelled) setState({ key, svg, error: null });
      } catch (err) {
        if (!cancelled) setState({ key, svg: null, error: err instanceof Error ? err.message : String(err) });
      } finally {
        // 렌더링 실패 시 mermaid가 body에 남기는 임시 요소를 정리한다.
        document.getElementById(domId)?.remove();
        document.getElementById(`d${domId}`)?.remove();
      }
    });
    renderQueue = job.catch(() => undefined);
    return () => {
      cancelled = true;
    };
  }, [key, code, dark, rawId]);

  const current = state.key === key ? state : null;
  if (current?.error) {
    return (
      <figure className="my-4 rounded-md border border-warning/40 bg-warning-soft p-3" data-testid="mermaid-error">
        <figcaption className="mb-2 text-sm font-semibold text-warning">도식을 그리지 못했다 (Mermaid 문법 오류). 원본 코드를 표시한다.</figcaption>
        <pre className="output-block">{code}</pre>
        <p className="mt-2 font-mono text-xs text-muted">{current.error.split("\n").slice(0, 4).join("\n")}</p>
      </figure>
    );
  }
  if (current?.svg) {
    return (
      <figure
        className="mermaid-figure my-5 flex justify-center overflow-x-auto rounded-md border border-border bg-surface p-3"
        data-testid="mermaid-diagram"
        // mermaid가 securityLevel strict로 생성한 SVG
        dangerouslySetInnerHTML={{ __html: current.svg }}
      />
    );
  }
  return (
    <div className="my-5 rounded-md border border-dashed border-border p-4 text-sm text-muted" role="status">
      도식을 그리는 중
    </div>
  );
}

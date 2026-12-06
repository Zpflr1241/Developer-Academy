"use client";

import { useCallback, useEffect, useRef, useState, type ReactNode } from "react";
import { Button } from "./ui";

type ConfirmOptions = {
  title: string;
  body: ReactNode;
  confirmLabel?: string;
  cancelLabel?: string;
  danger?: boolean;
  confirmTestId?: string;
};

type Pending = ConfirmOptions & { resolve: (ok: boolean) => void };

/**
 * 확인 대화 상자. 네이티브 <dialog>의 showModal을 써서 포커스 가두기와 Esc 닫기를 브라우저에 맡긴다.
 * 사용: const [dialog, confirm] = useConfirm(); ... if (await confirm({...})) {...}; return <>{dialog}...</>
 */
export function useConfirm(): [ReactNode, (opts: ConfirmOptions) => Promise<boolean>] {
  const [pending, setPending] = useState<Pending | null>(null);
  const confirm = useCallback(
    (opts: ConfirmOptions) =>
      new Promise<boolean>((resolve) => {
        setPending({ ...opts, resolve });
      }),
    [],
  );
  const close = useCallback(
    (ok: boolean) => {
      setPending((p) => {
        p?.resolve(ok);
        return null;
      });
    },
    [],
  );
  const dialog = pending ? <ConfirmDialog options={pending} onClose={close} /> : null;
  return [dialog, confirm];
}

function ConfirmDialog({ options, onClose }: { options: ConfirmOptions; onClose: (ok: boolean) => void }) {
  const ref = useRef<HTMLDialogElement>(null);
  const confirmRef = useRef<HTMLButtonElement>(null);
  useEffect(() => {
    const el = ref.current;
    if (el && !el.open) el.showModal();
    confirmRef.current?.focus();
  }, []);
  return (
    <dialog
      ref={ref}
      aria-labelledby="confirm-title"
      data-testid="confirm-dialog"
      onCancel={(e) => {
        e.preventDefault();
        onClose(false);
      }}
      className="m-auto w-[min(92vw,480px)] rounded-lg border border-border bg-surface p-0 text-fg shadow-xl backdrop:bg-black/40"
    >
      <div className="p-5">
        <h2 id="confirm-title" className="text-base font-semibold">
          {options.title}
        </h2>
        <div className="mt-2 text-sm leading-relaxed text-muted">{options.body}</div>
        <div className="mt-5 flex justify-end gap-2">
          <Button onClick={() => onClose(false)} data-testid="confirm-cancel">
            {options.cancelLabel ?? "취소"}
          </Button>
          <Button
            ref={confirmRef}
            variant={options.danger ? "danger" : "primary"}
            onClick={() => onClose(true)}
            data-testid={options.confirmTestId ?? "confirm-ok"}
          >
            {options.confirmLabel ?? "확인"}
          </Button>
        </div>
      </div>
    </dialog>
  );
}

"use client";

import { useCallback, useEffect, useState, useSyncExternalStore } from "react";
import { ApiError } from "./api";

type State<T> = { key: string | null; data: T | null; error: ApiError | null; version: number };

/**
 * key가 바뀌면 loader를 호출해 데이터를 가져온다. key가 null이면 호출하지 않는다.
 * loading은 "현재 key/버전의 응답을 아직 받지 못함"으로 계산한다(이펙트 안에서 동기 setState를 하지 않기 위해).
 */
export function useApi<T>(key: string | null, loader: () => Promise<T>) {
  const [version, setVersion] = useState(0);
  const [state, setState] = useState<State<T>>({ key: null, data: null, error: null, version: -1 });

  useEffect(() => {
    if (key === null) return;
    let cancelled = false;
    loader().then(
      (data) => {
        if (!cancelled) setState({ key, data, error: null, version });
      },
      (err: unknown) => {
        if (cancelled) return;
        const e = err instanceof ApiError ? err : new ApiError(0, "unknown", String(err));
        setState((prev) => ({ key, data: prev.key === key ? prev.data : null, error: e, version }));
      },
    );
    return () => {
      cancelled = true;
    };
    // loader는 key에 따라 결정되므로 의존성에서 제외한다.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key, version]);

  const reload = useCallback(() => setVersion((v) => v + 1), []);
  const setData = useCallback(
    (updater: (prev: T) => T) =>
      setState((prev) => (prev.data === null ? prev : { ...prev, data: updater(prev.data) })),
    [],
  );

  const sameKey = state.key === key;
  return {
    data: sameKey ? state.data : null,
    error: sameKey ? state.error : null,
    loading: key !== null && !sameKey,
    /** 다시 불러오는 중에도 직전 데이터를 유지한다. */
    refreshing: sameKey && state.version !== version,
    reload,
    setData,
  };
}

function subscribeMedia(query: string) {
  return (cb: () => void) => {
    const mql = window.matchMedia(query);
    mql.addEventListener("change", cb);
    return () => mql.removeEventListener("change", cb);
  };
}

export function useMediaQuery(query: string, serverValue = false): boolean {
  const subscribe = useCallback((cb: () => void) => subscribeMedia(query)(cb), [query]);
  return useSyncExternalStore(
    subscribe,
    () => window.matchMedia(query).matches,
    () => serverValue,
  );
}

export function usePrefersDark(): boolean {
  return useMediaQuery("(prefers-color-scheme: dark)");
}

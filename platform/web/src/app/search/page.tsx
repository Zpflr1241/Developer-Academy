"use client";

import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { Suspense, useState, type FormEvent } from "react";
import { Badge, Button, EmptyState, ErrorBox, Loading, PageHeader, PendingBadge } from "@/components/ui";
import { api, type SearchResponse } from "@/lib/api";
import { useApi } from "@/lib/hooks";
import { SEARCH_KIND_LABEL } from "@/lib/labels";
import { highlightTerms } from "@/lib/markdown";

function Highlighted({ text, query }: { text: string; query: string }) {
  return (
    <>
      {highlightTerms(text, query).map((p, i) => (p.match ? <mark key={i}>{p.text}</mark> : <span key={i}>{p.text}</span>))}
    </>
  );
}

function hrefFor(r: SearchResponse["results"][number]): string {
  return r.kind === "lesson" ? `/lessons/${r.id}` : r.kind === "exercise" ? `/exercises/${r.id}` : `/units/${r.id}`;
}

function SearchInner() {
  const params = useSearchParams();
  const router = useRouter();
  const q = (params.get("q") ?? "").trim();
  const [seen, setSeen] = useState(q);
  const [input, setInput] = useState(q);
  if (seen !== q) {
    setSeen(q);
    setInput(q);
  }
  const { data, error, loading, reload } = useApi(q ? `search:${q}` : null, () => api.search(q, 50));

  const onSubmit = (e: FormEvent) => {
    e.preventDefault();
    const v = input.trim();
    router.push(v ? `/search?q=${encodeURIComponent(v)}` : "/search");
  };

  return (
    <>
      <form onSubmit={onSubmit} role="search" className="mb-6 flex gap-2">
        <label htmlFor="search-page-input" className="sr-only">
          검색어
        </label>
        <input
          id="search-page-input"
          type="search"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="검색어 (공백으로 나눈 모든 단어를 포함하는 항목)"
          className="h-10 flex-1 rounded-md border border-border-strong bg-surface px-3"
          data-testid="search-page-input"
        />
        <Button type="submit" variant="primary" className="h-10">
          검색
        </Button>
      </form>
      {!q ? <EmptyState>강의 제목·본문·예제 소스, 문제 제목·명세, 단원 제목·목표에서 찾는다.</EmptyState> : null}
      {loading ? <Loading label="검색 중" /> : null}
      {error ? <ErrorBox title="검색하지 못했다" error={error} onRetry={reload} /> : null}
      {data ? (
        <>
          <p className="mb-3 text-sm text-muted" aria-live="polite" data-testid="search-total">
            &ldquo;{data.query}&rdquo; 검색 결과 {data.total}건{data.total > data.results.length ? ` (상위 ${data.results.length}건 표시)` : ""}
          </p>
          {data.results.length ? (
            <ol className="divide-y divide-border rounded-md border border-border bg-surface">
              {data.results.map((r) => (
                <li key={`${r.kind}-${r.id}`} className="px-4 py-3" data-testid="search-result" data-kind={r.kind} data-id={r.id}>
                  <div className="flex flex-wrap items-center gap-2">
                    <Badge tone={r.kind === "lesson" ? "info" : "neutral"}>{SEARCH_KIND_LABEL[r.kind] ?? r.kind}</Badge>
                    {r.available ? (
                      <Link href={hrefFor(r)} className="font-medium text-accent hover:underline" data-testid="search-result-link">
                        <Highlighted text={r.title} query={data.query} />
                      </Link>
                    ) : (
                      <>
                        <span className="font-medium text-muted">
                          <Highlighted text={r.title} query={data.query} />
                        </span>
                        <PendingBadge />
                      </>
                    )}
                    <span className="font-mono text-xs text-subtle">{r.id}</span>
                    {r.kind !== "unit" ? (
                      <span className="ml-auto text-xs text-muted">
                        <span className="font-mono">{r.unit}</span> {r.unit_title}
                      </span>
                    ) : null}
                  </div>
                  {r.snippet ? (
                    <p className="mt-1 line-clamp-3 text-sm text-muted">
                      <Highlighted text={r.snippet} query={data.query} />
                    </p>
                  ) : null}
                </li>
              ))}
            </ol>
          ) : (
            <EmptyState>검색 결과가 없다. 다른 단어나 더 짧은 검색어로 다시 찾아본다.</EmptyState>
          )}
        </>
      ) : null}
    </>
  );
}

export default function SearchPage() {
  return (
    <div className="mx-auto max-w-[860px]">
      <PageHeader title="검색" />
      <Suspense fallback={<Loading />}>
        <SearchInner />
      </Suspense>
    </div>
  );
}

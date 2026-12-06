"use client";

import Link from "next/link";
import { usePathname, useRouter, useSearchParams } from "next/navigation";
import { useState, type FormEvent } from "react";
import { cx } from "./ui";

const LINKS = [
  { href: "/", label: "대시보드", match: (p: string) => p === "/" },
  { href: "/curriculum", label: "교육과정", match: (p: string) => p.startsWith("/curriculum") || p.startsWith("/units") || p.startsWith("/lessons") || p.startsWith("/exercises") },
  { href: "/assessments", label: "평가", match: (p: string) => p.startsWith("/assessments") },
  { href: "/settings", label: "설정", match: (p: string) => p.startsWith("/settings") },
];

function NavSearch() {
  const router = useRouter();
  const params = useSearchParams();
  const pathname = usePathname();
  const urlQuery = pathname === "/search" ? (params.get("q") ?? "") : "";
  // URL의 검색어가 바뀌면 입력 칸도 따라간다(렌더링 중 상태 조정 패턴).
  const [seenQuery, setSeenQuery] = useState(urlQuery);
  const [value, setValue] = useState(urlQuery);
  if (seenQuery !== urlQuery) {
    setSeenQuery(urlQuery);
    setValue(urlQuery);
  }
  const onSubmit = (e: FormEvent) => {
    e.preventDefault();
    const q = value.trim();
    router.push(q ? `/search?q=${encodeURIComponent(q)}` : "/search");
  };
  return (
    <form role="search" onSubmit={onSubmit} className="flex min-w-0 flex-1 justify-end">
      <label htmlFor="nav-search" className="sr-only">
        교재와 문제 검색
      </label>
      <input
        id="nav-search"
        type="search"
        data-testid="nav-search-input"
        value={value}
        onChange={(e) => setValue(e.target.value)}
        placeholder="강의·문제·단원 검색"
        className="h-8 w-full max-w-72 rounded-md border border-border bg-surface px-2.5 text-sm placeholder:text-subtle"
      />
    </form>
  );
}

export function Nav({ searchSlot }: { searchSlot?: React.ReactNode }) {
  const pathname = usePathname();
  return (
    <header className="sticky top-0 z-30 border-b border-border bg-bg/95 backdrop-blur">
      <div className="mx-auto flex h-13 max-w-[1600px] items-center gap-4 px-4 lg:px-6">
        <Link href="/" className="shrink-0 text-[15px] font-bold tracking-tight">
          Developer Academy
        </Link>
        <nav aria-label="주 메뉴" className="flex min-w-0 items-center gap-0.5 overflow-x-auto">
          {LINKS.map((l) => {
            const active = l.match(pathname);
            return (
              <Link
                key={l.href}
                href={l.href}
                aria-current={active ? "page" : undefined}
                className={cx(
                  "whitespace-nowrap rounded-md px-2.5 py-1.5 text-sm",
                  active ? "bg-surface-2 font-semibold text-fg" : "text-muted hover:text-fg",
                )}
              >
                {l.label}
              </Link>
            );
          })}
        </nav>
        {searchSlot ?? <NavSearch />}
      </div>
    </header>
  );
}

export { NavSearch };

"use client";

import Link from "next/link";
import { useMemo, useState } from "react";
import { ExampleBlock } from "@/components/ExampleBlock";
import { Markdown } from "@/components/Markdown";
import { NotesPanel } from "@/components/NotesPanel";
import { Button, ContentLink, ErrorBox, Loading, Notice, StatusBadge } from "@/components/ui";
import { ApiError, api, type Lesson } from "@/lib/api";
import { useApi } from "@/lib/hooks";
import { exerciseStatus, formatDateTime } from "@/lib/labels";
import { extractH2, splitByExamples } from "@/lib/markdown";

function LessonBody({ lesson }: { lesson: Lesson }) {
  const segments = useMemo(() => splitByExamples(lesson.body_markdown), [lesson.body_markdown]);
  return (
    <div data-testid="lesson-body">
      {segments.map((s, i) =>
        s.type === "markdown" ? (
          <Markdown key={i}>{s.text}</Markdown>
        ) : (
          <ExampleBlock key={`${s.id}-${i}`} id={s.id} example={lesson.examples[s.id]} />
        ),
      )}
    </div>
  );
}

function CompleteToggle({ lesson, onChange }: { lesson: Lesson; onChange: (completed: boolean, at: string | null) => void }) {
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState<string | null>(null);
  const toggle = async () => {
    setBusy(true);
    setErr(null);
    try {
      const r = await api.setLessonComplete(lesson.id, !lesson.completed);
      onChange(r.completed, r.completed_at);
    } catch (e) {
      setErr(e instanceof ApiError ? e.message : String(e));
    } finally {
      setBusy(false);
    }
  };
  return (
    <div>
      <Button
        variant={lesson.completed ? "secondary" : "primary"}
        aria-pressed={lesson.completed}
        onClick={toggle}
        busy={busy}
        data-testid="lesson-complete-toggle"
        data-completed={lesson.completed ? "true" : "false"}
      >
        {lesson.completed ? "완료함 (취소하려면 누른다)" : "학습 완료로 표시"}
      </Button>
      {lesson.completed && lesson.completed_at ? (
        <p className="mt-1 text-xs text-muted">{formatDateTime(lesson.completed_at)}에 완료</p>
      ) : null}
      {err ? <p className="mt-1 text-xs text-danger">{err}</p> : null}
    </div>
  );
}

function PrevNext({ lesson }: { lesson: Lesson }) {
  return (
    <nav aria-label="이전·다음 강의" className="mt-10 grid grid-cols-2 gap-3 border-t border-border pt-4 text-sm">
      <div>
        {lesson.prev ? (
          <Link href={`/lessons/${lesson.prev.id}`} className="block rounded-md border border-border p-3 hover:bg-surface-2" data-testid="lesson-prev">
            <span className="text-xs text-muted">이전 강의</span>
            <span className="block font-medium">{lesson.prev.title}</span>
          </Link>
        ) : null}
      </div>
      <div className="text-right">
        {lesson.next ? (
          <Link href={`/lessons/${lesson.next.id}`} className="block rounded-md border border-border p-3 hover:bg-surface-2" data-testid="lesson-next">
            <span className="text-xs text-muted">다음 강의</span>
            <span className="block font-medium">{lesson.next.title}</span>
          </Link>
        ) : null}
      </div>
    </nav>
  );
}

export function LessonView({ id }: { id: string }) {
  const { data: lesson, error, loading, reload, setData } = useApi(`lesson:${id}`, () => api.lesson(id));
  const toc = useMemo(() => (lesson ? extractH2(lesson.body_markdown) : []), [lesson]);

  if (loading) return <Loading />;
  if (error) {
    if (error.code === "not_available") {
      return (
        <div className="mx-auto max-w-[760px]">
          <Notice title="준비 중인 강의">
            {id} 강의는 교육과정 계획에는 있지만 아직 제작되지 않았다.
          </Notice>
          <Link href="/curriculum" className="text-sm text-accent hover:underline">
            교육과정으로 돌아가기
          </Link>
        </div>
      );
    }
    return <ErrorBox title="강의를 불러오지 못했다" error={error} onRetry={reload} />;
  }
  if (!lesson) return null;

  return (
    <div className="mx-auto grid max-w-[1240px] gap-10 xl:grid-cols-[minmax(0,780px)_260px] xl:justify-center">
      <article className="min-w-0">
        <header className="mb-6 border-b border-border pb-5">
          <div className="mb-1 flex flex-wrap items-center gap-2 text-sm text-muted">
            <Link href={`/units/${lesson.unit}`} className="hover:underline">
              <span className="font-mono">{lesson.unit}</span> {lesson.unit_title}
            </Link>
            <span aria-hidden="true">/</span>
            <span>강의 {lesson.order}</span>
            <span className="font-mono text-xs">{lesson.id}</span>
          </div>
          <h1 className="text-[1.75rem] font-bold leading-tight tracking-tight">{lesson.title}</h1>
          {lesson.summary ? <p className="mt-2 text-[15px] leading-relaxed text-muted">{lesson.summary}</p> : null}
          <div className="mt-3 flex flex-wrap items-center gap-x-4 gap-y-1 text-xs text-muted">
            <span>예상 학습 시간 {lesson.estimated_minutes}분</span>
            {lesson.completed ? <StatusBadge status={{ label: "완료", tone: "success" }} /> : null}
          </div>
          {lesson.prerequisites.length ? (
            <div className="mt-3 text-sm">
              <span className="mr-2 text-muted">선수 학습</span>
              {lesson.prerequisites.map((p, i) => (
                <span key={p.id}>
                  {i > 0 ? ", " : ""}
                  <ContentLink
                    href={p.kind === "unit" ? `/units/${p.id}` : p.kind === "lesson" ? `/lessons/${p.id}` : `/exercises/${p.id}`}
                    available={p.available || p.kind === "unit"}
                  >
                    {p.title || p.id}
                  </ContentLink>
                </span>
              ))}
            </div>
          ) : null}
        </header>

        <LessonBody lesson={lesson} />

        <section className="mt-10 rounded-md border border-border bg-surface p-4" aria-label="학습 완료">
          <CompleteToggle lesson={lesson} onChange={(completed, at) => setData((l) => ({ ...l, completed, completed_at: at }))} />
        </section>

        <PrevNext lesson={lesson} />
      </article>

      <aside className="min-w-0 xl:order-none">
        <div className="space-y-6 xl:sticky xl:top-20 xl:max-h-[calc(100vh-6rem)] xl:overflow-y-auto">
          {toc.length ? (
            <nav aria-label="목차" data-testid="lesson-toc">
              <h2 className="mb-2 text-xs font-semibold text-muted">목차</h2>
              <ol className="space-y-1 border-l border-border text-sm">
                {toc.map((t) => (
                  <li key={t.id}>
                    <a href={`#${t.id}`} className="-ml-px block border-l-2 border-transparent py-0.5 pl-3 text-muted hover:border-accent hover:text-fg">
                      {t.text}
                    </a>
                  </li>
                ))}
              </ol>
            </nav>
          ) : null}
          {lesson.related_exercises.length ? (
            <div data-testid="related-exercises">
              <h2 className="mb-2 text-xs font-semibold text-muted">관련 실습</h2>
              <ul className="space-y-1.5 text-sm">
                {lesson.related_exercises.map((e) => (
                  <li key={e.id} className="flex flex-wrap items-center gap-1.5">
                    <ContentLink href={`/exercises/${e.id}`} available={e.available}>
                      <span className="font-mono text-xs">{e.id}</span> {e.title}
                    </ContentLink>
                    {e.available ? <StatusBadge status={exerciseStatus(e.status)} /> : null}
                  </li>
                ))}
              </ul>
            </div>
          ) : null}
          <NotesPanel targetId={lesson.id} />
        </div>
      </aside>
    </div>
  );
}

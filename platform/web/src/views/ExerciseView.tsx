"use client";

import Link from "next/link";
import { CodeExercise } from "@/components/exercise/CodeExercise";
import { QuizExercise } from "@/components/exercise/QuizExercise";
import { ErrorBox, Loading, Notice } from "@/components/ui";
import { api } from "@/lib/api";
import { useApi } from "@/lib/hooks";

export function ExerciseView({ id }: { id: string }) {
  const { data: ex, error, loading, reload } = useApi(`exercise:${id}`, () => api.exercise(id));
  if (loading) return <Loading />;
  if (error) {
    if (error.code === "not_available") {
      return (
        <div className="mx-auto max-w-[760px]">
          <Notice title="준비 중인 문제">{id} 문제는 교육과정 계획에는 있지만 아직 제작되지 않았다.</Notice>
          <Link href="/curriculum" className="text-sm text-accent hover:underline">
            교육과정으로 돌아가기
          </Link>
        </div>
      );
    }
    return <ErrorBox title="문제를 불러오지 못했다" error={error} onRetry={reload} />;
  }
  if (!ex) return null;
  return ex.grading.mode === "quiz" ? <QuizExercise ex={ex} /> : <CodeExercise ex={ex} />;
}

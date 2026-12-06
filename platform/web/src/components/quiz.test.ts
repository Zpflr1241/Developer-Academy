import { describe, expect, it } from "vitest";
import type { QuizQuestionPublic } from "@/lib/api";
import { cleanAnswers, countUnanswered } from "./Quiz";

const qs: QuizQuestionPublic[] = [
  { id: "Q1", type: "single", prompt: "", options: [{ id: "A", text: "a" }] },
  { id: "Q2", type: "multi", prompt: "", options: [{ id: "A", text: "a" }] },
  { id: "Q3", type: "text", prompt: "" },
];

describe("퀴즈 응답 정리", () => {
  it("미응답 문항 수를 센다", () => {
    expect(countUnanswered(qs, {})).toBe(3);
    expect(countUnanswered(qs, { Q1: "A", Q2: [], Q3: "  " })).toBe(2);
    expect(countUnanswered(qs, { Q1: "A", Q2: ["A"], Q3: "9 9" })).toBe(0);
  });
  it("미응답 문항은 제출 본문에서 뺀다(텍스트 답의 내부 공백·줄바꿈은 유지)", () => {
    expect(cleanAnswers(qs, { Q1: "A", Q2: [], Q3: "1\n2 " })).toEqual({ Q1: "A", Q3: "1\n2 " });
  });
});

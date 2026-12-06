import { describe, expect, it } from "vitest";
import { parseErrorBody } from "./api";
import { formatPercent, gradeStatus, recommendationHref, runStatus, testStatus } from "./labels";

describe("상태 라벨", () => {
  it("채점 상태를 한국어 라벨과 색조로 바꾼다", () => {
    expect(gradeStatus("passed")).toEqual({ label: "통과", tone: "success" });
    expect(gradeStatus("failed")).toEqual({ label: "실패", tone: "danger" });
    expect(gradeStatus("compile_error").label).toBe("컴파일 오류");
    expect(gradeStatus("timeout")).toEqual({ label: "시간 초과", tone: "warning" });
    expect(testStatus("skipped").tone).toBe("neutral");
    expect(runStatus("runtime_error").label).toBe("실행 오류");
  });
  it("알 수 없는 값도 라벨을 만든다", () => {
    expect(gradeStatus("weird")).toEqual({ label: "알 수 없음(weird)", tone: "neutral" });
  });
});

describe("formatPercent", () => {
  it("null은 미측정, 0~1 척도를 백분율로", () => {
    expect(formatPercent(null)).toBe("미측정");
    expect(formatPercent(0.75, 1)).toBe("75%");
    expect(formatPercent(62.4)).toBe("62.4%");
    expect(formatPercent(2 / 3, 1)).toBe("66.7%");
  });
});

describe("recommendationHref", () => {
  it("추천 종류별 경로", () => {
    expect(recommendationHref("diagnostic", "DIAG-JAVA")).toBe("/assessments/DIAG-JAVA");
    expect(recommendationHref("lesson", "J04-L01")).toBe("/lessons/J04-L01");
    expect(recommendationHref("exercise", "J04-E02")).toBe("/exercises/J04-E02");
    expect(recommendationHref("none", null)).toBeNull();
  });
});

describe("parseErrorBody", () => {
  it("계약의 detail 객체에서 메시지를 뽑는다", () => {
    expect(parseErrorBody(404, { detail: { code: "not_found", message: "문제를 찾을 수 없다: J04-E99" } })).toEqual({
      code: "not_found",
      message: "문제를 찾을 수 없다: J04-E99",
    });
  });
  it("FastAPI 422 배열을 요약한다", () => {
    const r = parseErrorBody(422, { detail: [{ loc: ["body", "files"], msg: "Field required" }] });
    expect(r.code).toBe("validation_error");
    expect(r.message).toContain("body.files: Field required");
  });
  it("본문이 없으면 HTTP 상태로 안내한다", () => {
    expect(parseErrorBody(500, null).message).toContain("HTTP 500");
  });
});

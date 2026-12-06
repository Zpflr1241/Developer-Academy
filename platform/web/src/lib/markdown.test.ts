import { describe, expect, it } from "vitest";
import { codeBlock, extractH2, highlightTerms, internalHref, slugify, splitByExamples } from "./markdown";

describe("splitByExamples", () => {
  it("지시문 줄을 기준으로 Markdown과 예제를 번갈아 나눈다", () => {
    const body = "## 실행 예제\n\n설명\n\n{{example:J04-L02-X01}}\n\n분석 문단\n{{example:J04-L02-X02}}\n";
    expect(splitByExamples(body)).toEqual([
      { type: "markdown", text: "## 실행 예제\n\n설명\n" },
      { type: "example", id: "J04-L02-X01" },
      { type: "markdown", text: "\n분석 문단" },
      { type: "example", id: "J04-L02-X02" },
    ]);
  });

  it("앞뒤 공백은 허용하지만 문장 속 지시문은 바꾸지 않는다", () => {
    const segs = splitByExamples("  {{example:R04-L03-X02}}  \n문장 속 {{example:X}} 는 그대로");
    expect(segs[0]).toEqual({ type: "example", id: "R04-L03-X02" });
    expect(segs[1]).toEqual({ type: "markdown", text: "문장 속 {{example:X}} 는 그대로" });
  });

  it("코드 블록 안의 지시문은 본문으로 남긴다", () => {
    const body = "```markdown\n{{example:J04-L02-X01}}\n```\n{{example:A-1}}";
    const segs = splitByExamples(body);
    expect(segs).toHaveLength(2);
    expect(segs[0].type).toBe("markdown");
    expect(segs[1]).toEqual({ type: "example", id: "A-1" });
  });

  it("~~~ 펜스와 더 긴 백틱 펜스도 인식한다", () => {
    const body = "~~~\n{{example:A}}\n~~~\n````\n```\n{{example:B}}\n```\n````\n{{example:C}}";
    const ids = splitByExamples(body).filter((s) => s.type === "example");
    expect(ids).toEqual([{ type: "example", id: "C" }]);
  });

  it("CRLF 줄 끝을 처리한다", () => {
    expect(splitByExamples("a\r\n{{example:X1}}\r\nb")).toEqual([
      { type: "markdown", text: "a" },
      { type: "example", id: "X1" },
      { type: "markdown", text: "b" },
    ]);
  });
});

describe("extractH2", () => {
  it("코드 블록 밖의 H2만 목차로 뽑고 인라인 서식을 걷어 낸다", () => {
    const body = "# 제목\n## 학습 목표\n```\n## 코드 속 제목\n```\n### 하위\n## `int[]`와 **참조**\n";
    expect(extractH2(body)).toEqual([
      { id: slugify("학습 목표"), text: "학습 목표" },
      { id: slugify("int[]와 참조"), text: "int[]와 참조" },
    ]);
  });
});

describe("slugify", () => {
  it("한글을 유지하고 공백을 하이픈으로 바꾼다", () => {
    expect(slugify("흔한 오해와 실패 원인")).toBe("h-흔한-오해와-실패-원인");
    expect(slugify("  ")).toBe("h-section");
  });
});

describe("internalHref", () => {
  it("lesson/exercise/unit 스킴을 앱 경로로 바꾼다", () => {
    expect(internalHref("lesson:J04-L02")).toBe("/lessons/J04-L02");
    expect(internalHref("exercise:J04-E03")).toBe("/exercises/J04-E03");
    expect(internalHref("unit:J05")).toBe("/units/J05");
  });
  it("내부 링크가 아니면 null", () => {
    expect(internalHref("https://docs.oracle.com")).toBeNull();
    expect(internalHref("javascript:alert(1)")).toBeNull();
    expect(internalHref("lesson:../x")).toBeNull();
  });
});

describe("codeBlock", () => {
  it("내용 속 백틱보다 긴 펜스를 쓴다", () => {
    expect(codeBlock("a ``` b", "java")).toBe("````java\na ``` b\n````");
    expect(codeBlock("x\n", "rust")).toBe("```rust\nx\n```");
  });
});

describe("highlightTerms", () => {
  it("검색어를 대소문자 구분 없이 강조한다", () => {
    expect(highlightTerms("Array 별칭과 array", "array 별칭")).toEqual([
      { text: "Array", match: true },
      { text: " ", match: false },
      { text: "별칭", match: true },
      { text: "과 ", match: false },
      { text: "array", match: true },
    ]);
  });
  it("정규식 특수 문자를 이스케이프한다", () => {
    expect(highlightTerms("int[] a", "int[]")).toEqual([
      { text: "int[]", match: true },
      { text: " a", match: false },
    ]);
  });
});

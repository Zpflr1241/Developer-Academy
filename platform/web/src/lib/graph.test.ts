import { describe, expect, it } from "vitest";
import { computeLevels, relationsFor } from "./graph";

const edges = [
  { from: "J01", to: "J02" },
  { from: "J02", to: "J03" },
  { from: "J03", to: "J04" },
  { from: "J04", to: "J05" },
  { from: "J05", to: "J06" },
  { from: "J03", to: "R01" },
];

describe("relationsFor", () => {
  it("직접·간접 선수와 후속 단원을 구분한다", () => {
    const r = relationsFor("J04", edges);
    expect(r.get("J04")).toBe("selected");
    expect(r.get("J03")).toBe("prerequisite");
    expect(r.get("J01")).toBe("prerequisite-indirect");
    expect(r.get("J05")).toBe("successor");
    expect(r.get("J06")).toBe("successor-indirect");
    expect(r.has("R01")).toBe(false);
  });
  it("선택이 없으면 빈 결과", () => {
    expect(relationsFor(null, edges).size).toBe(0);
  });
});

describe("computeLevels", () => {
  it("선수 사슬의 최대 깊이를 구하고 순환에서 멈춘다", () => {
    const lv = computeLevels(["J01", "J02", "J03", "J04", "J05", "J06", "R01"], edges);
    expect(lv.get("J01")).toBe(0);
    expect(lv.get("J04")).toBe(3);
    expect(lv.get("R01")).toBe(3);
    const cyc = computeLevels(["A", "B"], [{ from: "A", to: "B" }, { from: "B", to: "A" }]);
    expect(cyc.size).toBe(2);
  });
});

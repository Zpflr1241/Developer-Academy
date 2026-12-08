import { existsSync, readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { CONTENT, expect, test } from "./fixtures";

// 시나리오 2-3: 제작된 모든 강의가 실제 브라우저에서 온전히 그려지는지 확인한다.
// 정적 검증기는 Mermaid 문법과 수식 오류를 판단하지 못하므로, 강의마다 본문을 열어
// 도식이 모두 SVG로 그려졌는지, 수식 오류 표시가 없는지, 예제 지시문이 모두 예제 상자로 바뀌었는지 본다.

type LessonFile = { id: string; mermaid: number; examples: string[] };

function authoredUnits(): { unit: string; lessons: LessonFile[] }[] {
  const out: { unit: string; lessons: LessonFile[] }[] = [];
  const unitsRoot = join(CONTENT, "units");
  for (const track of readdirSync(unitsRoot).sort()) {
    for (const unit of readdirSync(join(unitsRoot, track)).sort()) {
      const lessonsDir = join(unitsRoot, track, unit, "lessons");
      if (!existsSync(join(unitsRoot, track, unit, "unit.yaml")) || !existsSync(lessonsDir)) continue;
      const lessons: LessonFile[] = [];
      for (const id of readdirSync(lessonsDir).sort()) {
        const file = join(lessonsDir, id, "lesson.md");
        if (!existsSync(file)) continue;
        const text = readFileSync(file, "utf8");
        lessons.push({
          id,
          mermaid: (text.match(/^```mermaid\s*$/gm) ?? []).length,
          examples: [...text.matchAll(/^\{\{example:([A-Z0-9-]+)\}\}\s*$/gm)].map((m) => m[1]),
        });
      }
      if (lessons.length > 0) out.push({ unit, lessons });
    }
  }
  return out;
}

const units = authoredUnits();

test("2-3. 강의 렌더링 점검 대상: 제작된 단원과 강의가 있다", () => {
  expect(units.length).toBeGreaterThanOrEqual(2);
  expect(units.flatMap((u) => u.lessons).length).toBeGreaterThanOrEqual(12);
});

for (const { unit, lessons } of units) {
  test(`2-3. 강의 렌더링(${unit}): 강의 ${lessons.length}개의 도식·수식·예제가 오류 없이 그려진다`, async ({ page }) => {
    test.setTimeout(60_000 + lessons.length * 45_000);
    for (const lesson of lessons) {
      await test.step(lesson.id, async () => {
        await page.goto(`/lessons/${lesson.id}`);
        const body = page.getByTestId("lesson-body");
        await expect(body).toBeVisible();
        await expect(body.locator("h2", { hasText: "학습 목표" })).toBeVisible();
        // 도식: 원본의 mermaid 블록 수만큼 SVG가 그려지고 오류 표시는 없어야 한다
        await expect(body.getByTestId("mermaid-diagram"), `${lesson.id}: 도식 수`).toHaveCount(lesson.mermaid, { timeout: 40_000 });
        await expect(body.getByTestId("mermaid-error"), `${lesson.id}: Mermaid 문법 오류`).toHaveCount(0);
        for (let i = 0; i < lesson.mermaid; i++) {
          await expect(body.getByTestId("mermaid-diagram").nth(i).locator("svg").first()).toBeAttached();
        }
        // 수식: KaTeX가 해석하지 못한 수식은 katex-error로 표시된다
        await expect(body.locator(".katex-error"), `${lesson.id}: 수식 오류`).toHaveCount(0);
        // 예제: 지시문이 모두 예제 상자로 바뀌고 본문에 지시문 글자가 남지 않는다
        for (const xid of lesson.examples) {
          await expect(body.getByTestId(`example-${xid}`), `${lesson.id}: 예제 ${xid}`).toHaveCount(1);
          await expect(body.getByTestId(`example-run-${xid}`), `${lesson.id}: 예제 ${xid}를 찾지 못했다는 표시`).toHaveCount(1);
        }
        await expect(body.getByText("{{example:", { exact: false })).toHaveCount(0);
        // 접어 둔 모범 설명(details)이 실제 요소로 그려진다
        expect(await body.locator("details").count(), `${lesson.id}: 자기 설명 확인 문제의 모범 설명`).toBeGreaterThanOrEqual(3);
      });
    }
  });
}

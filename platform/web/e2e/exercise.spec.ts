import { readFileSync } from "node:fs";
import { join } from "node:path";
import {
  editorPaths,
  exerciseDir,
  expect,
  getEditorValue,
  norm,
  readTree,
  setEditorValue,
  test,
  waitForEditor,
  waitForResult,
} from "./fixtures";

// 시나리오 4, 5, 8: 코드 문제(Java, Rust)와 진도 반영. 같은 학습 데이터를 이어서 쓰므로 순서대로 실행한다.
test.describe.configure({ mode: "serial" });

const J04_E02 = exerciseDir("java", "J04", "J04-E02");
const R04_E03 = exerciseDir("rust", "R04", "R04-E03");

test("4. 코드 문제(Java J04-E02): 초안 저장 → 실패 제출 → 힌트 → 모범 답안 통과 → 해설 열림", async ({ page }) => {
  const starter = readFileSync(join(J04_E02, "starter", "ScoreStats.java"), "utf8");
  const solution = readTree(join(J04_E02, "solution"));

  await page.goto("/exercises/J04-E02");
  await waitForEditor(page);
  expect(await editorPaths(page)).toEqual(["ScoreStats.java"]);
  // 시작 코드 표시
  expect(norm(await getEditorValue(page, "ScoreStats.java"))).toBe(norm(starter));
  await expect(page.locator("[data-testid=exercise-editor] .view-lines")).toContainText("ScoreStats");
  // 해설은 잠겨 있다
  await page.getByTestId("tab-solution").click();
  await expect(page.getByTestId("solution-locked")).toBeVisible();
  await expect(page.getByTestId("solution-body")).toHaveCount(0);

  // 편집기에 직접 입력 → Ctrl+S 저장
  await page.locator("[data-testid=exercise-editor] .view-lines").click();
  await page.keyboard.press("Control+End");
  await page.keyboard.type("\n// e2e-draft-marker");
  await expect(page.getByTestId("save-status")).toHaveAttribute("data-state", "dirty");
  await page.keyboard.press("Control+s");
  await expect(page.getByTestId("save-status")).toHaveAttribute("data-state", "saved");

  // 새로 고침 후 초안 유지
  await page.reload();
  await waitForEditor(page);
  expect(await getEditorValue(page, "ScoreStats.java")).toContain("// e2e-draft-marker");

  // 시작 코드로 되돌리기
  await page.getByTestId("btn-reset").click();
  await page.getByTestId("confirm-ok").click();
  await expect.poll(async () => norm(await getEditorValue(page, "ScoreStats.java"))).toBe(norm(starter));

  // 시작 코드 제출 → 실패
  await page.getByTestId("btn-submit").click();
  const status = await waitForResult(page);
  await expect(status).not.toContainText("통과");
  const panel = page.getByTestId("result-panel");
  const rows = panel.getByTestId("test-row");
  const compileFailed = (await status.textContent())?.includes("컴파일 오류");
  if (!compileFailed) {
    expect(await rows.count()).toBeGreaterThan(0);
    expect(await panel.locator('[data-testid=test-row][data-status=failed], [data-testid=test-row][data-status=error]').count()).toBeGreaterThan(0);
  }

  // 힌트 1 열기 (확인 대화 상자)
  await page.getByTestId("tab-hints").click();
  await expect(page.getByTestId("hint-open-2")).toBeDisabled();
  await page.getByTestId("hint-open-1").click();
  await expect(page.getByTestId("confirm-dialog")).toContainText("기록");
  await page.getByTestId("confirm-ok").click();
  await expect(page.getByTestId("hint-body-1")).toBeVisible();
  await expect(page.getByTestId("hint-body-1")).not.toBeEmpty();
  await expect(page.getByTestId("hint-open-2")).toBeEnabled();

  // 모범 답안 주입 → 제출 → 통과·100점
  for (const f of solution) expect(await setEditorValue(page, f.path, f.content)).toBe(true);
  await page.getByTestId("btn-submit").click();
  // 이전 결과가 사라지고 새 결과가 나타날 때까지 기다린다
  await expect(panel).toHaveAttribute("aria-busy", "true");
  const status2 = await waitForResult(page);
  await expect(status2).toContainText("통과");
  await expect(panel.getByTestId("result-score")).toHaveText("100점");
  expect(await panel.locator('[data-testid=test-row][data-group=hidden]').count()).toBeGreaterThan(0);
  await expect(page.getByTestId("exercise-status")).toContainText("통과");

  // 해설 탭 열림
  await page.getByTestId("tab-solution").click();
  await expect(page.getByTestId("solution-body")).toBeVisible();
  await expect(page.getByTestId("solution-body")).toContainText("ScoreStats");

  // 제출 이력 2건
  await page.getByTestId("tab-history").click();
  await expect(page.getByTestId("submission-row")).toHaveCount(2);
});

test("5. 코드 문제(Rust R04-E03): 모범 답안 제출 → 통과", async ({ page }) => {
  const solution = readTree(join(R04_E03, "solution"));
  await page.goto("/exercises/R04-E03");
  await waitForEditor(page);
  const paths = await editorPaths(page);
  for (const f of solution) {
    expect(paths).toContain(f.path);
    expect(await setEditorValue(page, f.path, f.content)).toBe(true);
  }
  const started = Date.now();
  await page.getByTestId("btn-submit").click();
  const status = await waitForResult(page);
  console.log(`[e2e] R04-E03 제출 응답 시간: ${((Date.now() - started) / 1000).toFixed(1)}초`);
  await expect(status).toContainText("통과");
  await expect(page.getByTestId("result-panel").getByTestId("result-score")).toHaveText("100점");
});

test("4-2. 표준 입출력 문제(Java J04-E05): 표준 입력으로 실행 → 기대·실제 출력 비교", async ({ page }) => {
  const dir = exerciseDir("java", "J04", "J04-E05");
  const solution = readTree(join(dir, "solution"));
  // 공개 케이스 파일 이름에 의존하지 않도록 API의 첫 공개 케이스를 쓴다.
  const ex = await (await page.request.get("/api/exercises/J04-E05")).json();
  const firstCase = (ex.public_tests as { kind: string; stdin?: string; expected?: string }[]).find((t) => t.kind === "case");
  expect(firstCase, "J04-E05에 공개 케이스가 있어야 한다").toBeTruthy();
  const input = firstCase!.stdin ?? "";
  const expected = firstCase!.expected ?? "";
  await page.goto("/exercises/J04-E05");
  await waitForEditor(page);
  await expect(page.getByTestId("stdin-input")).toBeVisible();
  for (const f of solution) await setEditorValue(page, f.path, f.content);
  await page.getByTestId("stdin-input").fill(input);
  await page.getByTestId("btn-run").click();
  const status = await waitForResult(page);
  await expect(status).toContainText("정상 종료");
  const firstLine = norm(expected).split("\n").find((l) => l.trim()) ?? "";
  await expect(page.getByTestId("result-panel").getByTestId("run-stdout")).toContainText(firstLine.trim());
  await expect(page.getByTestId("result-panel")).toContainText("기대 출력");
});

test("8. 진도: 대시보드에 통과한 문제 수 반영", async ({ page }) => {
  const progress = await (await page.request.get("/api/progress")).json();
  const passed: number = progress.summary.exercises_passed;
  // 앞의 시나리오 4, 5에서 J04-E02와 R04-E03을 통과했다.
  expect(passed).toBeGreaterThanOrEqual(2);
  await page.goto("/");
  const summary = page.getByTestId("progress-summary");
  await expect(summary).toBeVisible();
  await expect(summary.getByTestId("summary-통과한 문제")).toContainText(`${passed} / ${progress.summary.exercises_available}`);
  await expect(page.getByTestId("progress-unit-J04")).toBeVisible();
  await expect(page.getByTestId("next-recommendation")).toBeVisible();
});

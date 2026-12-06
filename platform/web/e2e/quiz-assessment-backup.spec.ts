import { readFileSync } from "node:fs";
import { expect, test } from "./fixtures";

type Q = { id: string; type: "single" | "multi" | "text"; options?: { id: string }[] };

async function answer(page: import("@playwright/test").Page, q: Q) {
  const box = page.getByTestId(`quiz-question-${q.id}`);
  if (q.type === "text") {
    await box.getByTestId(`quiz-input-${q.id}`).fill("9 9");
  } else {
    await box.getByTestId(`quiz-option-${q.id}-${q.options![0].id}`).check();
  }
  await expect(box).toHaveAttribute("data-answered", "true");
}

test("6. 퀴즈(J04-E01): 응답 → 제출 → 문항별 결과", async ({ page }) => {
  const ex = await (await page.request.get("/api/exercises/J04-E01")).json();
  expect(ex.grading.mode).toBe("quiz");
  const questions: Q[] = ex.quiz.questions;
  expect(questions.length).toBeGreaterThan(0);

  await page.goto("/exercises/J04-E01");
  for (const q of questions) await expect(page.getByTestId(`quiz-question-${q.id}`)).toBeVisible();
  // 퀴즈는 편집기 대신 문항 UI
  await expect(page.getByTestId("exercise-editor")).toHaveCount(0);
  await expect(page.getByTestId("quiz-unanswered")).toContainText(`미응답 ${questions.length}문항`);
  for (const q of questions) await answer(page, q);
  await expect(page.getByTestId("quiz-unanswered")).toContainText("모든 문항");

  await page.getByTestId("quiz-submit").click();
  const result = page.getByTestId("quiz-result");
  await expect(result).toBeVisible();
  await expect(result.getByTestId("result-score")).toBeVisible();
  for (const q of questions) {
    await expect(page.getByTestId(`quiz-verdict-${q.id}`)).toHaveText(/정답|오답/);
    await expect(page.getByTestId(`quiz-feedback-${q.id}`)).toContainText("정답");
  }
});

test("7. 진단 평가(DIAG-JAVA): 일부 응답 → 점수와 시작점 추천", async ({ page }) => {
  const a = await (await page.request.get("/api/assessments/DIAG-JAVA")).json();
  const questions: Q[] = a.questions;
  await page.goto("/assessments/DIAG-JAVA");
  await expect(page.getByTestId(`quiz-question-${questions[0].id}`)).toBeVisible();
  await expect(page.getByTestId("assessment-unanswered")).toContainText(`미응답 ${questions.length}문항`);
  for (const q of questions.slice(0, 5)) await answer(page, q);
  await expect(page.getByTestId("assessment-unanswered")).toContainText(`미응답 ${questions.length - 5}문항`);

  await page.getByTestId("assessment-submit").click();
  // 미응답 문항이 있으므로 확인 대화 상자
  await page.getByTestId("confirm-ok").click();
  await expect(page.getByTestId("assessment-score")).toBeVisible();
  await expect(page.getByTestId("assessment-score")).toHaveText(/\d+점/);
  const rec = page.getByTestId("recommendation");
  await expect(rec).toBeVisible();
  await expect(rec).toContainText("추천 시작점");
  const href = await rec.getByTestId("recommendation-link").getAttribute("href");
  expect(href).toMatch(/^\/units\/J\d\d$/);
  await expect(page.getByTestId("per-unit")).toContainText(/이미 이해|복습 필요|신규 학습/);

  // 대시보드 추천이 진단 이후 항목으로 바뀐다
  await page.goto("/");
  await expect(page.getByTestId("next-recommendation")).not.toContainText("진단 평가 시작");
});

test("9. 백업·복원: 내려받기 → 형식·체크섬 확인 → 복원 업로드 → 결과와 건수", async ({ page }) => {
  await page.goto("/settings");
  await expect(page.getByTestId("backup-status")).toBeVisible();

  const [download] = await Promise.all([page.waitForEvent("download"), page.getByTestId("backup-export").click()]);
  expect(download.suggestedFilename()).toMatch(/^devacademy-backup-.*\.json$/);
  const path = await download.path();
  const raw = readFileSync(path, "utf8");
  const backup = JSON.parse(raw);
  expect(backup.format).toBe("devacademy-backup");
  expect(backup.checksum).toMatch(/^[0-9a-f]{64}$/);
  expect(typeof backup.schema_version).toBe("number");
  expect(backup.data && typeof backup.data).toBe("object");

  await page.getByTestId("backup-restore-input").setInputFiles(path);
  await expect(page.getByTestId("backup-restore-preview")).toContainText("전부 대체");
  await page.getByTestId("backup-restore-confirm").click();
  const result = page.getByTestId("backup-restore-result");
  await expect(result).toBeVisible({ timeout: 60_000 });
  await expect(result).toContainText("복원을 완료했다");
  await expect(result).toContainText("pre-restore-");
  const counts = result.getByTestId("backup-restored-counts");
  await expect(counts).toBeVisible();
  for (const [table, n] of Object.entries(backup.counts as Record<string, number>)) {
    const row = counts.locator("tr").filter({ has: page.locator("td", { hasText: new RegExp(`^${table}$`) }) });
    await expect(row.locator("td").nth(1)).toHaveText(String(n));
  }
  await expect(page.getByTestId("backup-status-counts")).toBeVisible();
});

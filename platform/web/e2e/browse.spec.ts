import { expect, test } from "./fixtures";

// 시나리오 1~3: 교육과정 탐색, 교재 열람, 검색 (실제 백엔드 + 실제 콘텐츠)

test("1. 교육과정 탐색: 두 트랙, J04 선택 시 선수 단원 J03 강조, 단원 상세 이동", async ({ page }) => {
  await page.goto("/curriculum");
  await expect(page.getByTestId("track-java")).toBeVisible();
  await expect(page.getByTestId("track-rust")).toBeVisible();
  const j04 = page.getByTestId("unit-card-J04");
  await expect(j04).toBeVisible();
  await expect(page.getByTestId("unit-card-R04")).toBeVisible();

  await page.getByTestId("unit-select-J04").click();
  await expect(page.getByTestId("unit-select-J04")).toHaveAttribute("aria-pressed", "true");
  await expect(j04).toHaveAttribute("data-relation", "selected");
  await expect(page.getByTestId("unit-card-J03")).toHaveAttribute("data-relation", "prerequisite");
  await expect(page.getByTestId("unit-card-J03")).toContainText("직접 선수");
  const explorer = page.getByTestId("prereq-explorer");
  await expect(explorer.getByTestId("graph-node-J03")).toHaveAttribute("data-relation", "prerequisite");
  // 후속 단원도 강조된다(J05가 J04를 선수로 가짐)
  await expect(page.getByTestId("unit-card-J05")).toHaveAttribute("data-relation", /successor/);

  await page.getByTestId("unit-link-J04").click();
  await expect(page).toHaveURL(/\/units\/J04$/);
  await expect(page.getByRole("heading", { level: 1 })).toContainText("배열");
  await expect(page.getByTestId("unit-prerequisites")).toContainText("J03");
  await expect(page.getByTestId("unit-lesson-J04-L02")).toBeVisible();
  await expect(page.getByTestId("unit-exercise-J04-E02")).toBeVisible();
});

test("2-1. 교재 열람(Java J04-L02): 본문, 코드, Mermaid, 예제 실행, 완료 표시 유지", async ({ page }) => {
  await page.goto("/lessons/J04-L02");
  const body = page.getByTestId("lesson-body");
  await expect(body).toBeVisible();
  await expect(body.locator("h2", { hasText: "학습 목표" })).toBeVisible();
  await expect(body.locator("h2", { hasText: "동작 원리" })).toBeVisible();
  expect(await body.locator("pre code").count()).toBeGreaterThan(0);
  // Mermaid가 실제 SVG를 만든다
  await expect(body.getByTestId("mermaid-diagram").first().locator("svg")).toBeVisible({ timeout: 30_000 });
  await expect(body.getByTestId("mermaid-error")).toHaveCount(0);
  // 목차
  await expect(page.getByTestId("lesson-toc")).toContainText("자기 설명 확인 문제");
  // <details> 모범 설명
  await expect(body.locator("details summary").first()).toBeVisible();

  // 예제 실행: 기대 출력과 실제 출력 비교
  // 예제 ID·개수에 의존하지 않도록 API에서 첫 runnable 예제를 고른다.
  const lesson = await (await page.request.get("/api/lessons/J04-L02")).json();
  const runnable = Object.values(lesson.examples as Record<string, { id: string; kind: string; expected: { stdout?: string } }>).find(
    (e) => e.kind === "runnable" && e.expected.stdout,
  );
  expect(runnable, "J04-L02에 기대 출력이 있는 runnable 예제가 있어야 한다").toBeTruthy();
  const exId = runnable!.id;
  const expected: string = runnable!.expected.stdout ?? "";
  await expect(page.getByTestId(`example-${exId}`)).toBeVisible();
  await page.getByTestId(`example-run-${exId}`).click();
  const out = page.getByTestId(`example-output-${exId}`);
  await expect(out).toBeVisible({ timeout: 180_000 });
  await expect(out.getByTestId("result-status")).toBeVisible({ timeout: 180_000 });
  await expect(out.getByTestId(`example-match-${exId}`)).toContainText("일치");
  const firstLine = expected.split("\n").find((l) => l.trim()) ?? "";
  await expect(out.getByTestId("run-stdout")).toContainText(firstLine.trim());

  // 완료 표시 → 새로 고침 후 유지
  const toggle = page.getByTestId("lesson-complete-toggle");
  await expect(toggle).toHaveAttribute("data-completed", "false");
  await toggle.click();
  await expect(toggle).toHaveAttribute("data-completed", "true");
  await page.reload();
  await expect(page.getByTestId("lesson-complete-toggle")).toHaveAttribute("data-completed", "true");
});

test("2-2. 교재 열람(Rust R04-L03): 본문 렌더링과 오류 예제 실행", async ({ page }) => {
  await page.goto("/lessons/R04-L03");
  const body = page.getByTestId("lesson-body");
  await expect(body.locator("h2", { hasText: "오류 예제" })).toBeVisible();
  await expect(body.getByTestId("mermaid-diagram").first().locator("svg")).toBeVisible({ timeout: 30_000 });

  const lesson = await (await page.request.get("/api/lessons/R04-L03")).json();
  const errorExample = Object.values(lesson.examples as Record<string, { id: string; kind: string; expected: { error_contains?: string[] } }>).find(
    (e) => e.kind === "compile_error",
  );
  expect(errorExample, "R04-L03에 compile_error 예제가 있어야 한다").toBeTruthy();
  const id = errorExample!.id;
  await page.getByTestId(`example-run-${id}`).click();
  const out = page.getByTestId(`example-output-${id}`);
  await expect(out.getByTestId("result-status")).toContainText("컴파일 오류", { timeout: 300_000 });
  await expect(out.getByTestId(`example-match-${id}`)).toContainText("일치");
  for (const needle of errorExample!.expected.error_contains ?? []) {
    await expect(out.getByTestId("run-compile-output")).toContainText(needle);
  }
});

test("3. 검색: '별칭' 검색 → 결과에서 강의로 이동", async ({ page }) => {
  await page.goto("/");
  const input = page.getByTestId("nav-search-input");
  await input.fill("별칭");
  await input.press("Enter");
  await expect(page).toHaveURL(/\/search\?q=/);
  const results = page.getByTestId("search-result");
  await expect(results.first()).toBeVisible();
  await expect(results.first().locator("mark").first()).toBeVisible();
  const lessonResult = page.locator('[data-testid=search-result][data-kind=lesson]').first();
  await expect(lessonResult).toBeVisible();
  const id = await lessonResult.getAttribute("data-id");
  await lessonResult.getByTestId("search-result-link").click();
  await expect(page).toHaveURL(new RegExp(`/lessons/${id}$`));
  await expect(page.getByTestId("lesson-body")).toBeVisible();
});

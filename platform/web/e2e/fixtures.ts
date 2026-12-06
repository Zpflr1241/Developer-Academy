import { readdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join, relative, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { test as base, expect, type Page } from "@playwright/test";

export const REPO_ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..", "..", "..");
export const CONTENT = join(REPO_ROOT, "content");

/** 콘텐츠 디렉터리의 파일들을 상대 경로(슬래시)와 내용으로 읽는다. */
export function readTree(dir: string): { path: string; content: string }[] {
  const out: { path: string; content: string }[] = [];
  const walk = (d: string) => {
    for (const name of readdirSync(d)) {
      const p = join(d, name);
      if (statSync(p).isDirectory()) walk(p);
      else out.push({ path: relative(dir, p).split("\\").join("/"), content: readFileSync(p, "utf8") });
    }
  };
  walk(dir);
  return out;
}

export function exerciseDir(track: "java" | "rust", unit: string, id: string): string {
  return join(CONTENT, "units", track, unit, "exercises", id);
}

/**
 * 모든 테스트에 자동 적용: 브라우저가 외부 도메인(127.0.0.1/localhost 이외)으로 보낸 요청을 모아
 * 테스트가 끝날 때 0건인지 확인한다.
 */
export const test = base.extend<{ externalRequests: string[] }>({
  externalRequests: [
    async ({ page }, use) => {
      const external: string[] = [];
      page.on("request", (req) => {
        const url = req.url();
        if (/^(data|blob|about|chrome-extension|edge):/i.test(url)) return;
        try {
          const host = new URL(url).hostname;
          if (host !== "127.0.0.1" && host !== "localhost") external.push(url);
        } catch {
          external.push(url);
        }
      });
      await use(external);
      expect(external, `외부 도메인 요청이 있었다:\n${external.join("\n")}`).toEqual([]);
    },
    { auto: true },
  ],
});

export { expect };

/** Monaco 편집기와 테스트용 훅(window.__daEditor)이 준비될 때까지 기다린다. */
export async function waitForEditor(page: Page) {
  await expect(page.getByTestId("exercise-editor")).toBeVisible();
  await page.waitForFunction(() => !!window.__daEditor, null, { timeout: 60_000 });
  await expect(page.locator("[data-testid=exercise-editor] .monaco-editor").first()).toBeVisible({ timeout: 60_000 });
}

export async function getEditorValue(page: Page, path: string): Promise<string | null> {
  return page.evaluate((p) => window.__daEditor!.getValue(p), path);
}

export async function setEditorValue(page: Page, path: string, text: string): Promise<boolean> {
  return page.evaluate(([p, t]) => window.__daEditor!.setValue(p, t), [path, text] as const);
}

export async function editorPaths(page: Page): Promise<string[]> {
  return page.evaluate(() => window.__daEditor!.paths());
}

/** CRLF 차이를 무시한 비교용 정규화. */
export const norm = (s: string | null | undefined) => (s ?? "").replace(/\r\n?/g, "\n");

/** 채점 대기: 결과 패널의 상태 라벨이 나타날 때까지(최대 6분). */
export async function waitForResult(page: Page) {
  const status = page.getByTestId("result-panel").getByTestId("result-status");
  await expect(status).toBeVisible({ timeout: 6 * 60_000 });
  return status;
}

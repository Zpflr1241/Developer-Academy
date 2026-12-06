import { existsSync, mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { defineConfig } from "@playwright/test";

// E2E는 실제 백엔드(FastAPI)와 실제 교육 콘텐츠(content/)를 쓴다.
// - 백엔드: platform/server/.venv의 python -m devacademy.api, 학습 데이터는 실행마다 새 임시 디렉터리
// - 프런트엔드: 별도 distDir(.next-e2e)에 API_BASE_URL을 E2E 백엔드로 지정해 빌드한 뒤 next start
// 포트는 E2E_API_PORT, E2E_WEB_PORT로 바꿀 수 있다. E2E_SKIP_BUILD=1이면 기존 .next-e2e 빌드를 재사용한다.

const webDir = dirname(fileURLToPath(import.meta.url));
const serverDir = resolve(webDir, "..", "server");
const python = join(serverDir, ".venv", "Scripts", existsSync(join(serverDir, ".venv", "Scripts", "python.exe")) ? "python.exe" : "python");

const API_PORT = Number(process.env.E2E_API_PORT ?? 8100);
const WEB_PORT = Number(process.env.E2E_WEB_PORT ?? 3100);
const API_BASE_URL = `http://127.0.0.1:${API_PORT}`;
const WEB_URL = `http://127.0.0.1:${WEB_PORT}`;

// 설정 파일은 워커에서도 다시 읽히므로, 처음 만든 임시 디렉터리를 환경 변수로 넘겨 재사용한다.
if (!process.env.E2E_DATA_DIR) {
  process.env.E2E_DATA_DIR = mkdtempSync(join(tmpdir(), "devacademy-e2e-"));
}
const DATA_DIR = process.env.E2E_DATA_DIR;

const EDGE = "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe";
const channel = process.env.E2E_CHANNEL ?? (existsSync(EDGE) ? "msedge" : "chrome");

const DIST = ".next-e2e";
const buildAndStart = `${process.env.E2E_SKIP_BUILD ? "" : "npm run build && "}npx next start -p ${WEB_PORT} -H 127.0.0.1`;

export default defineConfig({
  testDir: "./e2e",
  // 채점(컴파일 + 테스트)은 수십 초~몇 분이 걸린다.
  timeout: 8 * 60_000,
  expect: { timeout: 15_000 },
  fullyParallel: false,
  workers: 1,
  retries: 0,
  reporter: [["list"], ["html", { open: "never", outputFolder: "playwright-report" }]],
  outputDir: "test-results",
  use: {
    baseURL: WEB_URL,
    channel,
    headless: true,
    acceptDownloads: true,
    viewport: { width: 1440, height: 900 },
    locale: "ko-KR",
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
  },
  webServer: [
    {
      command: `"${python}" -m devacademy.api --host 127.0.0.1 --port ${API_PORT}`,
      cwd: serverDir,
      url: `${API_BASE_URL}/api/health`,
      env: { DEVACADEMY_DATA_DIR: DATA_DIR, PYTHONUTF8: "1" },
      reuseExistingServer: !!process.env.E2E_REUSE,
      timeout: 120_000,
      stdout: "pipe",
      stderr: "pipe",
    },
    {
      command: buildAndStart,
      cwd: webDir,
      url: `${WEB_URL}/`,
      env: { API_BASE_URL, NEXT_DIST_DIR: DIST, NEXT_TELEMETRY_DISABLED: "1" },
      reuseExistingServer: !!process.env.E2E_REUSE,
      timeout: 600_000,
      stdout: "pipe",
      stderr: "pipe",
    },
  ],
});

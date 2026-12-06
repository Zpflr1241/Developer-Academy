// Monaco 편집기 자산을 node_modules에서 public/monaco/vs로 복사한다.
// @monaco-editor/react의 기본 로더는 jsdelivr CDN을 쓰므로, 로컬 경로(/monaco/vs)에서 읽도록
// 이 자산을 함께 배포한다. 버전이 같으면 다시 복사하지 않는다.
import { cpSync, existsSync, readFileSync, rmSync, writeFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const pkgPath = join(root, "node_modules", "monaco-editor", "package.json");
const src = join(root, "node_modules", "monaco-editor", "min", "vs");
const destRoot = join(root, "public", "monaco");
const dest = join(destRoot, "vs");
const stamp = join(destRoot, "VERSION");

if (!existsSync(pkgPath) || !existsSync(src)) {
  console.error("[copy-monaco] node_modules/monaco-editor/min/vs가 없다. npm install을 먼저 실행한다.");
  process.exit(1);
}
const version = JSON.parse(readFileSync(pkgPath, "utf8")).version;
if (existsSync(stamp) && readFileSync(stamp, "utf8").trim() === version && existsSync(join(dest, "loader.js"))) {
  console.log(`[copy-monaco] monaco-editor ${version} 자산이 이미 있다.`);
  process.exit(0);
}
rmSync(destRoot, { recursive: true, force: true });
mkdirSync(destRoot, { recursive: true });
cpSync(src, dest, { recursive: true });
writeFileSync(stamp, version + "\n");
console.log(`[copy-monaco] monaco-editor ${version} 자산을 public/monaco/vs로 복사했다.`);

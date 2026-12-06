// 빌드 산출물(.next)과 public 자산에서 외부 CDN·글꼴·분석 도구 URL을 찾는다.
// 런타임에 외부 네트워크에 의존하지 않는다는 조건을 정적으로 점검하는 보조 도구다.
import { readdirSync, readFileSync, statSync } from "node:fs";
import { join, dirname, relative } from "node:path";
import { fileURLToPath } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const targets = [join(root, ".next", "static"), join(root, ".next", "server", "app"), join(root, "public", "monaco")];
const patterns = [
  /cdn\.jsdelivr\.net/g,
  /fonts\.googleapis\.com/g,
  /fonts\.gstatic\.com/g,
  /unpkg\.com/g,
  /cdnjs\.cloudflare\.com/g,
  /googletagmanager\.com/g,
  /google-analytics\.com/g,
];
const hits = new Map();
function walk(dir) {
  let entries;
  try {
    entries = readdirSync(dir);
  } catch {
    return;
  }
  for (const name of entries) {
    const p = join(dir, name);
    const st = statSync(p);
    if (st.isDirectory()) walk(p);
    else if (/\.(js|mjs|css|html|json|rsc|txt)$/.test(name)) {
      const text = readFileSync(p, "utf8");
      for (const re of patterns) {
        const m = text.match(re);
        if (m) {
          const key = `${re.source}`;
          const list = hits.get(key) ?? [];
          list.push(relative(root, p));
          hits.set(key, list);
        }
      }
    }
  }
}
for (const t of targets) walk(t);
if (hits.size === 0) {
  console.log("[check-external] 외부 CDN·글꼴·분석 도구 URL 문자열이 없다.");
} else {
  for (const [k, files] of hits) {
    console.log(`[check-external] ${k}: ${files.length}개 파일`);
    for (const f of files.slice(0, 10)) console.log("   ", f);
  }
}

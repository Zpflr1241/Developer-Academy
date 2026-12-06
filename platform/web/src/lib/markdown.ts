// Markdown 본문을 다루는 순수 함수 (단위 테스트 대상).

export type BodySegment = { type: "markdown"; text: string } | { type: "example"; id: string };

const EXAMPLE_LINE = /^\s*\{\{example:([A-Za-z0-9][A-Za-z0-9_.-]*)\}\}\s*$/;
const FENCE_OPEN = /^\s{0,3}(`{3,}|~{3,})/;

/** 줄 단위로 순회하며 각 줄이 fenced code block 안에 있는지 함께 알려 준다. */
function* linesWithFence(text: string): Generator<{ line: string; inFence: boolean; isFenceLine: boolean }> {
  const lines = text.replace(/\r\n?/g, "\n").split("\n");
  let fence: string | null = null;
  for (const line of lines) {
    const m = FENCE_OPEN.exec(line);
    if (fence === null) {
      if (m) {
        fence = m[1];
        yield { line, inFence: true, isFenceLine: true };
        continue;
      }
      yield { line, inFence: false, isFenceLine: false };
    } else {
      // 닫는 펜스: 같은 문자, 같거나 긴 길이, 뒤에 다른 글자 없음
      const trimmed = line.trim();
      if (m && trimmed[0] === fence[0] && /^(`+|~+)$/.test(trimmed) && trimmed.length >= fence.length) {
        fence = null;
      }
      yield { line, inFence: true, isFenceLine: !!m };
    }
  }
}

/**
 * 강의 본문을 `{{example:ID}}` 한 줄 지시문 기준으로 나눈다.
 * 코드 블록 안의 지시문은 본문 그대로 둔다. 빈 Markdown 조각은 버린다.
 */
export function splitByExamples(body: string): BodySegment[] {
  const segments: BodySegment[] = [];
  let buf: string[] = [];
  const flush = () => {
    const text = buf.join("\n");
    if (text.trim()) segments.push({ type: "markdown", text });
    buf = [];
  };
  for (const { line, inFence } of linesWithFence(body)) {
    const m = inFence ? null : EXAMPLE_LINE.exec(line);
    if (m) {
      flush();
      segments.push({ type: "example", id: m[1] });
    } else {
      buf.push(line);
    }
  }
  flush();
  return segments;
}

/** 제목 문자열을 HTML id로 쓸 수 있게 만든다. 한글은 그대로 둔다. */
export function slugify(text: string): string {
  const s = text
    .trim()
    .toLowerCase()
    .replace(/[`*_~[\]()<>{}"'.,:;!?/\\|@#$%^&=+]/g, "")
    .replace(/\s+/g, "-")
    .replace(/-+/g, "-")
    .replace(/^-|-$/g, "");
  return s ? `h-${s}` : "h-section";
}

/** Markdown 인라인 서식을 걷어 낸 일반 텍스트(목차 표시용). */
export function stripInlineMarkdown(text: string): string {
  return text
    .replace(/!\[([^\]]*)\]\([^)]*\)/g, "$1")
    .replace(/\[([^\]]*)\]\([^)]*\)/g, "$1")
    .replace(/`([^`]*)`/g, "$1")
    .replace(/(\*\*|__)(.*?)\1/g, "$2")
    .replace(/(\*|_)(.*?)\1/g, "$2")
    .trim();
}

export type TocItem = { id: string; text: string };

/** 코드 블록 밖의 H2(`## 제목`)를 목차로 뽑는다. */
export function extractH2(body: string): TocItem[] {
  const items: TocItem[] = [];
  for (const { line, inFence } of linesWithFence(body)) {
    if (inFence) continue;
    const m = /^##\s+(.+?)\s*#*\s*$/.exec(line);
    if (m) {
      const text = stripInlineMarkdown(m[1]);
      items.push({ id: slugify(text), text });
    }
  }
  return items;
}

const INTERNAL_LINK = /^(lesson|exercise|unit):([A-Za-z0-9][A-Za-z0-9_-]*)$/;

/** 내부 링크(`lesson:ID`, `exercise:ID`, `unit:ID`)를 앱 경로로 바꾼다. 내부 링크가 아니면 null. */
export function internalHref(url: string): string | null {
  const m = INTERNAL_LINK.exec(url.trim());
  if (!m) return null;
  const [, kind, id] = m;
  const base = kind === "lesson" ? "/lessons/" : kind === "exercise" ? "/exercises/" : "/units/";
  return base + encodeURIComponent(id);
}

/** 내용에 들어 있는 가장 긴 백틱 연속보다 긴 펜스를 만든다(코드를 Markdown 코드 블록으로 감쌀 때). */
export function codeFence(content: string): string {
  let max = 2;
  for (const m of content.matchAll(/`+/g)) max = Math.max(max, m[0].length);
  return "`".repeat(max + 1);
}

/** 파일 경로에서 Markdown/하이라이트 언어 이름을 고른다. */
export function languageForPath(path: string): string {
  const lower = path.toLowerCase();
  if (lower.endsWith(".java")) return "java";
  if (lower.endsWith(".rs")) return "rust";
  if (lower.endsWith(".toml")) return "ini";
  if (lower.endsWith(".md")) return "markdown";
  if (lower.endsWith(".json")) return "json";
  if (lower.endsWith(".yaml") || lower.endsWith(".yml")) return "yaml";
  if (lower.endsWith(".sh")) return "bash";
  return "plaintext";
}

/** 코드 파일을 Markdown 코드 블록 문자열로 만든다. */
export function codeBlock(content: string, language: string): string {
  const fence = codeFence(content);
  const body = content.endsWith("\n") ? content : content + "\n";
  return `${fence}${language}\n${body}${fence}`;
}

export type HighlightPart = { text: string; match: boolean };

/** 공백으로 나눈 검색어를 대소문자 구분 없이 찾아 강조 구간으로 나눈다. */
export function highlightTerms(text: string, query: string): HighlightPart[] {
  const terms = query
    .split(/\s+/)
    .map((t) => t.trim())
    .filter(Boolean)
    .sort((a, b) => b.length - a.length);
  if (!terms.length || !text) return [{ text, match: false }];
  const re = new RegExp(`(${terms.map((t) => t.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("|")})`, "gi");
  const parts: HighlightPart[] = [];
  let last = 0;
  for (const m of text.matchAll(re)) {
    const idx = m.index ?? 0;
    if (m[0].length === 0) continue;
    if (idx > last) parts.push({ text: text.slice(last, idx), match: false });
    parts.push({ text: m[0], match: true });
    last = idx + m[0].length;
  }
  if (last < text.length) parts.push({ text: text.slice(last), match: false });
  return parts.length ? parts : [{ text, match: false }];
}

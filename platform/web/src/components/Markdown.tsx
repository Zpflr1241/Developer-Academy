"use client";

import Link from "next/link";
import ReactMarkdown, { defaultUrlTransform, type Components } from "react-markdown";
import rehypeHighlight from "rehype-highlight";
import rehypeKatex from "rehype-katex";
import rehypeRaw from "rehype-raw";
import rehypeSanitize, { defaultSchema } from "rehype-sanitize";
import remarkGfm from "remark-gfm";
import remarkMath from "remark-math";
import { memo } from "react";
import { internalHref, slugify } from "@/lib/markdown";
import { Mermaid } from "./Mermaid";
import { cx } from "./ui";

// ---------- 내부 링크 변환 (remark 단계) ----------
// lesson:/exercise:/unit: 스킴은 sanitize와 urlTransform에서 지워지므로 mdast 단계에서 앱 경로로 바꾼다.
type MdNode = { type: string; url?: string; children?: MdNode[] };
function rewriteLinks(node: MdNode) {
  if ((node.type === "link" || node.type === "definition") && typeof node.url === "string") {
    const href = internalHref(node.url);
    if (href) node.url = href;
  }
  node.children?.forEach(rewriteLinks);
}
function remarkInternalLinks() {
  return (tree: MdNode) => rewriteLinks(tree);
}

// ---------- sanitize 스키마 ----------
// <details>/<summary>는 기본 스키마가 허용한다. 수식(remark-math)의 클래스와 details의 open 속성을 추가로 허용한다.
const schema = {
  ...defaultSchema,
  attributes: {
    ...defaultSchema.attributes,
    code: [...(defaultSchema.attributes?.code ?? []), ["className", /^language-./, "math-inline", "math-display"]],
    details: [...(defaultSchema.attributes?.details ?? []), "open"],
  },
};

const PLAIN = ["text", "txt", "plaintext", "plain", "mermaid", "console", "output", "math"];

type HastNode = { type: string; value?: string; tagName?: string; properties?: Record<string, unknown>; children?: HastNode[] };
function hastText(node: HastNode | undefined): string {
  if (!node) return "";
  if (node.type === "text") return node.value ?? "";
  return (node.children ?? []).map(hastText).join("");
}
function classList(node: HastNode | undefined): string[] {
  const c = node?.properties?.className;
  return Array.isArray(c) ? c.map(String) : typeof c === "string" ? c.split(/\s+/) : [];
}

const components: Components = {
  h2({ node, children, ...rest }) {
    const id = slugify(hastText(node as HastNode));
    return (
      <h2 id={id} {...rest}>
        {children}
      </h2>
    );
  },
  a({ href, children, node: _node, ...rest }) {
    void _node;
    if (href && href.startsWith("/") && !href.startsWith("//")) {
      return (
        <Link href={href} {...rest}>
          {children}
        </Link>
      );
    }
    if (href && /^https?:\/\//i.test(href)) {
      return (
        <a href={href} target="_blank" rel="noopener noreferrer" {...rest}>
          {children}
        </a>
      );
    }
    return (
      <a href={href} {...rest}>
        {children}
      </a>
    );
  },
  pre({ node, children, ...rest }) {
    const code = (node as HastNode | undefined)?.children?.find((c) => c.type === "element" && c.tagName === "code");
    if (code && classList(code).includes("language-mermaid")) {
      return <Mermaid code={hastText(code).replace(/\n$/, "")} />;
    }
    return <pre {...rest}>{children}</pre>;
  },
};

export type MarkdownProps = {
  children: string;
  className?: string;
  compact?: boolean;
  testId?: string;
};

/** 강의 본문, 문제 명세, 힌트, 해설, 퀴즈 문항에 공통으로 쓰는 Markdown 렌더러. */
export const Markdown = memo(function Markdown({ children, className, compact, testId }: MarkdownProps) {
  return (
    <div className={cx("prose-da", compact && "prose-compact", className)} data-testid={testId}>
      <ReactMarkdown
        remarkPlugins={[remarkGfm, remarkMath, remarkInternalLinks]}
        rehypePlugins={[
          rehypeRaw,
          [rehypeSanitize, schema],
          [rehypeKatex, { throwOnError: false, strict: "ignore" }],
          [rehypeHighlight, { detect: false, plainText: PLAIN }],
        ]}
        urlTransform={defaultUrlTransform}
        components={components}
      >
        {children}
      </ReactMarkdown>
    </div>
  );
});

/** 인라인 Markdown(퀴즈 선택지 등). 문단 태그 없이 그린다. */
export const InlineMarkdown = memo(function InlineMarkdown({ children }: { children: string }) {
  return (
    <span className="prose-da prose-compact [&_p]:m-0 [&_p]:inline">
      <ReactMarkdown
        remarkPlugins={[remarkGfm, remarkMath, remarkInternalLinks]}
        rehypePlugins={[rehypeRaw, [rehypeSanitize, schema], [rehypeKatex, { throwOnError: false, strict: "ignore" }]]}
        components={{ ...components, p: ({ children }) => <>{children}</> }}
      >
        {children}
      </ReactMarkdown>
    </span>
  );
});

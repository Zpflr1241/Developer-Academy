import type { Metadata, Viewport } from "next";
import { Suspense } from "react";
import "katex/dist/katex.min.css";
import "./globals.css";
import { Nav } from "@/components/Nav";

export const metadata: Metadata = {
  title: { default: "Developer Academy", template: "%s | Developer Academy" },
  description: "개인 개발자 교육 플랫폼",
};

export const viewport: Viewport = {
  colorScheme: "light dark",
};

function NavFallback() {
  return <Nav searchSlot={<div className="flex-1" />} />;
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="ko">
      <body className="min-h-screen">
        <a href="#main" className="sr-only focus:not-sr-only focus:absolute focus:left-2 focus:top-2 focus:z-50 focus:rounded focus:bg-surface focus:px-3 focus:py-2">
          본문으로 건너뛰기
        </a>
        <Suspense fallback={<NavFallback />}>
          <Nav />
        </Suspense>
        <main id="main" className="mx-auto max-w-[1600px] px-4 py-6 lg:px-6">
          {children}
        </main>
      </body>
    </html>
  );
}

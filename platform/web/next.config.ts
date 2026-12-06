import type { NextConfig } from "next";

// 브라우저는 상대 경로 /api/... 만 호출하고, Next 서버가 백엔드(FastAPI)로 전달한다.
// 주의: rewrites의 대상 주소는 `next build` 시점에 routes-manifest에 고정된다.
// 백엔드 주소를 바꾸려면 API_BASE_URL을 지정하고 다시 빌드한다(next start 시점의 값은 반영되지 않는다).
const API_BASE_URL = (process.env.API_BASE_URL ?? "http://127.0.0.1:8000").replace(/\/+$/, "");

const nextConfig: NextConfig = {
  // E2E는 백엔드 주소가 다른 별도 빌드(.next-e2e)를 쓴다. rewrites 대상은 빌드 시점에 고정되기 때문이다.
  distDir: process.env.NEXT_DIST_DIR || ".next",
  reactStrictMode: true,
  poweredByHeader: false,
  experimental: {
    // rewrites 프록시의 응답 대기 제한(ms). Next 기본값은 30초라 채점(최대 2~3분)이 끊긴다.
    proxyTimeout: 200_000,
    // 프록시가 요청 본문을 버퍼링하는 상한. 기본 10MB를 넘는 백업 파일 복원을 위해 늘린다.
    proxyClientMaxBodySize: "200mb",
  },
  async rewrites() {
    return [
      {
        source: "/api/:path*",
        destination: `${API_BASE_URL}/api/:path*`,
      },
    ];
  },
};

export default nextConfig;

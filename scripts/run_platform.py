#!/usr/bin/env python
"""플랫폼 실행: API 서버(FastAPI)와 웹 서버(Next.js)를 함께 띄운다.

    python scripts/run_platform.py            # 빌드된 웹 앱으로 실행 (처음이면 자동으로 빌드)
    python scripts/run_platform.py --dev      # 개발 모드 (next dev, 코드 변경 즉시 반영)
    python scripts/run_platform.py --api-port 8000 --web-port 3000

브라우저에서 http://localhost:3000 을 연다. Ctrl+C로 두 서버를 함께 종료한다.
기본적으로 이 PC에서만 접속할 수 있다(127.0.0.1). 채점에는 Docker Desktop이 실행 중이어야 한다.
"""
from __future__ import annotations

import argparse
import os
import signal
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SERVER = ROOT / "platform" / "server"
WEB = ROOT / "platform" / "web"
PYTHON = SERVER / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
NPM = "npm.cmd" if os.name == "nt" else "npm"
NPX = "npx.cmd" if os.name == "nt" else "npx"


def wait_http(url: str, seconds: int) -> bool:
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=3) as r:
                if r.status < 500:
                    return True
        except OSError:
            time.sleep(0.5)
    return False


def main() -> int:
    ap = argparse.ArgumentParser(description="Developer Academy 실행")
    ap.add_argument("--dev", action="store_true", help="웹 서버를 개발 모드로 실행")
    ap.add_argument("--api-port", type=int, default=8000)
    ap.add_argument("--web-port", type=int, default=3000)
    ap.add_argument("--host", default="127.0.0.1",
                    help="API 바인딩 주소. 인증이 없으므로 신뢰할 수 있는 네트워크에서만 바꾼다")
    args = ap.parse_args()

    if not PYTHON.is_file():
        print("가상환경이 없다. README의 설치 절차를 먼저 수행한다.", file=sys.stderr)
        return 1
    if not (WEB / "node_modules").is_dir():
        print("웹 의존성이 없다. platform/web에서 npm ci를 먼저 실행한다.", file=sys.stderr)
        return 1
    api_base = f"http://127.0.0.1:{args.api_port}"
    env = dict(os.environ, API_BASE_URL=api_base, PYTHONIOENCODING="utf-8")
    # Next.js는 /api 프록시 대상 주소를 빌드 시점에 고정한다. 빌드가 없거나 다른 API 주소로 빌드되어 있으면 다시 빌드한다.
    marker = WEB / ".next" / "devacademy-api-base.txt"
    built_for = marker.read_text(encoding="utf-8").strip() if marker.is_file() else None
    has_build = (WEB / ".next" / "BUILD_ID").is_file()
    if not args.dev and (not has_build or (built_for or "http://127.0.0.1:8000") != api_base):
        print(f"웹 앱을 빌드한다 (API 주소: {api_base})…")
        subprocess.run([NPM, "run", "build"], cwd=WEB, env=env, check=True)
        marker.write_text(api_base, encoding="utf-8")
    procs: list[subprocess.Popen] = []
    try:
        procs.append(subprocess.Popen([str(PYTHON), "-m", "devacademy.api", "--host", args.host, "--port", str(args.api_port)],
                                      cwd=SERVER, env=env))
        if not wait_http(f"{api_base}/api/health", 60):
            print("API 서버가 시작되지 않았다.", file=sys.stderr)
            return 1
        web_cmd = [NPX, "next", "dev" if args.dev else "start", "-p", str(args.web_port)]
        procs.append(subprocess.Popen(web_cmd, cwd=WEB, env=env))
        if wait_http(f"http://127.0.0.1:{args.web_port}/", 120):
            print(f"\nDeveloper Academy 실행 중: http://localhost:{args.web_port}  (종료: Ctrl+C)\n", flush=True)
        while all(p.poll() is None for p in procs):
            time.sleep(1)
        return 1
    except KeyboardInterrupt:
        return 0
    finally:
        for p in procs:
            if p.poll() is None:
                if os.name == "nt":
                    subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
                else:
                    p.send_signal(signal.SIGTERM)


if __name__ == "__main__":
    sys.exit(main())

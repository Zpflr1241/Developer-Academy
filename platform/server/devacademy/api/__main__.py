"""API 서버 실행: python -m devacademy.api [--host 127.0.0.1] [--port 8000] (작업 디렉터리: platform/server)."""
from __future__ import annotations

import argparse

import uvicorn

from .app import create_app


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="python -m devacademy.api", description="Developer Academy API 서버")
    parser.add_argument("--host", default="127.0.0.1", help="바인딩 주소 (기본 127.0.0.1, 인증이 없으므로 외부 노출 금지)")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--content-dir", default=None, help="콘텐츠 디렉터리 (기본: DEVACADEMY_CONTENT_DIR 또는 <저장소>/content)")
    parser.add_argument("--data-dir", default=None, help="학습자 데이터 디렉터리 (기본: DEVACADEMY_DATA_DIR 또는 <저장소>/data)")
    args = parser.parse_args(argv)
    app = create_app(args.content_dir, args.data_dir)
    uvicorn.run(app, host=args.host, port=args.port)


if __name__ == "__main__":
    main()

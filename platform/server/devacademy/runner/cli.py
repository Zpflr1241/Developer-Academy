"""채점기 명령행 도구.

    python -m devacademy.runner.cli verify <문제 디렉터리 또는 ID> [...]   모범 답안·시작 코드·변이 검증
    python -m devacademy.runner.cli example <예제 디렉터리 또는 ID> [...]  강의 예제 검증
    python -m devacademy.runner.cli unit <단원 ID>                         단원의 모든 문제와 예제 검증
    python -m devacademy.runner.cli grade <문제> --from solution|starter|<디렉터리>   채점 결과(JSON) 출력
    python -m devacademy.runner.cli run <소스 디렉터리> [--stdin 문자열]      한 번 실행해 컴파일러 출력·표준 출력·표준 오류 그대로 보기
    python -m devacademy.runner.cli health                                 실행 환경 상태

공통 옵션: --runner docker|local-unsafe (기본: 환경 변수 DEVACADEMY_RUNNER 또는 docker), --json
platform/server 디렉터리에서 실행하거나 PYTHONPATH에 platform/server를 넣는다.
"""
from __future__ import annotations

import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .. import config
from ..content.repository import ContentRepository, Example, Exercise, load_yaml, read_tree
from .grading import example_files_for_run, grade, grade_quiz, run_program
from .sandbox import runner_health
from .verify import verify_example, verify_exercise


def _repo() -> ContentRepository:
    return ContentRepository(config.content_dir())


def _resolve_exercise(repo: ContentRepository, ref: str) -> Exercise:
    if ref in repo.exercises:
        return repo.exercises[ref]
    p = Path(ref).resolve()
    meta = load_yaml(p / "exercise.yaml")
    return Exercise(id=meta["id"], unit=meta["unit"], meta=meta, dir=p)


def _resolve_example(repo: ContentRepository, ref: str) -> Example:
    if ref in repo.examples:
        return repo.examples[ref]
    p = Path(ref).resolve()
    meta = load_yaml(p / "example.yaml")
    return Example(id=meta["id"], meta=meta, dir=p)


def _print_exercise(report: dict) -> None:
    print(f"[{'PASS' if report['ok'] else 'FAIL'}] {report['id']}")
    for c in report["checks"]:
        mark = "ok  " if c["ok"] else "FAIL"
        detail = f" :: {c['detail']}" if c["detail"] and not c["ok"] else (f" ({c['detail']})" if c["detail"] and len(c["detail"]) < 60 else "")
        print(f"    {mark} {c['check']}{detail}")


def _print_example(report: dict) -> None:
    print(f"[{'PASS' if report['ok'] else 'FAIL'}] {report['id']}")
    for p in report.get("problems", []):
        print(f"    FAIL {p}")
    if not report["ok"] and report.get("actual"):
        for k, v in report["actual"].items():
            if v:
                print(f"    --- {k} ---\n{v}")


def cmd_verify(args) -> int:
    repo = _repo()
    exercises = [_resolve_exercise(repo, r) for r in args.refs]
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        reports = list(pool.map(lambda e: verify_exercise(e, mode=args.runner), exercises))
    if args.json:
        print(json.dumps(reports, ensure_ascii=False, indent=2))
    else:
        for r in reports:
            _print_exercise(r)
    return 0 if all(r["ok"] for r in reports) else 1


def cmd_example(args) -> int:
    repo = _repo()
    examples = [_resolve_example(repo, r) for r in args.refs]
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        reports = list(pool.map(lambda e: verify_example(e, mode=args.runner), examples))
    if args.json:
        print(json.dumps(reports, ensure_ascii=False, indent=2))
    else:
        for r in reports:
            _print_example(r)
    return 0 if all(r["ok"] for r in reports) else 1


def cmd_unit(args) -> int:
    repo = _repo()
    if args.unit not in repo.units:
        print(f"제작된 단원이 아니다: {args.unit}", file=sys.stderr)
        return 2
    exercises = repo.unit_exercises(args.unit)
    examples = [x for lesson in repo.unit_lessons(args.unit) for x in lesson.examples.values()]
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        ex_reports = list(pool.map(lambda e: verify_exercise(e, mode=args.runner), exercises))
        xm_reports = list(pool.map(lambda e: verify_example(e, mode=args.runner), examples))
    ok = all(r["ok"] for r in ex_reports + xm_reports)
    if args.json:
        print(json.dumps({"unit": args.unit, "ok": ok, "exercises": ex_reports, "examples": xm_reports},
                         ensure_ascii=False, indent=2))
    else:
        for r in ex_reports:
            _print_exercise(r)
        for r in xm_reports:
            _print_example(r)
        print(f"{args.unit}: 문제 {sum(r['ok'] for r in ex_reports)}/{len(ex_reports)}, "
              f"예제 {sum(r['ok'] for r in xm_reports)}/{len(xm_reports)} 통과")
    return 0 if ok else 1


def cmd_grade(args) -> int:
    repo = _repo()
    ex = _resolve_exercise(repo, args.ref)
    if ex.mode == "quiz":
        answers = json.loads(Path(args.source).read_text(encoding="utf-8")) if Path(args.source).is_file() else {}
        result = grade_quiz((ex.quiz() or {}).get("questions", []), answers)
    else:
        if args.source == "solution":
            files = ex.solution_files()
        elif args.source == "starter":
            files = ex.starter_files()
        else:
            files = read_tree(Path(args.source))
        result = grade(ex.bundle(), files, scope=args.scope, mode=args.runner)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["status"] == "passed" else 1


def cmd_run(args) -> int:
    """소스 디렉터리를 한 번 컴파일·실행해 플랫폼이 보여 주는 출력을 그대로 인쇄한다 (본문 인용 확인용)."""
    d = Path(args.dir).resolve()
    files = {p: c for p, c in read_tree(d).items() if p.endswith((".java", ".rs"))}
    if not files:
        print(f"실행할 소스 파일이 없다: {d}", file=sys.stderr)
        return 2
    language = "rust" if any(p.endswith(".rs") for p in files) else "java"
    stdin = Path(args.stdin_file).read_text(encoding="utf-8") if args.stdin_file else (args.stdin or "")
    result = run_program(language, example_files_for_run(language, files), stdin, mode=args.runner)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"status: {result['status']} (exit {result['exit_code']}, {result['runner']['mode']})")
        for label, text in (("compile output", result["compile"]["output"]), ("stdout", result["stdout"]),
                            ("stderr", result["stderr"])):
            print(f"--- {label} ---")
            if text:
                print(text.rstrip("\n"))
    return 0 if result["status"] != "internal_error" else 1


def cmd_health(args) -> int:
    health = runner_health(args.runner)
    print(json.dumps(health, ensure_ascii=False, indent=2))
    return 0 if health["available"] else 1


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(prog="devacademy.runner.cli", description="Developer Academy 채점기 CLI")
    ap.add_argument("--runner", choices=["docker", "local-unsafe"], default=None)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--jobs", type=int, default=4, help="동시에 검증할 항목 수")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("verify", help="문제 검증")
    p.add_argument("refs", nargs="+")
    p.set_defaults(fn=cmd_verify)
    p = sub.add_parser("example", help="강의 예제 검증")
    p.add_argument("refs", nargs="+")
    p.set_defaults(fn=cmd_example)
    p = sub.add_parser("unit", help="단원 전체 검증")
    p.add_argument("unit")
    p.set_defaults(fn=cmd_unit)
    p = sub.add_parser("grade", help="채점 결과 출력")
    p.add_argument("ref")
    p.add_argument("--from", dest="source", default="solution")
    p.add_argument("--scope", choices=["all", "public"], default="all")
    p.set_defaults(fn=cmd_grade)
    p = sub.add_parser("run", help="소스 디렉터리를 한 번 실행해 출력 그대로 보기")
    p.add_argument("dir")
    p.add_argument("--stdin", default="", help="표준 입력으로 줄 문자열")
    p.add_argument("--stdin-file", default=None, help="표준 입력으로 줄 파일")
    p.set_defaults(fn=cmd_run)
    p = sub.add_parser("health", help="실행 환경 상태")
    p.set_defaults(fn=cmd_health)
    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())

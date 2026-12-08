#!/usr/bin/env python
"""단원 제작 완료 판정 스크립트 (docs/QUALITY_GATE.md 5절 "콘텐츠 단위의 완료 기준").

단원 하나가 "제작 완료"로 집계되려면 다음을 모두 만족해야 한다.
    1. 계획과의 일치: 강의·문제·평가가 모두 제작되었고 문제의 유형·난이도·채점 방식이 계획과 같다
    2. 정적 검증 오류 0건 (scripts/validate_content.py --unit)
    3. 실행 검증 전체 통과 (runner.cli unit, Docker): 모범 답안, 시작 코드 상태, 변이 검출, 예제
    4. 독립 검증 기록: 강의와 문제 각각에 대해 차단·중요 결함이 남아 있지 않고,
       검토가 끝난 뒤 콘텐츠가 바뀌지 않았다 (progress/review/units.json의 내용 해시와 대조)

사용법
    python scripts/verify_units.py J01 J02 J03      # 지정한 단원 판정
    python scripts/verify_units.py --all            # 매니페스트가 있는 모든 단원 판정
    python scripts/verify_units.py --stamp-review J01 J02   # 독립 검증 기록에 현재 콘텐츠 해시를 적는다 (판정하지 않음)
    python scripts/verify_units.py --list           # 단원별 제작 상태 요약

결과
    progress/verification/<UTC시각>/units-report.json, logs/*.log   실행별 증거
    progress/units.json                                              단원별 최근 판정 (Docker 판정만 반영)
종료 코드: 지정한 단원이 모두 완료 0, 그 외 1.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify_milestone import PYTHON, ROOT, SERVER, Context, check, tail  # noqa: E402

REVIEWS = ROOT / "progress" / "review" / "units.json"
LEDGER = ROOT / "progress" / "units.json"
SCOPES = {"lessons": ["lessons"], "exercises": ["exercises", "assessments"]}
PRE_RANGE, POST_RANGE = (5, 8), (8, 12)


def unit_dir(unit: str) -> Path:
    track = "java" if unit.startswith("J") else "rust"
    return ROOT / "content" / "units" / track / unit


def tree_hash(unit: str, scope: str) -> str:
    """검토 범위(lessons 또는 exercises+assessments)의 모든 파일 경로와 내용에서 계산한 해시."""
    h = hashlib.sha256()
    base = unit_dir(unit)
    for sub in SCOPES[scope]:
        d = base / sub
        for p in sorted(x for x in d.rglob("*") if x.is_file()) if d.is_dir() else []:
            h.update(p.relative_to(base).as_posix().encode("utf-8") + b"\0")
            h.update(p.read_bytes().replace(b"\r\n", b"\n") + b"\0")
    return h.hexdigest()


def load_reviews() -> dict:
    return json.loads(REVIEWS.read_text(encoding="utf-8")) if REVIEWS.is_file() else {}


def repository():
    sys.path.insert(0, str(SERVER))
    from devacademy.content.repository import ContentRepository
    return ContentRepository(ROOT / "content")


def verify_unit(ctx: Context, repo, unit: str) -> tuple[list[dict], dict]:
    """한 단원의 점검 항목과 규모 통계를 돌려준다."""
    c: list[dict] = []
    stats: dict = {}
    plan = repo.unit_plans.get(unit)
    if not check(c, "교육과정 계획에 있는 단원", plan is not None, unit):
        return c, stats
    if not check(c, "단원 매니페스트 unit.yaml", unit in repo.units, "없음"):
        return c, stats
    lessons = repo.unit_lessons(unit)
    exercises = repo.unit_exercises(unit)
    planned_lessons = [l["id"] for l in plan.get("lessons", [])]
    planned_ex = {e["id"]: e for e in repo.exercise_plans.values() if e["unit"] == unit}

    # 1. 계획과의 일치
    check(c, f"계획된 강의 {len(planned_lessons)}개 모두 제작", sorted(l.id for l in lessons) == sorted(planned_lessons),
          f"제작 {sorted(l.id for l in lessons)}")
    check(c, f"계획된 정규 실습 문제 {plan.get('exercise_count')}개 모두 제작",
          sorted(e.id for e in exercises) == sorted(planned_ex) and len(exercises) == plan.get("exercise_count"),
          f"제작 {sorted(e.id for e in exercises)}")
    types: dict[str, int] = {}
    levels = [0] * 5
    for e in exercises:
        types[e.meta["type"]] = types.get(e.meta["type"], 0) + 1
        levels[e.meta["level"] - 1] += 1
    want_types = {k: v for k, v in plan.get("allocation", {}).get("types", {}).items() if v}
    check(c, "문제 유형 배분이 계획과 일치", types == want_types, json.dumps(types, ensure_ascii=False))
    check(c, "문제 난이도 배분이 계획과 일치", levels == plan.get("allocation", {}).get("levels"), levels)
    wrong_mode = [f"{e.id}: {e.mode} (계획 {planned_ex[e.id].get('grading_mode')})" for e in exercises
                  if e.id in planned_ex and planned_ex[e.id].get("grading_mode") and e.mode != planned_ex[e.id]["grading_mode"]]
    check(c, "문제별 채점 방식이 계획과 일치", not wrong_mode, "; ".join(wrong_mode))

    examples = [x for l in lessons for x in l.examples.values()]
    runnable = sum(1 for x in examples if x.meta.get("kind") == "runnable")
    errors = sum(1 for x in examples if x.meta.get("kind") in ("compile_error", "runtime_error"))
    check(c, f"실행 가능한 예제 {plan.get('planned_examples')}개 이상", runnable >= plan.get("planned_examples", 0), f"{runnable}개")
    thin = []
    for l in lessons:
        kinds = [x.meta.get("kind") for x in l.examples.values()]
        if kinds.count("runnable") < 2 or not any(k in ("compile_error", "runtime_error") for k in kinds):
            thin.append(l.id)
    check(c, "강의마다 실행 가능한 예제 2개 이상, 의도적 오류 예제 1개 이상", not thin, thin)
    check(c, "모든 강의에 도식(Mermaid) 포함", all("```mermaid" in l.body for l in lessons),
          [l.id for l in lessons if "```mermaid" not in l.body])
    pre, post = repo.assessments.get(f"{unit}-PRE"), repo.assessments.get(f"{unit}-POST")
    n_pre = len((pre or {}).get("questions", [])) if pre else 0
    n_post = len((post or {}).get("questions", [])) if post else 0
    check(c, f"단원 사전 진단 제작 ({PRE_RANGE[0]}~{PRE_RANGE[1]}문항)", bool(pre) and PRE_RANGE[0] <= n_pre <= PRE_RANGE[1], f"{n_pre}문항")
    check(c, f"단원 학습 후 평가 제작 ({POST_RANGE[0]}~{POST_RANGE[1]}문항)", bool(post) and POST_RANGE[0] <= n_post <= POST_RANGE[1], f"{n_post}문항")

    # 2. 정적 검증
    code, out = ctx.run(f"{unit}-validate", [str(PYTHON), "scripts/validate_content.py", "--unit", unit, "--json"])
    try:
        static = json.loads(out[out.index("{"):])
    except ValueError:
        static = {"errors": [{"path": "", "message": tail(out)}]}
    check(c, "정적 검증 오류 0건", code == 0 and not static["errors"],
          "; ".join(f"{e['path']}: {e['message']}" for e in static["errors"][:4]))

    # 3. 실행 검증 (모범 답안, 시작 코드, 변이, 예제)
    code, out = ctx.run(f"{unit}-runner_unit", [str(PYTHON), "-m", "devacademy.runner.cli", "--runner", ctx.runner, "--jobs", "3",
                                                "--json", "unit", unit], cwd=SERVER, timeout=3600)
    try:
        report = json.loads(out[out.index("{"):])
    except ValueError:
        check(c, "단원 실행 검증", False, tail(out))
        report = None
    mutant_checks: list[dict] = []
    if report is not None:
        ex_checks = [(r["id"], k) for r in report["exercises"] for k in r["checks"]]
        bad_ex = [r for r in report["exercises"] if not r["ok"]]
        bad_xm = [r for r in report["examples"] if not r["ok"]]
        detail = "; ".join(f"{r['id']}: " + ", ".join(k["check"] for k in r["checks"] if not k["ok"]) for r in bad_ex[:4])
        check(c, f"모든 문제의 모범 답안이 채점 환경에서 전체 테스트 통과 ({len(report['exercises'])}개)",
              not any(k["check"].startswith(("solution", "quiz")) and not k["ok"] for _, k in ex_checks), detail)
        check(c, "모든 시작 코드가 선언한 상태와 일치",
              not any(k["check"].startswith("starter") and not k["ok"] for _, k in ex_checks), detail)
        mutant_checks = [k for _, k in ex_checks if k["check"].startswith("mutant.") or k["check"] == "solution.kills_all_mutants"]
        code_ex = [e for e in exercises if e.mode in ("unit_test", "stdio", "test_quality")]
        check(c, f"모든 변이(대표 오답) 구현이 테스트에 검출됨 ({len(mutant_checks)}건)",
              (bool(mutant_checks) or not code_ex) and all(k["ok"] for k in mutant_checks), detail)
        check(c, "문제 실행 검증 전체 통과", not bad_ex and len(report["exercises"]) == plan.get("exercise_count"), detail)
        check(c, f"모든 예제가 선언대로 컴파일·실행됨 ({len(report['examples'])}개)",
              not bad_xm and len(report["examples"]) == len(examples),
              "; ".join(f"{r['id']}: {r.get('problems')}" for r in bad_xm[:4]))

    # 4. 독립 검증 기록
    reviews = load_reviews().get(unit, {})
    for scope, label in (("lessons", "강의"), ("exercises", "문제·평가")):
        rec = reviews.get(scope)
        if not check(c, f"독립 검증 기록 ({label})", bool(rec), "progress/review/units.json에 기록 없음"):
            continue
        open_ = rec.get("open", {})
        check(c, f"독립 검증 후 남은 차단·중요 결함 0건 ({label})",
              open_.get("blocking") == 0 and open_.get("important") == 0 and (ROOT / rec.get("report", "?")).is_file(),
              f"남은 결함 {open_}, 보고서 {rec.get('report')}")
        check(c, f"검토 이후 콘텐츠 변경 없음 ({label})", rec.get("content_hash") == tree_hash(unit, scope),
              "검토 기록의 해시와 현재 콘텐츠가 다르다. 변경분을 다시 검토하고 --stamp-review로 기록한다")

    stats = {
        "lessons": len(lessons), "exercises": len(exercises),
        "examples": {"runnable": runnable, "error": errors},
        "mutants_detected": sum(1 for k in mutant_checks if k["check"].startswith("mutant.") and k["ok"]),
        "assessment_questions": {"pre": n_pre, "post": n_post},
        "quiz_questions": sum(len((e.quiz() or {}).get("questions", [])) for e in exercises if e.mode == "quiz"),
    }
    return c, stats


def stamp_reviews(units: list[str]) -> int:
    reviews = load_reviews()
    for unit in units:
        for scope in SCOPES:
            rec = reviews.get(unit, {}).get(scope)
            if not rec:
                print(f"{unit} {scope}: 기록이 없어 건너뜀 (progress/review/units.json에 먼저 검토 결과를 적는다)")
                continue
            rec["content_hash"] = tree_hash(unit, scope)
            print(f"{unit} {scope}: {rec['content_hash'][:16]}")
    REVIEWS.write_text(json.dumps(reviews, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return 0


def list_units(repo) -> int:
    ledger = json.loads(LEDGER.read_text(encoding="utf-8")) if LEDGER.is_file() else {"units": {}}
    for uid, plan in repo.unit_plans.items():
        if uid in repo.units:
            rec = ledger["units"].get(uid)
            state = (f"판정 {'완료' if rec['complete'] else '미완료'} ({rec['checks']}, {rec['timestamp']})" if rec else "제작 중 (판정 기록 없음)")
        else:
            state = "계획만 있음"
        print(f"{uid}  {plan['title']:<40s} {state}")
    return 0


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="단원 제작 완료 판정")
    ap.add_argument("units", nargs="*", help="단원 ID (예: J01 J02)")
    ap.add_argument("--all", action="store_true", help="매니페스트가 있는 모든 단원")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--stamp-review", action="store_true", help="독립 검증 기록에 현재 콘텐츠 해시를 적는다")
    ap.add_argument("--runner", choices=["docker", "local-unsafe"], default="docker",
                    help="채점 실행 방식. local-unsafe 결과는 완료 판정으로 기록하지 않는다")
    args = ap.parse_args()
    repo = repository()
    if args.list:
        return list_units(repo)
    units = sorted(repo.units) if args.all else args.units
    if not units:
        ap.error("단원 ID를 지정하거나 --all을 쓴다")
    if args.stamp_review:
        return stamp_reviews(units)

    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_dir = ROOT / "progress" / "verification" / stamp
    ctx = Context(run_dir, args.runner)
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()

    def is_dirty(unit: str) -> bool:
        """해당 단원 디렉터리에 커밋되지 않은 변경이 있는가 (판정 대상이 대상 커밋과 같은지 기록하기 위함)."""
        out = subprocess.run(["git", "status", "--porcelain", "--", str(unit_dir(unit).relative_to(ROOT))], cwd=ROOT,
                             capture_output=True, text=True).stdout
        return bool(out.strip())

    print(f"단원 판정 시작: {stamp} (commit {head[:10] or '없음'}, runner={args.runner})\n", flush=True)
    results = []
    started_all = time.monotonic()
    for unit in units:
        print(f"▶ {unit}", flush=True)
        started = time.monotonic()
        try:
            checks, stats = verify_unit(ctx, repo, unit)
        except Exception as e:  # 판정 코드 자체의 오류도 실패로 기록한다
            import traceback
            checks, stats = [{"check": "판정 실행", "ok": False, "detail": f"{type(e).__name__}: {e}"}], {}
            (ctx.logs / f"{unit}-exception.log").write_text(traceback.format_exc(), encoding="utf-8")
        ok = bool(checks) and all(k["ok"] for k in checks)
        dur = round(time.monotonic() - started, 1)
        results.append({"unit": unit, "title": repo.unit_plans.get(unit, {}).get("title", ""), "complete": ok, "checks": checks,
                        "stats": stats, "duration_s": dur, "uncommitted_content_changes": is_dirty(unit)})
        for k in checks:
            if not k["ok"]:
                print(f"    FAIL {k['check']} :: {k['detail']}", flush=True)
        print(f"  {'완료' if ok else '미완료'} ({sum(k['ok'] for k in checks)}/{len(checks)} 항목, {dur}초)\n", flush=True)

    complete = all(r["complete"] for r in results)
    report = {
        "kind": "units", "complete": complete, "verdict": "완료" if complete else "미완료",
        "timestamp": stamp, "commit": head, "runner": args.runner,
        "duration_s": round(time.monotonic() - started_all, 1),
        "summary": {"units": len(results), "units_complete": sum(r["complete"] for r in results),
                    "checks": sum(len(r["checks"]) for r in results), "checks_passed": sum(k["ok"] for r in results for k in r["checks"])},
        "units": results,
        "logs": f"progress/verification/{stamp}/logs",
    }
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "units-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    if args.runner == "docker":
        ledger = json.loads(LEDGER.read_text(encoding="utf-8")) if LEDGER.is_file() else {"units": {}}
        for r in results:
            ledger["units"][r["unit"]] = {
                "title": r["title"], "complete": r["complete"], "checks": f"{sum(k['ok'] for k in r['checks'])}/{len(r['checks'])}",
                "timestamp": stamp, "commit": head, "uncommitted_content_changes": r["uncommitted_content_changes"],
                "report": f"progress/verification/{stamp}/units-report.json", **r["stats"],
            }
        ledger["units"] = dict(sorted(ledger["units"].items()))
        totals: dict = {}
        for uid, rec in ledger["units"].items():
            t = totals.setdefault("java" if uid.startswith("J") else "rust", {"units_complete": 0, "lessons": 0, "exercises": 0})
            if rec["complete"]:
                t["units_complete"] += 1
                t["lessons"] += rec.get("lessons", 0)
                t["exercises"] += rec.get("exercises", 0)
        ledger["totals"] = totals
        ledger["updated"] = stamp
        LEDGER.write_text(json.dumps(ledger, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    print("=" * 72)
    for r in results:
        print(f"{'완료  ' if r['complete'] else '미완료'}  {r['unit']} {r['title']} ({sum(k['ok'] for k in r['checks'])}/{len(r['checks'])})")
    print("=" * 72)
    print(f"단원 판정: {report['verdict']} — {report['summary']['units_complete']}/{len(results)} 단원 완료, "
          f"점검 항목 {report['summary']['checks_passed']}/{report['summary']['checks']}")
    print(f"증거: progress/verification/{stamp}/units-report.json")
    if args.runner != "docker":
        print("주의: local-unsafe 방식의 결과는 progress/units.json에 반영하지 않는다.")
    return 0 if complete else 1


if __name__ == "__main__":
    sys.exit(main())

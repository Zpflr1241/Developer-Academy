"""Claude Code 세션 기록에서 모델별 사용량을 집계한다.

사용량 절감 방안(docs/USAGE_PLAN.md)의 효과를 배치마다 다시 재기 위한 도구다. 세션 기록(JSONL)은 저장소 밖
(사용자 홈의 Claude Code 프로젝트 디렉터리)에 있으며 이 스크립트는 그것을 읽기만 한다.

    python scripts/usage_report.py <세션.jsonl> [--since 2026-12-08T02:40] [--until ...] [--json out.json]

하위 에이전트 기록은 <세션 ID>/subagents/agent-*.jsonl 과 .meta.json 에서 찾는다.
같은 응답이 내용 블록마다 여러 줄로 기록되므로 메시지 ID로 묶어 한 번만 센다.
"""
from __future__ import annotations

import argparse
import collections
import json
import sys
from pathlib import Path

FIELDS = ("requests", "input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens", "thinking")


def scan(path: Path, since: str, until: str) -> dict:
    """기록 파일 하나에서 응답별 사용량을 모은다. 반환: {메시지 ID: (모델, usage, 시각)}"""
    messages: dict[str, tuple] = {}
    compactions = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            try:
                d = json.loads(line)
            except ValueError:
                continue
            ts = d.get("timestamp") or ""
            if d.get("type") == "system" and "compact" in str(d.get("subtype", "")):
                meta = d.get("compactMetadata") or {}
                compactions.append({"timestamp": ts, "trigger": meta.get("trigger"), "pre_tokens": meta.get("preTokens")})
            if d.get("type") != "assistant" or not (since <= ts < until):
                continue
            m = d.get("message") or {}
            u = m.get("usage")
            model = m.get("model") or ""
            if not u or model.startswith("<"):
                continue
            key = m.get("id") or d.get("uuid")
            prev = messages.get(key)
            if prev is None or (u.get("output_tokens") or 0) >= (prev[1].get("output_tokens") or 0):
                messages[key] = (model, u, ts)
    return {"messages": messages, "compactions": compactions}


def totals(messages: dict) -> dict[str, collections.Counter]:
    by: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    for model, u, _ in messages.values():
        c = by[model]
        c["requests"] += 1
        for k in FIELDS[1:5]:
            c[k] += u.get(k) or 0
        c["thinking"] += (u.get("output_tokens_details") or {}).get("thinking_tokens") or 0
    return by


def context_sizes(messages: dict) -> list[int]:
    rows = sorted(messages.values(), key=lambda r: r[2])
    return [(u.get("input_tokens") or 0) + (u.get("cache_read_input_tokens") or 0) + (u.get("cache_creation_input_tokens") or 0)
            for _, u, _ in rows]


def role_of(description: str) -> str:
    if description.startswith("독립 검증"):
        return "독립 검증"
    if "강의" in description:
        return "강의 제작"
    if "문제" in description or "평가" in description:
        return "문제·평가 제작"
    return "기타"


def fmt(name: str, model: str, c: collections.Counter, agents: int | None = None) -> str:
    n = f" 에이전트 {agents:3d}" if agents is not None else ""
    return (f"{name:14s} {model:20s}{n} 요청 {c['requests']:5d}  출력 {c['output_tokens'] / 1e3:8.1f}K  사고 {c['thinking'] / 1e3:7.1f}K  "
            f"캐시 읽기 {c['cache_read_input_tokens'] / 1e6:7.1f}M  캐시 쓰기 {c['cache_creation_input_tokens'] / 1e6:6.2f}M")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("session", type=Path, help="메인 세션 기록 파일 (.jsonl)")
    ap.add_argument("--since", default="", help="이 시각(UTC, ISO 형식 앞부분) 이후만 집계")
    ap.add_argument("--until", default="9999", help="이 시각 이전만 집계")
    ap.add_argument("--json", type=Path, help="집계 결과를 JSON으로 저장할 경로")
    args = ap.parse_args()
    if not args.session.is_file():
        print(f"세션 기록을 찾을 수 없다: {args.session}", file=sys.stderr)
        return 2

    main_scan = scan(args.session, args.since, args.until)
    main_by = totals(main_scan["messages"])
    sizes = context_sizes(main_scan["messages"])
    report: dict = {"session": args.session.name, "since": args.since, "until": args.until,
                    "main": {m: dict(c) for m, c in main_by.items()}, "compactions": main_scan["compactions"], "subagents": []}

    print("== 메인 세션")
    for model, c in main_by.items():
        print(fmt("메인", model, c))
    if sizes:
        print(f"   요청당 컨텍스트: 평균 {sum(sizes) // len(sizes):,} / 최대 {max(sizes):,} 토큰")
        report["main_context"] = {"average": sum(sizes) // len(sizes), "max": max(sizes)}
    for comp in main_scan["compactions"]:
        print(f"   압축 {comp['timestamp'][:16]} ({comp['trigger']}), 압축 전 {comp['pre_tokens']:,} 토큰")

    groups: dict[tuple[str, str], collections.Counter] = collections.defaultdict(collections.Counter)
    counts: collections.Counter = collections.Counter()
    sub_dir = args.session.with_suffix("") / "subagents"
    for p in sorted(sub_dir.glob("agent-*.jsonl")):
        meta_path = p.with_name(p.stem + ".meta.json")
        meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.is_file() else {}
        by = totals(scan(p, args.since, args.until)["messages"])
        if not by:
            continue
        description = meta.get("description") or ""
        report["subagents"].append({"description": description, "by_model": {m: dict(c) for m, c in by.items()}})
        for model, c in by.items():
            groups[(role_of(description), model)].update(c)
            counts[(role_of(description), model)] += 1

    print("== 하위 에이전트 (역할별)")
    for (role, model), c in sorted(groups.items()):
        print(fmt(role, model, c, counts[(role, model)]))

    grand: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    for model, c in main_by.items():
        grand[model].update(c)
    for (_, model), c in groups.items():
        grand[model].update(c)
    print("== 모델별 합계")
    for model, c in sorted(grand.items()):
        print(fmt("합계", model, c))
    report["total"] = {m: dict(c) for m, c in grand.items()}

    if args.json:
        args.json.write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

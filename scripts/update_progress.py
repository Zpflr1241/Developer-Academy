#!/usr/bin/env python
"""가장 최근의 마일스톤 판정 결과를 docs/PROGRESS.md와 progress/status.json에 반영한다.

    python scripts/update_progress.py

- docs/PROGRESS.md의 `<!-- BEGIN:VERIFICATION -->` ~ `<!-- END:VERIFICATION -->` 구간을
  progress/milestone1.json의 내용으로 다시 쓴다.
- progress/status.json의 `evidence`, `milestones[0]` 판정을 같은 결과로 갱신한다.
- docs/PROGRESS.md의 `<!-- BEGIN:UNITS -->` ~ `<!-- END:UNITS -->` 구간을 progress/units.json(단원별 판정,
  scripts/verify_units.py가 기록)의 내용으로 다시 쓰고 progress/status.json의 `units`에 같은 요약을 넣는다.

판정 결과를 사람이 옮겨 적다가 실제와 달라지는 일을 막기 위한 도구다. 판정 자체는 verify_milestone.py만 한다.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / "progress" / "milestone1.json"
PROGRESS = ROOT / "docs" / "PROGRESS.md"
STATUS = ROOT / "progress" / "status.json"
REPORT_DOC = ROOT / "progress" / "reports" / "milestone1-report.md"  # 종료 보고서 (있으면 같은 구간을 함께 갱신)
BEGIN, END = "<!-- BEGIN:VERIFICATION -->", "<!-- END:VERIFICATION -->"
UNITS_LEDGER = ROOT / "progress" / "units.json"
UNITS_BEGIN, UNITS_END = "<!-- BEGIN:UNITS -->", "<!-- END:UNITS -->"
PLANNED = {"java": (24, 150), "rust": (20, 150)}  # 트랙별 계획: (단원 수, 정규 실습 문제 수)


def units_block(ledger: dict) -> str:
    lines = [UNITS_BEGIN]
    totals = ledger.get("totals", {})
    for track, label in (("java", "Java"), ("rust", "Rust")):
        t = totals.get(track, {"units_complete": 0, "lessons": 0, "exercises": 0})
        lines.append(f"- {label}: 제작 완료 판정 {t['units_complete']}/{PLANNED[track][0]}단원, 강의 {t['lessons']}개, "
                     f"정규 실습 문제 {t['exercises']}/{PLANNED[track][1]}개")
    lines += [f"- 마지막 판정 갱신(UTC): `{ledger.get('updated', '')}`. 단원별 증거는 표의 판정 시각에 해당하는 "
              "`progress/verification/<시각>/units-report.json`", "",
              "| 단원 | 제목 | 판정 | 점검 항목 | 강의 | 문제 | 예제 (실행/오류) | 변이 검출 | 평가 문항 (사전/사후) | 판정 시각 (UTC) | 대상 커밋 |",
              "|---|---|---|---:|---:|---:|---:|---:|---:|---|---|"]
    authored = sorted(p.parent.name for p in (ROOT / "content" / "units").glob("*/*/unit.yaml"))
    for uid in sorted(set(authored) | set(ledger.get("units", {}))):
        r = ledger.get("units", {}).get(uid)
        if r is None:
            # 제작은 되어 있지만 verify_units.py로 판정한 기록이 없는 단원을 빠뜨리지 않고 드러낸다
            lines.append(f"| {uid} |  | 판정 기록 없음 |  |  |  |  |  |  |  |  |")
            continue
        ex = r.get("examples", {})
        aq = r.get("assessment_questions", {})
        commit = r.get("commit", "")[:10] + (" + 미커밋 변경" if r.get("uncommitted_content_changes") else "")
        lines.append(f"| {uid} | {r.get('title', '')} | {'완료' if r.get('complete') else '미완료'} | {r.get('checks', '')} | "
                     f"{r.get('lessons', '')} | {r.get('exercises', '')} | {ex.get('runnable', '')}/{ex.get('error', '')} | "
                     f"{r.get('mutants_detected', '')} | {aq.get('pre', '')}/{aq.get('post', '')} | `{r.get('timestamp', '')}` | `{commit}` |")
    lines.append(UNITS_END)
    return "\n".join(lines)


def main() -> int:
    if not REPORT.is_file():
        print("progress/milestone1.json이 없다. 먼저 scripts/verify_milestone.py를 전체 실행한다.", file=sys.stderr)
        return 1
    rep = json.loads(REPORT.read_text(encoding="utf-8"))
    s = rep["summary"]
    lines = [
        BEGIN,
        f"- 판정: **{rep['verdict']}** (게이트 {s['passed']}/{s['gates']} 통과, 점검 항목 {s['checks_passed']}/{s['checks']})",
        f"- 실행 시각(UTC): `{rep['timestamp']}`, 대상 커밋: `{rep['commit'][:12]}`, 채점 실행 방식: `{rep['runner']}`, 소요: {rep['duration_s']}초",
        f"- 증거: `progress/verification/{rep['timestamp']}/report.json`, 명령별 로그 `progress/verification/{rep['timestamp']}/logs/`",
        "",
        "| 게이트 | 내용 | 결과 | 점검 항목 | 소요(초) |",
        "|---|---|---|---:|---:|",
    ]
    mark = {"passed": "통과", "failed": "실패", "not_run": "실행 안 함"}
    for g in rep["gates"]:
        lines.append(f"| {g['id']} | {g['title']} | {mark[g['status']]} | {sum(c['ok'] for c in g['checks'])}/{len(g['checks'])} | {g['duration_s']} |")
    failing = [(g["id"], c) for g in rep["gates"] for c in g["checks"] if not c["ok"]]
    if failing:
        lines += ["", "실패한 점검 항목:", ""]
        lines += [f"- {gid} {c['check']}: {c['detail'][:200]}" for gid, c in failing]
    units = rep.get("representative_units") or {}
    if units:
        lines += ["", "대표 단원 실행 검증 규모: " + ", ".join(
            f"{k.replace('unit_', '')} 문제 {v['exercises']}개·예제 {v['examples']}개·변이 검출 {v['mutants']}건" for k, v in sorted(units.items()))]
    lines.append(END)
    block = "\n".join(lines)

    for target in (PROGRESS, REPORT_DOC):
        if not target.is_file():
            continue
        text = target.read_text(encoding="utf-8").replace("\r\n", "\n")
        if BEGIN not in text or END not in text:
            print(f"{target.relative_to(ROOT)}에 검증 결과 구간 표시가 없다.", file=sys.stderr)
            return 1
        head, rest = text.split(BEGIN, 1)
        _, tail = rest.split(END, 1)
        target.write_text(head + block + tail, encoding="utf-8", newline="\n")

    status = json.loads(STATUS.read_text(encoding="utf-8"))
    status["evidence"] = {
        "milestone_report": "progress/milestone1.json",
        "latest_run": f"progress/verification/{rep['timestamp']}/report.json",
        "logs": f"progress/verification/{rep['timestamp']}/logs",
        "timestamp": rep["timestamp"], "commit": rep["commit"], "runner": rep["runner"],
        "verdict": rep["verdict"], "gates_passed": s["passed"], "gates_total": s["gates"],
        "checks_passed": s["checks_passed"], "checks_total": s["checks"],
        "gates": {g["id"]: g["status"] for g in rep["gates"]},
    }
    for m in status.get("milestones", []):
        if m.get("id") == "M1":
            m["status"] = "complete" if rep["complete"] else "in_progress"
            m["verified"] = bool(rep["complete"])
    if UNITS_LEDGER.is_file():
        ledger = json.loads(UNITS_LEDGER.read_text(encoding="utf-8"))
        text = PROGRESS.read_text(encoding="utf-8").replace("\r\n", "\n")
        if UNITS_BEGIN in text and UNITS_END in text:
            head, rest = text.split(UNITS_BEGIN, 1)
            _, tail = rest.split(UNITS_END, 1)
            PROGRESS.write_text(head + units_block(ledger) + tail, encoding="utf-8", newline="\n")
        else:
            print("docs/PROGRESS.md에 단원 판정 구간 표시가 없다.", file=sys.stderr)
            return 1
        status["units"] = {
            "ledger": "progress/units.json", "updated": ledger.get("updated"), "totals": ledger.get("totals", {}),
            "complete": [u for u, r in ledger.get("units", {}).items() if r.get("complete")],
            "incomplete": [u for u, r in ledger.get("units", {}).items() if not r.get("complete")],
        }
    STATUS.write_text(json.dumps(status, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"반영 완료: {rep['verdict']} ({s['passed']}/{s['gates']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())

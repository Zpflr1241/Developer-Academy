#!/usr/bin/env python
"""교육과정 계획 검증기.

content/curriculum/ 아래의 program.yaml, <track>/units.yaml, <track>/exercise-plan.yaml이
MASTER_SPEC의 수량 요구(단원별 문제 수, 유형·난이도 배분, 강의·예제 수 범위)와
스키마, ID 규칙, 선수 관계(DAG)를 만족하는지 결정론적으로 검사한다.

사용법:
    python scripts/check_curriculum_plan.py            # 전체 검사
    python scripts/check_curriculum_plan.py --track java
    python scripts/check_curriculum_plan.py --json      # 기계 판독용 결과

종료 코드: 문제 없음 0, 오류 있음 1.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent
CURR = ROOT / "content" / "curriculum"
SCHEMAS = ROOT / "content" / "schemas"

TYPES = ["implementation", "concept", "debugging", "algorithm", "review", "testing"]

# MASTER_SPEC 5장·6장의 단원별 정규 실습 문제 수 (변경 금지)
SPEC_COUNTS = {
    "java": {
        "J01": 4, "J02": 6, "J03": 7, "J04": 8, "J05": 8, "J06": 9, "J07": 8, "J08": 5,
        "J09": 6, "J10": 9, "J11": 9, "J12": 10, "J13": 6, "J14": 5, "J15": 6, "J16": 5,
        "J17": 4, "J18": 7, "J19": 5, "J20": 5, "J21": 6, "J22": 5, "J23": 4, "J24": 3,
    },
    "rust": {
        "R01": 4, "R02": 6, "R03": 7, "R04": 12, "R05": 12, "R06": 7, "R07": 8, "R08": 9,
        "R09": 10, "R10": 7, "R11": 7, "R12": 4, "R13": 6, "R14": 8, "R15": 8, "R16": 7,
        "R17": 7, "R18": 6, "R19": 6, "R20": 9,
    },
}
# MASTER_SPEC 9장 (전체 300문제 기준)
SPEC_TYPES = {"implementation": 120, "concept": 48, "debugging": 45, "algorithm": 36, "review": 27, "testing": 24}
SPEC_LEVELS = [60, 90, 90, 45, 15]
SPEC_LESSONS = {"java": (90, 120), "rust": (80, 100)}
SPEC_EXAMPLES = {"java": (150, 200), "rust": (120, 180)}

# 채점 방식과 주 유형의 허용 조합
MODE_BY_TYPE = {
    "implementation": {"unit_test", "stdio", "integration"},
    "concept": {"quiz"},
    "debugging": {"unit_test", "stdio", "integration"},
    "algorithm": {"unit_test", "stdio"},
    "review": {"unit_test", "stdio", "integration", "rubric"},
    "testing": {"test_quality"},
}
STARTER_BY_TYPE = {
    "implementation": {"skeleton", "partial", "none"},
    "concept": {"n/a"},
    "debugging": {"buggy", "compile_error"},
    "algorithm": {"skeleton", "partial", "none"},
    "review": {"passing"},
    "testing": {"partial", "skeleton"},
}
PLACEHOLDER = re.compile(r"TODO|TBD|FIXME|작성 예정|추후 작성|\?\?\?", re.IGNORECASE)


def load_yaml(path: Path):
    with path.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


def schema_errors(doc, schema_name: str) -> list[str]:
    schema = json.loads((SCHEMAS / schema_name).read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema)
    out = []
    for e in sorted(validator.iter_errors(doc), key=lambda e: list(e.absolute_path)):
        loc = "/".join(str(p) for p in e.absolute_path) or "(root)"
        out.append(f"{schema_name}: {loc}: {e.message[:200]}")
    return out


def check_track(track: str, all_unit_ids: set[str]) -> tuple[list[str], dict]:
    errors: list[str] = []
    stats: dict = {}
    units_path = CURR / track / "units.yaml"
    plan_path = CURR / track / "exercise-plan.yaml"
    units_doc = load_yaml(units_path)
    plan_doc = load_yaml(plan_path)
    errors += [f"{units_path.name}({track}): {m}" for m in schema_errors(units_doc, "curriculum-units.schema.json")]
    errors += [f"{plan_path.name}({track}): {m}" for m in schema_errors(plan_doc, "exercise-plan.schema.json")]

    units = units_doc.get("units") or []
    spec = SPEC_COUNTS[track]
    ids = [u.get("id") for u in units]
    if ids != list(spec):
        errors.append(f"{track}: 단원 ID 목록이 명세와 다르다: {ids}")
    lesson_ids: dict[str, str] = {}
    lessons_total = 0
    examples_total = 0
    for order, u in enumerate(units, 1):
        uid = u.get("id")
        if u.get("order") != order:
            errors.append(f"{uid}: order가 {order}이어야 한다")
        if u.get("exercise_count") != spec.get(uid):
            errors.append(f"{uid}: exercise_count {u.get('exercise_count')} != 명세 {spec.get(uid)}")
        alloc = u.get("allocation") or {}
        tsum = sum((alloc.get("types") or {}).get(t, 0) for t in TYPES)
        lsum = sum(alloc.get("levels") or [])
        if tsum != spec.get(uid) or lsum != spec.get(uid):
            errors.append(f"{uid}: allocation 합계(types={tsum}, levels={lsum})가 문제 수 {spec.get(uid)}와 다르다")
        for p in u.get("prerequisites") or []:
            if p not in all_unit_ids:
                errors.append(f"{uid}: 존재하지 않는 선수 단원 {p}")
        for i, lesson in enumerate(u.get("lessons") or [], 1):
            lid = lesson.get("id", "")
            if lid != f"{uid}-L{i:02d}":
                errors.append(f"{uid}: 강의 ID {lid}는 {uid}-L{i:02d}이어야 한다")
            if lid in lesson_ids:
                errors.append(f"{uid}: 강의 ID 중복 {lid}")
            lesson_ids[lid] = uid
        lessons_total += len(u.get("lessons") or [])
        examples_total += u.get("planned_examples") or 0
        blob = json.dumps(u, ensure_ascii=False)
        if PLACEHOLDER.search(blob):
            errors.append(f"{uid}: 자리 표시자 문구(TODO 등)가 남아 있다")

    lo, hi = SPEC_LESSONS[track]
    if not lo <= lessons_total <= hi:
        errors.append(f"{track}: 강의 수 {lessons_total}가 범위 {lo}~{hi} 밖이다")
    lo, hi = SPEC_EXAMPLES[track]
    if not lo <= examples_total <= hi:
        errors.append(f"{track}: 계획 예제 수 {examples_total}가 범위 {lo}~{hi} 밖이다")

    # 문제 계획
    exercises = plan_doc.get("exercises") or []
    by_unit: dict[str, list[dict]] = {uid: [] for uid in spec}
    seen: set[str] = set()
    titles: Counter = Counter()
    for ex in exercises:
        eid, uid = ex.get("id", ""), ex.get("unit", "")
        if eid in seen:
            errors.append(f"{eid}: 문제 ID 중복")
        seen.add(eid)
        if uid not in by_unit:
            errors.append(f"{eid}: 알 수 없는 단원 {uid}")
            continue
        if not eid.startswith(uid + "-E"):
            errors.append(f"{eid}: ID 접두사가 단원 {uid}와 다르다")
        by_unit[uid].append(ex)
        titles[ex.get("title", "")] += 1
        t = ex.get("type")
        if ex.get("grading_mode") not in MODE_BY_TYPE.get(t, set()):
            errors.append(f"{eid}: 유형 {t}에 허용되지 않는 채점 방식 {ex.get('grading_mode')}")
        if ex.get("starter") not in STARTER_BY_TYPE.get(t, set()):
            errors.append(f"{eid}: 유형 {t}에 허용되지 않는 시작 코드 형태 {ex.get('starter')}")
        if lesson_ids.get(ex.get("lesson", "")) != uid:
            errors.append(f"{eid}: lesson {ex.get('lesson')}이 단원 {uid}의 강의 목록에 없다")
        if PLACEHOLDER.search(json.dumps(ex, ensure_ascii=False)):
            errors.append(f"{eid}: 자리 표시자 문구(TODO 등)가 남아 있다")
    for title, n in titles.items():
        if n > 1:
            errors.append(f"{track}: 문제 제목 중복 '{title}' ({n}회)")

    unit_by_id = {u.get("id"): u for u in units}
    type_total: Counter = Counter()
    level_total = [0] * 5
    for uid, items in by_unit.items():
        if len(items) != spec[uid]:
            errors.append(f"{uid}: 계획된 문제 수 {len(items)} != 명세 {spec[uid]}")
        expected_ids = [f"{uid}-E{i:02d}" for i in range(1, len(items) + 1)]
        if [e.get("id") for e in items] != expected_ids:
            errors.append(f"{uid}: 문제 ID가 E01부터 순서대로 빈틈없이 나열되어야 한다")
        alloc = (unit_by_id.get(uid) or {}).get("allocation") or {}
        got_types = Counter(e.get("type") for e in items)
        want_types = alloc.get("types") or {}
        for t in TYPES:
            if got_types.get(t, 0) != want_types.get(t, 0):
                errors.append(f"{uid}: 유형 {t} 계획 {got_types.get(t, 0)}개 != 배분 {want_types.get(t, 0)}개")
        got_levels = [sum(1 for e in items if e.get("level") == lv) for lv in range(1, 6)]
        if got_levels != list(alloc.get("levels") or []):
            errors.append(f"{uid}: 난이도 분포 {got_levels} != 배분 {alloc.get('levels')}")
        type_total.update(got_types)
        level_total = [a + b for a, b in zip(level_total, got_levels)]

    stats = {
        "units": len(units),
        "lessons": lessons_total,
        "planned_examples": examples_total,
        "exercises": len(exercises),
        "types": {t: type_total.get(t, 0) for t in TYPES},
        "levels": level_total,
    }
    return errors, stats


def check_dag(tracks: list[str]) -> list[str]:
    """단원 선수 관계가 방향성 비순환 그래프인지 검사한다 (Kahn 알고리즘)."""
    graph: dict[str, list[str]] = {}
    for track in ("java", "rust"):
        for u in load_yaml(CURR / track / "units.yaml").get("units") or []:
            graph[u["id"]] = list(u.get("prerequisites") or [])
    indeg = {n: 0 for n in graph}
    children: dict[str, list[str]] = {n: [] for n in graph}
    for n, pres in graph.items():
        for p in pres:
            if p in graph:
                indeg[n] += 1
                children[p].append(n)
    queue = [n for n, d in indeg.items() if d == 0]
    visited = 0
    while queue:
        n = queue.pop()
        visited += 1
        for c in children[n]:
            indeg[c] -= 1
            if indeg[c] == 0:
                queue.append(c)
    if visited != len(graph):
        cyc = sorted(n for n, d in indeg.items() if d > 0)
        return [f"선수 단원 관계에 순환이 있다: {cyc}"]
    return []


def check_program(all_unit_ids: set[str]) -> list[str]:
    errors = []
    doc = load_yaml(CURR / "program.yaml")
    errors += schema_errors(doc, "program.schema.json")
    known = set(all_unit_ids)
    known |= {p["id"] for p in doc.get("projects") or []}
    known |= {a["id"] for a in doc.get("assessments") or []}
    known |= {s["id"] for s in doc.get("supplements") or []}
    scheduled: set[str] = set()
    for i, wk in enumerate(doc.get("schedule") or [], 1):
        if wk.get("week") != i:
            errors.append(f"program.yaml: schedule {i}번째 항목의 week가 {i}이어야 한다")
        for item in wk.get("items") or []:
            if item not in known:
                errors.append(f"program.yaml: {i}주차 항목 {item}은 정의되지 않은 ID다")
            scheduled.add(item)
    missing = sorted(all_unit_ids - scheduled)
    if missing:
        errors.append(f"program.yaml: 일정에 배치되지 않은 단원 {missing}")
    for kind, n in (("java", 6), ("rust", 6)):
        got = sum(1 for p in doc.get("projects") or [] if p.get("track") == kind)
        if got != n:
            errors.append(f"program.yaml: {kind} 프로젝트 {got}개 != {n}개")
    for track in ("java", "rust"):
        mids = sum(1 for a in doc.get("assessments") or [] if a.get("track") == track and a.get("kind") == "midterm")
        finals = sum(1 for a in doc.get("assessments") or [] if a.get("track") == track and a.get("kind") == "final")
        if mids != 4 or finals != 1:
            errors.append(f"program.yaml: {track} 중간 평가 {mids}회(4회 필요), 최종 평가 {finals}회(1회 필요)")
    for group in ("projects", "assessments", "supplements"):
        for item in doc.get(group) or []:
            for ref in (item.get("prerequisites") or []) + (item.get("covers") or []) + (item.get("recommended_before") or []):
                if ref not in all_unit_ids:
                    errors.append(f"program.yaml: {item.get('id')}가 존재하지 않는 단원 {ref}를 가리킨다")
    return errors


def run(tracks: list[str]) -> dict:
    all_unit_ids = set(SPEC_COUNTS["java"]) | set(SPEC_COUNTS["rust"])
    errors: list[str] = []
    stats: dict = {}
    for track in tracks:
        errs, st = check_track(track, all_unit_ids)
        errors += errs
        stats[track] = st
    if set(tracks) == {"java", "rust"}:
        errors += check_dag(tracks)
        errors += check_program(all_unit_ids)
        total_types = {t: stats["java"]["types"][t] + stats["rust"]["types"][t] for t in TYPES}
        total_levels = [a + b for a, b in zip(stats["java"]["levels"], stats["rust"]["levels"])]
        if total_types != SPEC_TYPES:
            errors.append(f"전체 유형 분포 {total_types} != 명세 {SPEC_TYPES}")
        if total_levels != SPEC_LEVELS:
            errors.append(f"전체 난이도 분포 {total_levels} != 명세 {SPEC_LEVELS}")
        stats["total"] = {
            "exercises": stats["java"]["exercises"] + stats["rust"]["exercises"],
            "types": total_types,
            "levels": total_levels,
        }
        if stats["total"]["exercises"] != 300:
            errors.append(f"전체 정규 실습 문제 수 {stats['total']['exercises']} != 300")
    return {"ok": not errors, "errors": errors, "stats": stats}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--track", choices=["java", "rust"], help="한 트랙만 검사 (전체 합계·DAG·program 검사는 생략)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--content-dir", help="content 디렉터리 (기본: 저장소의 content/). 검증기 자체를 시험할 때 쓴다")
    args = ap.parse_args()
    if args.content_dir:
        global CURR, SCHEMAS
        CURR = Path(args.content_dir).resolve() / "curriculum"
        SCHEMAS = Path(args.content_dir).resolve() / "schemas"
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    result = run([args.track] if args.track else ["java", "rust"])
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for e in result["errors"]:
            print("ERROR", e)
        print(json.dumps(result["stats"], ensure_ascii=False))
        print("OK" if result["ok"] else f"FAILED ({len(result['errors'])} errors)")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())

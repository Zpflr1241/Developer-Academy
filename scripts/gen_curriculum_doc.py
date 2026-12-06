#!/usr/bin/env python
"""docs/CURRICULUM.md 생성기.

교육과정의 원본은 content/curriculum/ 아래의 YAML이다. 이 스크립트는 그 내용을 사람이 읽는 문서로 옮긴다.
계획을 고친 뒤에는 반드시 다시 실행한다.

    python scripts/gen_curriculum_doc.py           # docs/CURRICULUM.md 갱신
    python scripts/gen_curriculum_doc.py --check   # 문서가 최신인지 검사 (다르면 종료 코드 1)
"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CURR = ROOT / "content" / "curriculum"
OUT = ROOT / "docs" / "CURRICULUM.md"
TYPES = [("implementation", "구현"), ("concept", "개념"), ("debugging", "디버깅"), ("algorithm", "알고리즘"), ("review", "리뷰"), ("testing", "테스트")]
TYPE_KO = dict(TYPES)
MODE_KO = {"stdio": "표준 입출력", "unit_test": "단위 테스트", "test_quality": "테스트 품질", "quiz": "퀴즈", "rubric": "루브릭", "integration": "통합 테스트"}


def load(path: Path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def build() -> str:
    program = load(CURR / "program.yaml")
    tracks = {t: load(CURR / t / "units.yaml") for t in ("java", "rust")}
    plans = {t: load(CURR / t / "exercise-plan.yaml")["exercises"] for t in ("java", "rust")}
    authored = {p.name for t in ("java", "rust") for p in (ROOT / "content" / "units" / t).glob("*") if (p / "unit.yaml").is_file()}
    out: list[str] = []
    w = out.append
    w("# CURRICULUM: 전체 교육과정과 300문제 제작 계획")
    w("")
    w("> 이 문서는 `content/curriculum/`의 YAML에서 `scripts/gen_curriculum_doc.py`가 생성한다. 직접 고치지 말고 YAML을 고친 뒤 다시 생성한다.")
    w("> 계획의 수량·분포·선수 관계는 `scripts/check_curriculum_plan.py`가 검증한다.")
    w("")
    w("## 1. 과정 개요")
    w("")
    w(f"- 과정: {program['title']}")
    w("- 순서: Java 기초(J01~J06)로 클래스, 메서드, 배열, 제어 흐름을 다진 뒤 5주차부터 Rust를 병행한다.")
    w("- 진도는 강제하지 않는다. 진단 평가와 단원별 숙달도가 다음 학습을 추천할 뿐이다.")
    w("- 모든 단원·강의·문제·프로젝트는 고유 ID와 선수 학습 ID를 가지며 선수 관계는 방향성 비순환 그래프다.")
    w("")
    w("### 수량 목표와 현재 계획")
    w("")
    w("| 항목 | 목표 | Java 계획 | Rust 계획 |")
    w("|---|---|---:|---:|")
    stats = {}
    for t in ("java", "rust"):
        units = tracks[t]["units"]
        stats[t] = dict(units=len(units), lessons=sum(len(u["lessons"]) for u in units),
                        examples=sum(u["planned_examples"] for u in units), exercises=len(plans[t]))
    tg = program["targets"]
    w(f"| 정규 단원 | {tg['units']['java']} / {tg['units']['rust']} | {stats['java']['units']} | {stats['rust']['units']} |")
    w(f"| 세부 이론 강의 | {tg['lessons']['java'][0]}~{tg['lessons']['java'][1]} / {tg['lessons']['rust'][0]}~{tg['lessons']['rust'][1]} | {stats['java']['lessons']} | {stats['rust']['lessons']} |")
    w(f"| 실행 가능한 예제 | {tg['examples']['java'][0]}~{tg['examples']['java'][1]} / {tg['examples']['rust'][0]}~{tg['examples']['rust'][1]} | {stats['java']['examples']} | {stats['rust']['examples']} |")
    w(f"| 정규 실습 문제 | 정확히 {tg['exercises']['java']} / {tg['exercises']['rust']} | {stats['java']['exercises']} | {stats['rust']['exercises']} |")
    w(f"| 프로젝트 | {tg['projects']['java']} / {tg['projects']['rust']} | {sum(1 for p in program['projects'] if p['track'] == 'java')} | {sum(1 for p in program['projects'] if p['track'] == 'rust')} |")
    w("")
    w("### 문제 유형·난이도 분포")
    w("")
    w("| 주 유형 | 전체 목표 | Java | Rust |")
    w("|---|---:|---:|---:|")
    for key, ko in TYPES:
        j = sum(1 for e in plans["java"] if e["type"] == key)
        r = sum(1 for e in plans["rust"] if e["type"] == key)
        w(f"| {ko} (`{key}`) | {tg['types'][key]} | {j} | {r} |")
    w("")
    w("| 난이도 | 전체 목표 | Java | Rust |")
    w("|---|---:|---:|---:|")
    for lv in range(1, 6):
        j = sum(1 for e in plans["java"] if e["level"] == lv)
        r = sum(1 for e in plans["rust"] if e["level"] == lv)
        w(f"| Lv.{lv} | {tg['levels'][lv - 1]} | {j} | {r} |")
    w("")
    w("## 2. 선수 단원 관계")
    w("")
    w("```mermaid")
    w("flowchart LR")
    for t in ("java", "rust"):
        w(f"  subgraph {t.upper()}")
        for u in tracks[t]["units"]:
            w(f"    {u['id']}[\"{u['id']} {u['title']}\"]")
        w("  end")
    for t in ("java", "rust"):
        for u in tracks[t]["units"]:
            for p in u["prerequisites"]:
                w(f"  {p} --> {u['id']}")
    w("```")
    w("")
    w("## 3. 26주 권장 일정")
    w("")
    w("| 주차 | 중점 | 단원·프로젝트·평가 |")
    w("|---:|---|---|")
    for wk in program["schedule"]:
        w(f"| {wk['week']} | {wk['focus']} | {', '.join(wk['items'])} |")
    w("")
    for t, label in (("java", "Java"), ("rust", "Rust")):
        doc = tracks[t]
        w(f"## {4 if t == 'java' else 5}. {label} 트랙")
        w("")
        w(doc["description"])
        w("")
        w("| ID | 단원 | 주차 | 선수 단원 | 강의 | 문제 | 유형 배분 (구현/개념/디버깅/알고리즘/리뷰/테스트) | 난이도 배분 (Lv.1~5) | 제작 |")
        w("|---|---|---|---|---:|---:|---|---|---|")
        for u in doc["units"]:
            types = "/".join(str(u["allocation"]["types"][k]) for k, _ in TYPES)
            levels = "/".join(map(str, u["allocation"]["levels"]))
            w(f"| {u['id']} | {u['title']} | {', '.join(map(str, u['weeks']))} | {', '.join(u['prerequisites']) or '없음'} | {len(u['lessons'])} | "
              f"{u['exercise_count']} | {types} | {levels} | {'완료' if u['id'] in authored else '계획'} |")
        w("")
        for u in doc["units"]:
            w(f"### {u['id']} {u['title']}")
            w("")
            w(u["summary"])
            w("")
            w("학습 목표:")
            w("")
            for o in u["objectives"]:
                w(f"- {o}")
            w("")
            w("| 강의 | 제목 | 다루는 내용 |")
            w("|---|---|---|")
            for l in u["lessons"]:
                w(f"| {l['id']} | {l['title']} | {l['summary']} |")
            w("")
            w("| 문제 | 제목 | 유형 | 난이도 | 채점 | 시작 코드 | 분 | 학습 목표 |")
            w("|---|---|---|---:|---|---|---:|---|")
            for e in (x for x in plans[t] if x["unit"] == u["id"]):
                w(f"| {e['id']} | {e['title']} | {TYPE_KO[e['type']]} | {e['level']} | {MODE_KO[e['grading_mode']]} | {e['starter']} | "
                  f"{e['estimated_minutes']} | {e['objective']} |")
            w("")
    w("## 6. 프로젝트")
    w("")
    w("| ID | 프로젝트 | 난이도 | 선수 단원 | 설계 선행 | 개요 |")
    w("|---|---|---:|---|---|---|")
    for p in program["projects"]:
        w(f"| {p['id']} | {p['title']} | {p['level']} | {', '.join(p['prerequisites'])} | {'예' if p['design_first'] else '아니오'} | {p['summary']} |")
    w("")
    w("산출물 규격은 `docs/PROJECT_SPEC.md`에 있다. 프로젝트는 정규 실습 문제 300개와 별도로 집계한다.")
    w("")
    w("## 7. 평가")
    w("")
    w("| ID | 종류 | 평가 | 대상 단원 |")
    w("|---|---|---|---|")
    kinds = {"diagnostic": "진단", "midterm": "중간 종합", "final": "최종 종합"}
    for a in program["assessments"]:
        covers = a["covers"]
        span = f"{covers[0]}~{covers[-1]}" if len(covers) > 2 else ", ".join(covers)
        w(f"| {a['id']} | {kinds[a['kind']]} | {a['title']} | {span} |")
    w("")
    w("이 밖에 모든 단원이 사전 진단(`<단원>-PRE`)과 학습 후 평가(`<단원>-POST`)를 가진다. 숙달도 산정 규칙은 `docs/API.md`의 \"숙달도 산정\" 절에 있다.")
    w("")
    w("## 8. 보충 교재")
    w("")
    w("| ID | 제목 | 분류 | 권장 시점 | 내용 |")
    w("|---|---|---|---|---|")
    cats = {"math": "수학", "comparison": "언어 비교", "git": "Git", "docs": "문서 탐색", "opensource": "오픈소스", "debugging": "디버깅"}
    for s in program["supplements"]:
        before = ", ".join(s.get("recommended_before", [])) or "-"
        w(f"| {s['id']} | {s['title']} | {cats[s['category']]} | {before} 이전 | {s['summary']} |")
    w("")
    return "\n".join(out)


def main() -> int:
    text = build()
    if "--check" in sys.argv:
        current = OUT.read_text(encoding="utf-8").replace("\r\n", "\n") if OUT.is_file() else ""
        if current != text:
            print("docs/CURRICULUM.md가 content/curriculum과 다르다. scripts/gen_curriculum_doc.py를 실행한다.")
            return 1
        print("docs/CURRICULUM.md 최신")
        return 0
    OUT.write_text(text, encoding="utf-8", newline="\n")
    print(f"{OUT.relative_to(ROOT)} 생성 ({len(text)}자)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

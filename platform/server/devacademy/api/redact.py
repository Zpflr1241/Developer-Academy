"""채점 결과의 가림 규칙 (docs/API.md "공통 타입" 아래).

- group: "hidden"인 테스트: name → "평가 테스트 N", id → "hidden/N", message·stdin·expected·actual은 빈 문자열.
- mutants[].description은 검출한(killed) 변이에만 남긴다.
- 평가 테스트 코드가 함께 컴파일되다 실패한 경우(compile.stage == "tests") 컴파일러 출력에서 평가 테스트 파일을
  가리키는 진단 블록을 지운다. 평가 테스트의 소스 줄이 오류 메시지에 인용되기 때문이다.
"""
from __future__ import annotations

import copy
import re

HIDDEN_PATH = re.compile(r"tests[/\\]hidden[/\\_]")
# 진단 블록의 시작: javac "path.java:12: error:", cargo "error[E0425]:", "warning:", "error:"
BLOCK_START = re.compile(r"^(\S[^\n]*?\.(java|rs):\d+: |(error|warning)(\[[A-Z0-9]+\])?: )")
HIDDEN_NOTE = "(평가 테스트 코드에서 발생한 진단은 가린다. 문제에서 요구한 이름·시그니처를 확인한다.)"


def scrub_hidden_diagnostics(text: str) -> str:
    """평가 테스트 경로가 등장하는 진단 블록을 안내 문구 하나로 바꾼다."""
    if not text or not HIDDEN_PATH.search(text):
        return text
    blocks: list[list[str]] = [[]]
    for line in text.split("\n"):
        if BLOCK_START.match(line) and blocks[-1]:
            blocks.append([])
        blocks[-1].append(line)
    out: list[str] = []
    noted = False
    for block in blocks:
        if any(HIDDEN_PATH.search(line) for line in block):
            if not noted:
                out.append(HIDDEN_NOTE)
                noted = True
            continue
        out.extend(block)
    return "\n".join(out)


def redact_grade_result(result: dict | None) -> dict | None:
    if result is None:
        return None
    r = copy.deepcopy(result)
    n = 0
    for t in r.get("tests", []):
        if t.get("group") == "hidden":
            n += 1
            t["id"] = f"hidden/{n}"
            t["name"] = f"평가 테스트 {n}"
            t["message"] = ""
            for key in ("stdin", "expected", "actual"):
                if key in t:
                    t[key] = ""
    for m in r.get("mutants", []):
        if not m.get("killed"):
            m["description"] = None
    comp = r.get("compile")
    if isinstance(comp, dict) and comp.get("output"):
        comp["output"] = scrub_hidden_diagnostics(comp["output"])
    if r.get("message"):
        r["message"] = scrub_hidden_diagnostics(r["message"])
    return r


def public_quiz_questions(questions: list[dict]) -> list[dict]:
    """정답·해설·정규화 규칙을 뺀 문항 목록."""
    out = []
    for q in questions or []:
        item = {"id": q["id"], "type": q["type"], "prompt": q.get("prompt", "")}
        if q.get("options") is not None:
            item["options"] = [{"id": o["id"], "text": o["text"]} for o in q["options"]]
        for key in ("unit", "concept", "level"):
            if q.get(key) is not None:
                item[key] = q[key]
        out.append(item)
    return out

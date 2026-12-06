"""상태, 교육과정, 단원, 강의, 검색, 노트, 오류 형식, 테스트 콘텐츠의 스키마 적합성."""
from __future__ import annotations

import json
from pathlib import Path

import jsonschema
import pytest
import yaml
from referencing import Registry, Resource

from conftest import EXPLANATION_WORD, LESSON_WORD, SCHEMAS
from devacademy.content.repository import parse_front_matter


# ───────────────────────── 테스트 콘텐츠가 스키마를 따르는지 ─────────────────────────

def _validators() -> dict:
    schemas = {p.name: json.loads(p.read_text(encoding="utf-8")) for p in SCHEMAS.glob("*.schema.json")}
    registry = Registry().with_resources((name, Resource.from_contents(s)) for name, s in schemas.items())
    return {name: jsonschema.Draft202012Validator(s, registry=registry) for name, s in schemas.items()}


def test_fixture_content_matches_schemas(content_dir: Path):
    v = _validators()
    load = lambda p: yaml.safe_load(p.read_text(encoding="utf-8"))  # noqa: E731
    checks = [("program.schema.json", content_dir / "curriculum" / "program.yaml")]
    for track in ("java", "rust"):
        checks.append(("curriculum-units.schema.json", content_dir / "curriculum" / track / "units.yaml"))
        checks.append(("exercise-plan.schema.json", content_dir / "curriculum" / track / "exercise-plan.yaml"))
    checks += [("unit.schema.json", p) for p in content_dir.glob("units/*/*/unit.yaml")]
    checks += [("exercise.schema.json", p) for p in content_dir.glob("units/*/*/exercises/*/exercise.yaml")]
    checks += [("example.schema.json", p) for p in content_dir.glob("units/*/*/lessons/*/examples/*/example.yaml")]
    checks += [("assessment.schema.json", p) for p in content_dir.glob("units/*/*/assessments/*.yaml")]
    checks += [("assessment.schema.json", p) for p in content_dir.glob("assessments/*.yaml")]
    checks += [("quiz.schema.json", p) for p in content_dir.glob("units/*/*/exercises/*/quiz.yaml")]
    errors = []
    for schema, path in checks:
        errors += [f"{path.name}: {e.message}" for e in v[schema].iter_errors(load(path))]
    for p in content_dir.glob("units/*/*/lessons/*/lesson.md"):
        fm, _ = parse_front_matter(p.read_text(encoding="utf-8"))
        errors += [f"{p.parent.name}: {e.message}" for e in v["lesson.schema.json"].iter_errors(fm)]
    assert len(checks) > 15
    assert errors == []


# ───────────────────────── 상태와 교육과정 ─────────────────────────

def test_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok" and body["version"] == "0.1.0"
    assert set(body["runner"]) >= {"mode", "available", "isolated", "images"}
    assert body["content"] == {"units_available": 2, "units_planned": 3, "lessons": 3, "exercises": 8,
                               "exercises_planned": 10, "load_errors": 0}


def test_reload_content(client, state):
    before = state.content
    r = client.post("/api/admin/reload-content")
    assert r.status_code == 200
    assert r.json()["exercises"] == 8
    assert state.content is not before


def test_curriculum(client):
    body = client.get("/api/curriculum").json()
    assert body["title"] == "테스트 교육과정"
    tracks = {t["id"]: t for t in body["tracks"]}
    java_units = [u["id"] for u in tracks["java"]["units"]]
    assert java_units == ["J99", "J98"]
    j99, j98 = tracks["java"]["units"]
    assert j99["available"] is True and j98["available"] is False
    assert j98["planned_lessons"] == 2 and j98["planned_exercises"] == 1
    assert j98["progress"]["mastery"] is None and j98["progress"]["status"] == "not_started"
    assert j99["progress"]["lessons_total"] == 2 and j99["progress"]["exercises_total"] == 5
    assert {"from": "J99", "to": "J98"} in body["edges"]
    assert len(body["schedule"]) == 26
    assessments = {a["id"]: a for a in body["assessments"]}
    assert assessments["DIAG-JAVA"]["available"] is True and assessments["J-MID1"]["available"] is False
    assert body["projects"][0]["id"] == "J-P01" and body["projects"][0]["available"] is False
    assert body["supplements"][0]["available"] is False
    assert body["totals"] == {"exercises_planned": 10, "exercises_available": 8, "lessons_planned": 7, "lessons_available": 3}


def test_unit_available(client):
    r = client.get("/api/units/J99")
    assert r.status_code == 200
    u = r.json()
    assert u["available"] is True
    assert [l["id"] for l in u["lessons"]] == ["J99-L01", "J99-L02", "J99-L03"]
    assert [l["available"] for l in u["lessons"]] == [True, True, False]
    ex = {e["id"]: e for e in u["exercises"]}
    assert list(ex)[:5] == ["J99-E01", "J99-E02", "J99-E03", "J99-E04", "J99-E05"]
    assert ex["J99-E06"]["available"] is False and ex["J99-E01"]["grading_mode"] == "unit_test"
    assert ex["J99-E01"]["status"] == "not_started" and ex["J99-E01"]["best_score"] is None
    assessments = {a["id"]: a for a in u["assessments"]}
    assert assessments["J99-POST"]["available"] is True and assessments["J99-POST"]["kind"] == "unit_post"
    assert assessments["J99-PRE"]["available"] is False
    assert u["next_units"] == [{"id": "J98", "title": "계획만 있는 단원"}]
    assert u["objectives"]


def test_unit_planned_only(client):
    r = client.get("/api/units/J98")
    assert r.status_code == 200
    u = r.json()
    assert u["available"] is False
    assert [l["id"] for l in u["lessons"]] == ["J98-L01", "J98-L02"]
    assert all(not l["available"] for l in u["lessons"])
    assert [e["id"] for e in u["exercises"]] == ["J98-E01"] and u["exercises"][0]["available"] is False
    assert u["prerequisite_units"] == [{"id": "J99", "title": "검증용 배열 단원", "available": True, "status": "not_started"}]
    assert u["progress"]["mastery"] is None


def test_unit_not_found(client):
    r = client.get("/api/units/J77")
    assert r.status_code == 404
    assert r.json() == {"detail": {"code": "not_found", "message": "단원을 찾을 수 없다: J77"}}


# ───────────────────────── 강의 ─────────────────────────

def test_lesson_view_and_complete(client, state):
    r = client.get("/api/lessons/J99-L01")
    assert r.status_code == 200
    lesson = r.json()
    assert lesson["unit_title"] == "검증용 배열 단원"
    assert "{{example:J99-L01-X01}}" in lesson["body_markdown"]
    assert set(lesson["examples"]) == {"J99-L01-X01", "J99-L01-X02", "J99-L01-X03"}
    x1 = lesson["examples"]["J99-L01-X01"]
    assert x1["kind"] == "runnable" and x1["language"] == "java"
    assert x1["files"][0]["path"] == "Main.java" and "int[] b = a;" in x1["files"][0]["content"]
    assert x1["expected"]["stdout"].startswith("[9, 2, 3]")
    assert lesson["prev"] is None and lesson["next"] == {"id": "J99-L02", "title": "표준 입출력과 테스트"}
    assert [e["id"] for e in lesson["related_exercises"]] == ["J99-E04", "J99-E01"]
    assert lesson["completed"] is False and lesson["completed_at"] is None
    assert state.store.lesson_get("J99-L01")["last_viewed_at"]

    r = client.post("/api/lessons/J99-L01/complete", json={"completed": True})
    assert r.status_code == 200
    done = r.json()
    assert done["id"] == "J99-L01" and done["completed"] is True and done["completed_at"].endswith("Z")
    assert client.get("/api/lessons/J99-L01").json()["completed"] is True
    unit = client.get("/api/units/J99").json()
    assert unit["progress"]["lessons_done"] == 1 and unit["progress"]["status"] == "in_progress"

    r = client.post("/api/lessons/J99-L01/complete", json={"completed": False})
    assert r.json() == {"id": "J99-L01", "completed": False, "completed_at": None}

    l2 = client.get("/api/lessons/J99-L02").json()
    assert l2["prerequisites"] == [{"id": "J99-L01", "kind": "lesson", "title": "배열과 별칭", "available": True}]


def test_lesson_not_available_and_not_found(client):
    r = client.get("/api/lessons/J99-L03")
    assert r.status_code == 404 and r.json()["detail"]["code"] == "not_available"
    r = client.post("/api/lessons/J98-L01/complete", json={"completed": True})
    assert r.status_code == 404 and r.json()["detail"]["code"] == "not_available"
    r = client.get("/api/lessons/J99-L77")
    assert r.status_code == 404 and r.json()["detail"]["code"] == "not_found"


# ───────────────────────── 검색 ─────────────────────────

def test_search_korean_substring(client):
    # 강의 본문의 낱말 일부(부분 문자열)로 찾는다
    r = client.get("/api/search", params={"q": LESSON_WORD[:4]})
    body = r.json()
    assert r.status_code == 200 and body["total"] >= 1
    assert body["results"][0]["id"] == "J99-L01"
    hit = body["results"][0]
    assert hit["kind"] == "lesson" and hit["unit"] == "J99" and hit["unit_title"] == "검증용 배열 단원"
    assert LESSON_WORD[:4] in hit["snippet"] and hit["available"] is True


def test_search_includes_example_source_and_all_terms(client):
    # 예제 소스(Main.java)에만 있는 문자열도 강의 검색에 걸린다
    ids = [x["id"] for x in client.get("/api/search", params={"q": "Arrays.toString"}).json()["results"]]
    assert "J99-L01" in ids
    # 공백으로 나눈 모든 검색어를 포함해야 한다 (대소문자 무시)
    both = client.get("/api/search", params={"q": "arrays.TOSTRING 별칭"}).json()
    assert [x["id"] for x in both["results"]] == ["J99-L01"]
    assert client.get("/api/search", params={"q": "arrays.tostring 존재하지않는말"}).json()["total"] == 0


def test_search_excludes_explanations_and_solutions(client):
    assert client.get("/api/search", params={"q": EXPLANATION_WORD}).json()["total"] == 0
    assert client.get("/api/search", params={"q": "SECRET_"}).json()["total"] == 0
    # 문제 명세와 계획만 있는 항목은 검색된다
    planned = client.get("/api/search", params={"q": "계획만 있는 단원"}).json()["results"]
    assert planned[0]["id"] == "J98" and planned[0]["available"] is False


def test_search_empty_and_limit(client):
    assert client.get("/api/search", params={"q": "  "}).json() == {"query": "", "total": 0, "results": []}
    assert client.get("/api/search").json()["total"] == 0
    body = client.get("/api/search", params={"q": "검증", "limit": 2}).json()
    assert len(body["results"]) == 2 and body["total"] > 2
    scores = [x["score"] for x in body["results"]]
    assert scores == sorted(scores, reverse=True)


# ───────────────────────── 노트 ─────────────────────────

def test_notes(client):
    r = client.get("/api/notes/J99-L01")
    assert r.json() == {"target_id": "J99-L01", "body": "", "updated_at": None}
    r = client.put("/api/notes/J99-L01", json={"body": "참조 복사 정리"})
    assert r.status_code == 200 and r.json()["updated_at"]
    assert client.get("/api/notes/J99-L01").json()["body"] == "참조 복사 정리"
    assert client.put("/api/notes/J98", json={"body": "계획 단원 메모"}).status_code == 200
    r = client.get("/api/notes/NOPE-1")
    assert r.status_code == 404 and r.json()["detail"]["code"] == "not_found"
    assert client.put("/api/notes/J99-L01", json={}).status_code == 422


@pytest.mark.parametrize("path", ["/api/exercises/J77-E01", "/api/assessments/NOPE", "/api/submissions/9999",
                                  "/api/assessments/DIAG-JAVA/latest"])
def test_not_found_format(client, path):
    r = client.get(path)
    assert r.status_code == 404
    detail = r.json()["detail"]
    assert detail["code"] == "not_found" and isinstance(detail["message"], str) and detail["message"]


def test_cors_allows_dev_frontend(client):
    r = client.options("/api/health", headers={"Origin": "http://localhost:3000", "Access-Control-Request-Method": "GET"})
    assert r.headers.get("access-control-allow-origin") == "http://localhost:3000"
    r = client.get("/api/health", headers={"Origin": "http://evil.example"})
    assert "access-control-allow-origin" not in r.headers

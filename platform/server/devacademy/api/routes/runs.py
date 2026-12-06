"""자유 실행: 플레이그라운드, 강의 예제 실행. 채점 기록에 남지 않는다."""
from __future__ import annotations

from fastapi import APIRouter, Depends

from ...runner import grading
from .. import views as V
from ..deps import get_state
from ..errors import bad_request, not_found
from ..schemas import ExampleRunBody, PlaygroundBody
from ..state import AppState

router = APIRouter(prefix="/api")


@router.post("/playground/run")
def playground_run(body: PlaygroundBody, state: AppState = Depends(get_state)) -> dict:
    files = V.files_to_dict(body.files)
    if body.language == "java":
        if "Main.java" not in files:
            raise bad_request("Java 프로그램에는 진입점 Main.java(public class Main)가 필요하다")
    else:
        if "main.rs" not in files and "src/main.rs" not in files:
            raise bad_request("Rust 프로그램에는 진입점 main.rs 또는 src/main.rs가 필요하다")
        if "main.rs" in files and "src/main.rs" in files:
            raise bad_request("main.rs와 src/main.rs를 함께 보낼 수 없다")
        files = grading.example_files_for_run("rust", files)
    state.runner.require(body.language)
    with state.runner.slot():
        return grading.run_program(body.language, files, body.stdin or "")


@router.post("/examples/{example_id}/run")
def example_run(example_id: str, body: ExampleRunBody | None = None, state: AppState = Depends(get_state)) -> dict:
    ex = state.repo.examples.get(example_id)
    if ex is None:
        raise not_found(f"예제를 찾을 수 없다: {example_id}")
    meta = ex.meta
    language = meta.get("language", "")
    if language not in ("java", "rust"):
        raise bad_request(f"예제 언어를 알 수 없다: {language}")
    body = body or ExampleRunBody()
    files = V.files_to_dict(body.files) if body.files is not None else ex.files()
    if not files:
        raise bad_request("실행할 파일이 없다")
    stdin = body.stdin if body.stdin is not None else (meta.get("stdin") or "")
    expected = dict(meta.get("expected") or {})
    state.runner.require(language)
    with state.runner.slot():
        check = grading.check_example(language, meta.get("kind", "runnable"), files, expected, stdin)
    return {"result": check["run"], "expected": expected, "matches_expected": bool(check["ok"])}

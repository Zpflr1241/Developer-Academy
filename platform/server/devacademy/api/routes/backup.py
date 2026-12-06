"""학습자 데이터 백업과 복원."""
from __future__ import annotations

import json

from fastapi import APIRouter, Depends, Request
from fastapi.responses import Response
from starlette.concurrency import run_in_threadpool

from ...store import backup as B
from ..deps import get_state
from ..errors import bad_request
from ..state import AppState

router = APIRouter(prefix="/api/backup")

MAX_RESTORE_BYTES = 512 * 1024 * 1024


@router.get("/export")
def export(state: AppState = Depends(get_state)) -> Response:
    doc = B.export_backup(state.store, state.version)
    state.store.meta_set("last_export_at", doc["created_at"])
    filename = B.backup_filename()
    body = json.dumps(doc, ensure_ascii=False, indent=1).encode("utf-8")
    return Response(content=body, media_type="application/json",
                    headers={"Content-Disposition": f'attachment; filename="{filename}"'})


@router.post("/restore")
async def restore(request: Request, state: AppState = Depends(get_state)) -> dict:
    raw = await request.body()
    if len(raw) > MAX_RESTORE_BYTES:
        raise bad_request("백업 파일이 너무 크다")
    try:
        doc = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as e:
        raise bad_request(f"요청 본문이 올바른 JSON이 아니다: {e}") from e
    try:
        return await run_in_threadpool(B.restore_backup, state.store, doc, state.backups_dir, state.version)
    except B.BackupError as e:
        raise bad_request(str(e)) from e


@router.get("/status")
def status(state: AppState = Depends(get_state)) -> dict:
    return {"counts": state.store.table_counts(), "db_path": str(state.store.path),
            "schema_version": state.store.schema_version(), "last_export_at": state.store.meta_get("last_export_at")}


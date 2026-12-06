"""API 오류 형식: {"detail": {"code": "...", "message": "..."}} (docs/API.md "오류 형식")."""
from __future__ import annotations

from fastapi import HTTPException


class ApiError(HTTPException):
    def __init__(self, status_code: int, code: str, message: str):
        super().__init__(status_code=status_code, detail={"code": code, "message": message})


def bad_request(message: str) -> ApiError:
    return ApiError(400, "bad_request", message)


def not_found(message: str) -> ApiError:
    return ApiError(404, "not_found", message)


def not_available(message: str) -> ApiError:
    return ApiError(404, "not_available", message)


def locked(message: str) -> ApiError:
    return ApiError(403, "locked", message)


def conflict(message: str) -> ApiError:
    return ApiError(409, "conflict", message)


def runner_unavailable(message: str) -> ApiError:
    return ApiError(503, "runner_unavailable", message)

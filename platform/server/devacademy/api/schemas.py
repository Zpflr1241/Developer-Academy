"""요청 본문 스키마. 응답은 docs/API.md의 형태를 그대로 담은 dict로 돌려준다."""
from __future__ import annotations

from typing import Literal, Union

from pydantic import BaseModel, Field

QuizAnswers = dict[str, Union[str, list[str]]]


class FileEntry(BaseModel):
    path: str
    content: str


class FilesBody(BaseModel):
    files: list[FileEntry]


class RunBody(BaseModel):
    files: list[FileEntry]
    stdin: str | None = None


class SubmitBody(BaseModel):
    files: list[FileEntry] | None = None
    answers: QuizAnswers | None = None


class CompleteBody(BaseModel):
    completed: bool = True


class UnlockBody(BaseModel):
    confirm: bool


class RubricBody(BaseModel):
    checked: list[str]


class PlaygroundBody(BaseModel):
    language: Literal["java", "rust"]
    files: list[FileEntry]
    stdin: str = ""


class ExampleRunBody(BaseModel):
    files: list[FileEntry] | None = None
    stdin: str | None = None


class AnswersBody(BaseModel):
    answers: QuizAnswers


class NoteBody(BaseModel):
    body: str = Field(max_length=200_000)

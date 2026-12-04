"""Загрузка справочников системы."""

from __future__ import annotations

import json
import os
import sys
from typing import Any

from .models import ApplicantProfile, Direction

DEFAULT_DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))), "data")


def data_root() -> str:
    """Каталог справочников: в собранном приложении — внутри образа."""
    bundle = getattr(sys, "_MEIPASS", None)
    if bundle:
        return os.path.join(bundle, "data")
    return DEFAULT_DATA_DIR


def _read_json(path: str) -> Any:
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def load_directions(data_dir: str | None = None) -> list[Direction]:
    """Читает справочник направлений подготовки."""
    data_dir = data_dir or data_root()
    raw = _read_json(os.path.join(data_dir, "directions.json"))
    return [
        Direction(
            code=item["code"],
            title=item["title"],
            profile=item["profile"],
            exams=tuple(item["exams"]),
            passing_score=int(item["passing_score"]),
            budget_places=int(item["budget_places"]),
            forms=tuple(item["forms"]),
            interests=tuple(item.get("interests", ())),
        )
        for item in raw
    ]


def load_weights(data_dir: str | None = None) -> dict[str, float]:
    """Читает веса критериев оценки."""
    data_dir = data_dir or data_root()
    return {key: float(value) for key, value in
            _read_json(os.path.join(data_dir, "weights.json")).items()}


def load_profile(path: str) -> ApplicantProfile:
    """Читает профиль абитуриента из файла JSON."""
    raw = _read_json(path)
    return ApplicantProfile(
        scores={name: int(score) for name, score in raw["scores"].items()},
        interests=tuple(raw.get("interests", ())),
        preferred_form=raw.get("preferred_form", "очная"),
        wants_budget=bool(raw.get("wants_budget", False)),
    )

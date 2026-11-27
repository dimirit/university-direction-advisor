"""Журнал расчётов и выгрузка отчётов."""

from __future__ import annotations

import json
import os
import sys
import tempfile
from datetime import datetime

from .models import Score


def _is_writable(path: str) -> bool:
    try:
        os.makedirs(path, exist_ok=True)
        probe = os.path.join(path, ".write-test")
        with open(probe, "w", encoding="utf-8") as handle:
            handle.write("ok")
        os.remove(probe)
        return True
    except OSError:
        return False


def user_data_dir() -> str:
    """Каталог для журнала расчётов: первый доступный для записи."""
    candidates = []
    base = os.environ.get("LOCALAPPDATA")
    if base:
        candidates.append(os.path.join(base, "UniversityAdvisor"))
    if getattr(sys, "frozen", False):
        candidates.append(os.path.join(os.path.dirname(sys.executable),
                                       "UniversityAdvisor"))
    candidates.append(os.path.join(os.path.expanduser("~"), "Documents",
                                   "UniversityAdvisor"))
    candidates.append(os.path.join(tempfile.gettempdir(), "UniversityAdvisor"))
    for path in candidates:
        if _is_writable(path):
            return path
    return candidates[0]


def journal_path(root: str = "reports") -> str:
    os.makedirs(root, exist_ok=True)
    return os.path.join(root, "journal.jsonl")


def write_journal(scores: list[Score], root: str = "reports") -> str:
    """Дописывает строку журнала по результатам расчёта."""
    path = journal_path(root)
    record = {
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "results": [
            {"code": item.direction.code, "value": round(item.value, 4)}
            for item in scores
        ],
    }
    with open(path, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    return path


def build_report(scores: list[Score], explain_fn) -> str:
    """Формирует текстовый отчёт о рекомендации."""
    header = ["Рекомендация по выбору направления обучения", "=" * 46, ""]
    body = [explain_fn(item) for item in scores]
    return "\n".join(header) + "\n\n".join(body) + "\n"

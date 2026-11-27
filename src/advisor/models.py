"""Модели предметной области."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Direction:
    """Направление подготовки университета."""

    code: str
    title: str
    profile: str
    exams: tuple[str, ...]
    passing_score: int
    budget_places: int
    forms: tuple[str, ...]
    interests: tuple[str, ...] = ()

    @property
    def label(self) -> str:
        return f"{self.code} {self.title}"


@dataclass(frozen=True)
class ApplicantProfile:
    """Профиль абитуриента, по которому подбирается направление."""

    scores: dict[str, int]
    interests: tuple[str, ...] = ()
    preferred_form: str = "очная"
    wants_budget: bool = False

    @property
    def total(self) -> int:
        return sum(self.scores.values())


@dataclass(frozen=True)
class Score:
    """Результат оценки одного направления."""

    direction: Direction
    value: float
    parts: dict[str, float] = field(default_factory=dict)

    @property
    def percent(self) -> float:
        return round(self.value * 100, 1)

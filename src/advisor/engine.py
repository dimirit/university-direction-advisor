"""Ядро расчёта рекомендаций."""

from __future__ import annotations

from .models import ApplicantProfile, Direction, Score

WEIGHT_KEYS = ("ball", "subject", "interest", "form")


def _clamp(value: float) -> float:
    return max(0.0, min(1.0, value))


def ball_ratio(profile: ApplicantProfile, direction: Direction) -> float:
    """Отношение набранных баллов к проходному баллу направления."""
    if direction.passing_score <= 0:
        return 0.0
    return _clamp(profile.total / direction.passing_score)


def subject_ratio(profile: ApplicantProfile, direction: Direction) -> float:
    """Доля предметов направления, по которым у абитуриента есть результат."""
    if not direction.exams:
        return 0.0
    matched = sum(1 for exam in direction.exams if profile.scores.get(exam, 0) > 0)
    return matched / len(direction.exams)


def interest_ratio(profile: ApplicantProfile, direction: Direction) -> float:
    """Доля совпавших интересов абитуриента и профиля направления."""
    if not direction.interests:
        return 0.0
    wanted = {item.strip().lower() for item in profile.interests}
    offered = {item.strip().lower() for item in direction.interests}
    return len(wanted & offered) / len(offered)


def form_ratio(profile: ApplicantProfile, direction: Direction) -> float:
    """Совпадение желаемой формы обучения."""
    return 1.0 if profile.preferred_form.lower() in {f.lower() for f in direction.forms} else 0.0


def evaluate(profile: ApplicantProfile, direction: Direction,
             weights: dict[str, float]) -> Score:
    """Считает интегральную оценку соответствия абитуриента направлению."""
    parts = {
        "ball": ball_ratio(profile, direction),
        "subject": subject_ratio(profile, direction),
        "interest": interest_ratio(profile, direction),
        "form": form_ratio(profile, direction),
    }
    total = sum(weights.get(key, 0.0) * parts[key] for key in WEIGHT_KEYS)
    return Score(direction=direction, value=_clamp(total), parts=parts)


def rank(profile: ApplicantProfile, directions: list[Direction],
         weights: dict[str, float], top: int | None = None) -> list[Score]:
    """Возвращает направления, отсортированные по убыванию оценки."""
    scores = [evaluate(profile, direction, weights) for direction in directions]
    scores.sort(key=lambda item: (-item.value, item.direction.passing_score))
    return scores[:top] if top else scores


def explain(score: Score, weights: dict[str, float]) -> str:
    """Поясняет вклад каждого критерия в итоговую оценку."""
    lines = [f"{score.direction.label} — соответствие {score.percent}%"]
    titles = {
        "ball": "баллы к проходному",
        "subject": "набор предметов",
        "interest": "совпадение интересов",
        "form": "форма обучения",
    }
    for key in WEIGHT_KEYS:
        contribution = weights.get(key, 0.0) * score.parts[key] * 100
        lines.append(
            f"  {titles[key]}: {score.parts[key] * 100:.0f}% x вес "
            f"{weights.get(key, 0.0):.2f} = {contribution:.1f}%"
        )
    return "\n".join(lines)

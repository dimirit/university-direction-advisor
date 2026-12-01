"""Модульные тесты ядра расчёта."""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), "src"))

from advisor.engine import (ball_ratio, evaluate, explain, form_ratio,
                            interest_ratio, rank, subject_ratio)
from advisor.models import ApplicantProfile, Direction

DIRECTION = Direction(
    code="09.03.03",
    title="Прикладная информатика",
    profile="Прикладная информатика в экономике",
    exams=("Математика", "Информатика", "Русский язык"),
    passing_score=231,
    budget_places=60,
    forms=("очная", "очно-заочная"),
    interests=("программирование", "данные", "экономика"),
)

PROFILE = ApplicantProfile(
    scores={"Математика": 82, "Информатика": 88, "Русский язык": 74},
    interests=("программирование", "данные"),
    preferred_form="очная",
    wants_budget=True,
)

WEIGHTS = {"ball": 0.45, "subject": 0.25, "interest": 0.20, "form": 0.10}


class BallRatioTest(unittest.TestCase):
    def test_full_match(self):
        profile = ApplicantProfile(scores={"Математика": 231})
        self.assertAlmostEqual(ball_ratio(profile, DIRECTION), 1.0)

    def test_not_exceed_one(self):
        profile = ApplicantProfile(scores={"Математика": 300})
        self.assertEqual(ball_ratio(profile, DIRECTION), 1.0)

    def test_zero_passing_score(self):
        direction = Direction("00.00.00", "Тест", "", (), 0, 0, ())
        self.assertEqual(ball_ratio(PROFILE, direction), 0.0)


class SubjectRatioTest(unittest.TestCase):
    def test_all_subjects_present(self):
        self.assertAlmostEqual(subject_ratio(PROFILE, DIRECTION), 1.0)

    def test_missing_subject(self):
        profile = ApplicantProfile(scores={"Математика": 90})
        self.assertAlmostEqual(subject_ratio(profile, DIRECTION), 1 / 3)

    def test_empty_exams(self):
        direction = Direction("00.00.00", "Тест", "", (), 100, 1, ())
        self.assertEqual(subject_ratio(PROFILE, direction), 0.0)


class InterestRatioTest(unittest.TestCase):
    def test_half_of_interests(self):
        self.assertAlmostEqual(interest_ratio(PROFILE, DIRECTION), 2 / 3)

    def test_case_insensitive(self):
        profile = ApplicantProfile(scores={}, interests=("Программирование",))
        self.assertGreater(interest_ratio(profile, DIRECTION), 0)


class FormRatioTest(unittest.TestCase):
    def test_match(self):
        self.assertEqual(form_ratio(PROFILE, DIRECTION), 1.0)

    def test_mismatch(self):
        profile = ApplicantProfile(scores={}, preferred_form="заочная")
        self.assertEqual(form_ratio(profile, DIRECTION), 0.0)


class EvaluateTest(unittest.TestCase):
    def test_weights_sum(self):
        score = evaluate(PROFILE, DIRECTION, WEIGHTS)
        expected = (0.45 * min(1.0, 244 / 231) + 0.25 * 1.0
                    + 0.20 * 2 / 3 + 0.10 * 1.0)
        self.assertAlmostEqual(score.value, expected, places=6)

    def test_percent_is_rounded(self):
        score = evaluate(PROFILE, DIRECTION, WEIGHTS)
        self.assertEqual(score.percent, round(score.value * 100, 1))

    def test_explain_mentions_criteria(self):
        score = evaluate(PROFILE, DIRECTION, WEIGHTS)
        text = explain(score, WEIGHTS)
        self.assertIn("баллы к проходному", text)
        self.assertIn("форма обучения", text)


class RankTest(unittest.TestCase):
    def test_sorted_desc(self):
        other = Direction("10.03.01", "ИБ", "", ("Математика", "Физика", "Русский язык"),
                          252, 15, ("очная",), ("безопасность",))
        result = rank(PROFILE, [other, DIRECTION], WEIGHTS)
        self.assertGreaterEqual(result[0].value, result[1].value)

    def test_top_limit(self):
        result = rank(PROFILE, [DIRECTION, DIRECTION, DIRECTION], WEIGHTS, top=2)
        self.assertEqual(len(result), 2)


if __name__ == "__main__":
    unittest.main()

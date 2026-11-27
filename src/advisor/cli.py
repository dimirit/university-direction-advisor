"""Командный интерфейс системы."""

from __future__ import annotations

import argparse
import sys

from . import __version__
from .data import load_directions, load_profile, load_weights
from .engine import explain, rank
from .storage import build_report, write_journal


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="advisor",
        description="Подбор направления обучения в университете",
    )
    parser.add_argument("--profile", required=True,
                        help="путь к файлу профиля абитуриента (JSON)")
    parser.add_argument("--top", type=int, default=5,
                        help="сколько направлений вывести (по умолчанию 5)")
    parser.add_argument("--data-dir", default=None, help="каталог справочников")
    parser.add_argument("--report", default=None,
                        help="сохранить текстовый отчёт по указанному пути")
    parser.add_argument("--no-journal", action="store_true",
                        help="не записывать расчёт в журнал")
    parser.add_argument("--version", action="version",
                        version=f"advisor {__version__}")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    profile = load_profile(args.profile)
    data_dir = args.data_dir
    directions = load_directions(data_dir) if data_dir else load_directions()
    weights = load_weights(data_dir) if data_dir else load_weights()

    scores = rank(profile, directions, weights, top=args.top)
    if not scores:
        print("Не найдено ни одного направления", file=sys.stderr)
        return 1

    print(f"Абитуриент: сумма баллов {profile.total}, форма "
          f"{profile.preferred_form}")
    print("-" * 62)
    print(f"{'N':<3}{'Код':<10}{'Направление':<44}{'Балл':>5}")
    for index, item in enumerate(scores, start=1):
        print(f"{index:<3}{item.direction.code:<10}"
              f"{item.direction.title[:42]:<44}{item.percent:>5}")

    best = scores[0]
    print("-" * 62)
    print(explain(best, weights))

    if args.report:
        text = build_report(scores, lambda s: explain(s, weights))
        with open(args.report, "w", encoding="utf-8") as handle:
            handle.write(text)
        print(f"Отчёт сохранён: {args.report}")

    if not args.no_journal:
        path = write_journal(scores)
        print(f"Журнал расчётов: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

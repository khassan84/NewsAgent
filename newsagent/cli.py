"""Command line entry point for NewsAgent."""

from __future__ import annotations

import argparse
import logging

from .filters import MAX_AGE_WEEKS
from .pipeline import run
from .store import DEFAULT_OUTPUT_PATH, DEFAULT_SEEN_PATH


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="newsagent", description="Collect car news articles.")
    parser.add_argument("--config", default="website.json", help="path to website.json")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT_PATH), help="output JSON path")
    parser.add_argument("--seen", default=str(DEFAULT_SEEN_PATH), help="already-read URLs file")
    parser.add_argument(
        "--max-age-weeks", type=int, default=MAX_AGE_WEEKS, help="drop articles older than this"
    )
    parser.add_argument("--verbose", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(levelname)s %(message)s",
    )
    result = run(
        config_path=args.config,
        output_path=args.output,
        seen_path=args.seen,
        max_age_weeks=args.max_age_weeks,
    )
    logging.info("fetched=%d kept=%d saved to %s", result.fetched, result.kept, result.output_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

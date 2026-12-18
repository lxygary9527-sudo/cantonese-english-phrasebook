#!/usr/bin/env python3
"""Cantonese-English Daily Phrasebook.

A small, dependency-free CLI that helps Cantonese speakers practise
everyday spoken English for life in Hong Kong / Macau and for travel.

Examples:
    python3 phrasebook.py categories
    python3 phrasebook.py list --category coffee-shop
    python3 phrasebook.py search boarding
    python3 phrasebook.py daily --count 5
    python3 phrasebook.py quiz --count 5
    python3 phrasebook.py export-anki --output cards.tsv
    python3 phrasebook.py audio --category bank --output-dir audio
"""

from __future__ import annotations

import argparse
import datetime
import json
import random
import shutil
import subprocess
import sys
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent / "data" / "phrases.json"


def load_phrases(path: Path = DATA_FILE) -> list[dict]:
    """Load and validate the phrase data."""
    with path.open(encoding="utf-8") as fh:
        phrases = json.load(fh)
    required = {"id", "category", "english", "cantonese", "mandarin", "note"}
    seen_ids: set[str] = set()
    for phrase in phrases:
        missing = required - phrase.keys()
        if missing:
            raise ValueError(f"Phrase {phrase.get('id', '?')} missing fields: {sorted(missing)}")
        if phrase["id"] in seen_ids:
            raise ValueError(f"Duplicate phrase id: {phrase['id']}")
        seen_ids.add(phrase["id"])
    return phrases


def categories(phrases: list[dict]) -> list[str]:
    return sorted({p["category"] for p in phrases})


def filter_category(phrases: list[dict], category: str) -> list[dict]:
    return [p for p in phrases if p["category"] == category]


def search_phrases(phrases: list[dict], keyword: str) -> list[dict]:
    needle = keyword.strip().lower()
    if not needle:
        return []
    return [
        p
        for p in phrases
        if needle in p["english"].lower()
        or needle in p["cantonese"]
        or needle in p["mandarin"]
        or needle in p["category"]
    ]


def daily_phrases(phrases: list[dict], count: int = 5, day: datetime.date | None = None) -> list[dict]:
    """Pick a stable set of phrases for a given day (same day, same set)."""
    day = day or datetime.date.today()
    rng = random.Random(day.isoformat())
    return rng.sample(phrases, k=min(count, len(phrases)))


def format_phrase(phrase: dict) -> str:
    return (
        f"[{phrase['category']}] {phrase['english']}\n"
        f"  粤语: {phrase['cantonese']}\n"
        f"  普通话: {phrase['mandarin']}\n"
        f"  提示: {phrase['note']}"
    )


def export_anki(phrases: list[dict], output: Path) -> int:
    """Export phrases as a tab-separated file Anki can import. Returns card count."""
    lines = []
    for p in phrases:
        front = f"{p['cantonese']} / {p['mandarin']} ({p['category']})"
        back = f"{p['english']}<br>{p['note']}"
        lines.append(f"{front}\t{back}\t{p['category']}")
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return len(lines)


def generate_audio(
    phrases: list[dict],
    output_dir: Path,
    voice: str = "en-US-AriaNeural",
    runner=subprocess.run,
) -> int:
    """Generate one MP3 per phrase with the optional edge-tts CLI.

    edge-tts is an optional dependency (``pip install edge-tts``); the rest
    of the tool stays dependency-free. Returns the number of files written.
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    for phrase in phrases:
        target = output_dir / f"{phrase['id']}.mp3"
        runner(
            [
                "edge-tts",
                "--voice", voice,
                "--text", phrase["english"],
                "--write-media", str(target),
            ],
            check=True,
        )
    return len(phrases)


def run_quiz(phrases: list[dict], count: int, input_fn=input, print_fn=print) -> int:
    """Simple recall quiz: show the Chinese, ask the learner to say the English.

    Returns the number of phrases the learner marked as known.
    """
    chosen = random.sample(phrases, k=min(count, len(phrases)))
    known = 0
    for i, phrase in enumerate(chosen, start=1):
        print_fn(f"\n{i}/{len(chosen)} [{phrase['category']}] {phrase['cantonese']} / {phrase['mandarin']}")
        input_fn("先自己讲一次英文，讲完按 Enter 睇答案...")
        print_fn(f"答案: {phrase['english']}")
        answer = input_fn("识唔识？(y/n) ").strip().lower()
        if answer == "y":
            known += 1
    print_fn(f"\n完成：{known}/{len(chosen)} 句识讲。唔识嗰啲听日再练。")
    return known


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Cantonese-English Daily Phrasebook")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("categories", help="List all categories")

    list_parser = sub.add_parser("list", help="List phrases, optionally by category")
    list_parser.add_argument("--category", help="Only show this category")

    search_parser = sub.add_parser("search", help="Search by English, Cantonese or Mandarin keyword")
    search_parser.add_argument("keyword")

    daily_parser = sub.add_parser("daily", help="Show today's practice set")
    daily_parser.add_argument("--count", type=int, default=5)

    quiz_parser = sub.add_parser("quiz", help="Run a recall quiz")
    quiz_parser.add_argument("--count", type=int, default=5)

    export_parser = sub.add_parser("export-anki", help="Export phrases for Anki")
    export_parser.add_argument("--output", default="cards.tsv")
    export_parser.add_argument("--category", help="Only export this category")

    audio_parser = sub.add_parser(
        "audio", help="Generate pronunciation MP3s (needs optional edge-tts)"
    )
    audio_parser.add_argument("--output-dir", default="audio")
    audio_parser.add_argument("--category", help="Only generate this category")
    audio_parser.add_argument("--voice", default="en-US-AriaNeural")

    args = parser.parse_args(argv)
    phrases = load_phrases()

    if args.command == "categories":
        for name in categories(phrases):
            print(f"{name} ({len(filter_category(phrases, name))} phrases)")
    elif args.command == "list":
        selected = filter_category(phrases, args.category) if args.category else phrases
        if not selected:
            print(f"No phrases found for category: {args.category}", file=sys.stderr)
            return 1
        for phrase in selected:
            print(format_phrase(phrase))
            print()
    elif args.command == "search":
        results = search_phrases(phrases, args.keyword)
        if not results:
            print(f"No matches for: {args.keyword}", file=sys.stderr)
            return 1
        for phrase in results:
            print(format_phrase(phrase))
            print()
    elif args.command == "daily":
        print("今日练习 (say each one out loud twice):\n")
        for phrase in daily_phrases(phrases, count=args.count):
            print(format_phrase(phrase))
            print()
    elif args.command == "quiz":
        run_quiz(phrases, count=args.count)
    elif args.command == "export-anki":
        selected = filter_category(phrases, args.category) if args.category else phrases
        count = export_anki(selected, Path(args.output))
        print(f"Exported {count} cards to {args.output}")
    elif args.command == "audio":
        if shutil.which("edge-tts") is None:
            print(
                "edge-tts not found. Install the optional dependency first: "
                "pip install edge-tts",
                file=sys.stderr,
            )
            return 1
        selected = filter_category(phrases, args.category) if args.category else phrases
        if not selected:
            print(f"No phrases found for category: {args.category}", file=sys.stderr)
            return 1
        count = generate_audio(selected, Path(args.output_dir), voice=args.voice)
        print(f"Generated {count} audio files in {args.output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

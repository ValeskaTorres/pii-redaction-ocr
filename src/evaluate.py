"""Measure redaction quality against the ground truth.

Runs OCR again on each redacted image and checks two things:
- leaks: personal data still readable (should be 0)
- preserved: commercial values still readable (should be 100%)
"""
from __future__ import annotations

import json
from pathlib import Path

import pytesseract
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def squash(text: str) -> str:
    return "".join(text.split()).lower()


def main() -> None:
    truth = json.loads((ROOT / "samples" / "ground_truth.json").read_text(encoding="utf-8"))
    leaks, personal_total, kept, commercial_total = [], 0, 0, 0
    for item in truth:
        text = squash(pytesseract.image_to_string(Image.open(ROOT / "output" / item["file"]), lang="por"))
        for value in item["personal"]:
            personal_total += 1
            # A leak = any part of the value (each word, or the digits) still readable.
            parts = value.split() if not any(c.isdigit() for c in value) else [value]
            if any(squash(p) in text for p in parts):
                leaks.append((item["file"], value))
        for value in item["commercial"]:
            commercial_total += 1
            kept += squash(value) in text
    print(f"Personal data items: {personal_total} | leaks: {len(leaks)}")
    for file, value in leaks:
        print(f"  LEAK {file}: {value}")
    print(f"Commercial values kept readable: {kept}/{commercial_total} "
          f"({kept / commercial_total:.0%})")


if __name__ == "__main__":
    main()

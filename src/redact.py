"""Find personal data in images with OCR and cover it with black boxes.

Detection rules:
- CPF: 000.000.000-00 (punctuation optional), with check-digit validation
- Phone: Brazilian landline or mobile, with or without area code
- E-mail addresses
- Names: the words after a label such as "Responsável:" or "Aluno(a):"

Originals are never modified. Output: redacted copies in output/ and an
audit file output/redaction_log.csv (file, type, text found, box).

Usage:
    python src/redact.py [input_dir] [output_dir]
"""
from __future__ import annotations

import csv
import re
import sys
import unicodedata
from pathlib import Path

import pytesseract
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
PADDING = 4

PATTERNS = {
    "cpf": re.compile(r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b"),
    "phone": re.compile(r"(\(?\d{2}\)?\s?)?9?\d{4}-?\d{4}\b"),
    "email": re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b"),
}
NAME_LABELS = re.compile(
    r"\b(responsavel|aluno\(a\)|aluno|aluna|nome|crianca|visitante|mae|pai)\s*:\s*(?P<name>.+)$",
    re.IGNORECASE,
)


def strip_accents(text: str) -> str:
    return unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()


def valid_cpf(text: str) -> bool:
    digits = [int(c) for c in text if c.isdigit()]
    if len(digits) != 11 or len(set(digits)) == 1:
        return False
    for size in (9, 10):
        total = sum(d * w for d, w in zip(digits[:size], range(size + 1, 1, -1)))
        if (total * 10 % 11) % 10 != digits[size]:
            return False
    return True


def ocr_lines(image: Image.Image) -> list[list[dict]]:
    """Group OCR words into lines, keeping each word's box."""
    data = pytesseract.image_to_data(image, lang="por", output_type=pytesseract.Output.DICT)
    lines: dict[tuple, list[dict]] = {}
    for i, word in enumerate(data["text"]):
        if not word.strip():
            continue
        key = (data["block_num"][i], data["par_num"][i], data["line_num"][i])
        lines.setdefault(key, []).append({
            "text": word, "box": (data["left"][i], data["top"][i],
                                  data["left"][i] + data["width"][i],
                                  data["top"][i] + data["height"][i]),
        })
    return list(lines.values())


def find_hits(words: list[dict]) -> list[tuple[str, str, list[dict]]]:
    """Return (type, matched text, words covered) for one OCR line."""
    text, spans, pos = "", [], 0
    for w in words:  # rebuild the line and remember where each word sits
        spans.append((pos, pos + len(w["text"])))
        text += w["text"] + " "
        pos = len(text)

    def covered(start: int, end: int) -> list[dict]:
        return [w for w, (a, b) in zip(words, spans) if a < end and b > start]

    hits = []
    for kind, pattern in PATTERNS.items():
        for m in pattern.finditer(text):
            if kind == "cpf" and not valid_cpf(m.group()):
                kind_found = "cpf_unvalidated"  # still redacted: OCR may misread a digit
            else:
                kind_found = kind
            hits.append((kind_found, m.group().strip(), covered(m.start(), m.end())))
    label = NAME_LABELS.search(strip_accents(text.strip()))
    if label:
        hits.append(("name", label.group("name"), covered(label.start("name"), label.end("name"))))
    return hits


def redact(path: Path, out_dir: Path, writer: csv.writer) -> int:
    image = Image.open(path).convert("RGB")
    draw = ImageDraw.Draw(image)
    count = 0
    for words in ocr_lines(image):
        for kind, found, covered_words in find_hits(words):
            x0 = min(w["box"][0] for w in covered_words) - PADDING
            y0 = min(w["box"][1] for w in covered_words) - PADDING
            x1 = max(w["box"][2] for w in covered_words) + PADDING
            y1 = max(w["box"][3] for w in covered_words) + PADDING
            draw.rectangle((x0, y0, x1, y1), fill="black")
            writer.writerow([path.name, kind, found, f"{x0},{y0},{x1},{y1}"])
            count += 1
    image.save(out_dir / path.name)
    return count


def main() -> None:
    in_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "samples"
    out_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "output"
    out_dir.mkdir(parents=True, exist_ok=True)
    images = sorted(p for p in in_dir.iterdir() if p.suffix.lower() in {".png", ".jpg", ".jpeg"})
    with open(out_dir / "redaction_log.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["file", "type", "text_found", "box"])
        total = sum(redact(p, out_dir, writer) for p in images)
    print(f"{total} redactions in {len(images)} images -> {out_dir}")


if __name__ == "__main__":
    main()

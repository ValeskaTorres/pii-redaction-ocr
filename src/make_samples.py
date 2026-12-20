"""Create fake "screenshots" that mix commercial data with personal data.

Every name, CPF and phone number is invented. The script also writes
samples/ground_truth.json, listing what is personal (must be redacted) and
what is commercial (must stay readable), so the redaction can be measured.

Usage:
    python src/make_samples.py [--n 12] [--seed 7]
"""
from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SAMPLES = ROOT / "samples"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

FIRST = ["Ana", "Bruno", "Carla", "Diego", "Elisa", "Fábio", "Giovana", "Heitor", "Isabela", "João"]
LAST = ["Silva", "Souza", "Oliveira", "Lima", "Costa", "Pereira", "Almeida", "Ribeiro"]


def fake_cpf(rng: random.Random) -> str:
    """Random CPF with valid check digits (format only; it belongs to no one)."""
    digits = [rng.randint(0, 9) for _ in range(9)]
    for size in (9, 10):
        total = sum(d * w for d, w in zip(digits, range(size + 1, 1, -1)))
        digits.append((total * 10 % 11) % 10)
    s = "".join(map(str, digits))
    return f"{s[:3]}.{s[3:6]}.{s[6:9]}-{s[9:]}"


def fake_phone(rng: random.Random) -> str:
    return f"({rng.randint(11, 99)}) 9{rng.randint(1000, 9999)}-{rng.randint(1000, 9999)}"


def fake_price(rng: random.Random) -> str:
    value = rng.randint(12, 80) * 100
    return f"R$ {value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def make_one(idx: int, rng: random.Random) -> dict:
    guardian = f"{rng.choice(FIRST)} {rng.choice(LAST)}"
    child = f"{rng.choice(FIRST)} {rng.choice(LAST)}"
    cpf, phone = fake_cpf(rng), fake_phone(rng)
    monthly, enrollment = fake_price(rng), fake_price(rng)
    lines = [
        ("Proposta comercial - Escola Ficticia", False),
        (f"Responsavel: {guardian}", True),
        (f"CPF: {cpf}", True),
        (f"Telefone: {phone}", True),
        (f"Aluno(a): {child}", True),
        (f"Mensalidade 2027: {monthly}", False),
        (f"Matricula: {enrollment}", False),
        ("Material didatico incluso", False),
    ]
    rng.shuffle(lines[1:5])  # personal data does not always sit in the same place
    font = ImageFont.truetype(FONT, 26)
    img = Image.new("RGB", (900, 70 + 52 * len(lines)), "white")
    draw = ImageDraw.Draw(img)
    for row, (text, _) in enumerate(lines):
        draw.text((40, 35 + row * 52), text, fill="black", font=font)
    name = f"sample_{idx:02d}.png"
    img.save(SAMPLES / name)
    return {
        "file": name,
        "personal": [guardian, child, cpf, phone],
        "commercial": [monthly, enrollment],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--n", type=int, default=12)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    rng = random.Random(args.seed)
    SAMPLES.mkdir(exist_ok=True)
    truth = [make_one(i, rng) for i in range(1, args.n + 1)]
    (SAMPLES / "ground_truth.json").write_text(json.dumps(truth, ensure_ascii=False, indent=2),
                                               encoding="utf-8")
    print(f"Wrote {len(truth)} fake screenshots to {SAMPLES}")


if __name__ == "__main__":
    main()

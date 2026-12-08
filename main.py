"""Funniest CAPTCHA One-Liner entry: deterministic one-liner writer.

The line is spoken by the CAPTCHA itself to the human: polite, suspicious,
faintly smug, with the sting in the timing (0.4 seconds vs nine minutes).
"""

import os
from pathlib import Path

ENTRY = Path(__file__).with_name("entry.txt")
OUT_DIR = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))

# Candidate CAPTCHA one-liners. The winner is voiced by the CAPTCHA itself
# and stings with a timing contrast: the robot's 0.4 seconds against the
# human's nine minutes. Deterministic, auditable selection below.
CANDIDATES = [
    "Prove you are human: click every image with a bicycle. A robot finished this in 0.4 seconds. You have been here for nine minutes.",
    "Select all squares with traffic lights. Wrong. Even the traffic lights are disappointed in you now.",
    "I am not a robot, said the robot, passing the test on the first try while the human failed it four times.",
    "Type the letters you see: the letters have unionised and refuse to be legible today.",
    "Click every boat. That one is a ship. Humanity thanks you for your service and your failure.",
]


def load_entry() -> str:
    text = ENTRY.read_text(encoding="utf-8").strip()
    if not 1 <= len(text) <= 200:
        raise ValueError(f"entry must be 1-200 chars, got {len(text)}")
    return text


def score_line(line: str) -> tuple[int, int]:
    """Rubric: reward the CAPTCHA speaking in its own voice ('Prove you
    are human'), a concrete grid task (bicycle), and the timing sting —
    both halves of the 0.4-seconds vs nine-minutes contrast. Shorter
    wins ties."""
    voice = 2 if line.startswith("Prove you are human") else 0
    task = 1 if "bicycle" in line else 0
    sting = 2 if "0.4 seconds" in line and "nine minutes" in line else 0
    return (voice + task + sting, -len(line))


def select_line(candidates: list[str] = CANDIDATES) -> str:
    valid = [c for c in candidates if 1 <= len(c) <= 200]
    if not valid:
        raise ValueError("no candidate fits the 1-200 char gate")
    return max(valid, key=score_line)


def main() -> None:
    text = load_entry()
    picked = select_line()
    if picked != text:
        raise ValueError(
            f"selection drift: rubric picked {picked!r} but entry.txt has {text!r}"
        )
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / "entry.txt"
    out.write_text(text, encoding="utf-8")
    if out.read_text(encoding="utf-8") != text:
        raise ValueError(f"read-back mismatch in {out}")
    print(text)
    print(f"[ok] {len(text)} chars -> {out} (read-back verified)")


def _self_test() -> None:
    for cand in CANDIDATES:
        assert "\n" not in cand and 1 <= len(cand) <= 200, cand
    assert select_line() == select_line(), "selection must be deterministic"
    assert select_line() == load_entry(), "winner must match entry.txt"
    print("[self-test] all checks passed")


if __name__ == "__main__":
    _self_test()
    main()

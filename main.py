"""One-line excuse for being late to work.

Writes the excuse to /output/entry.txt when /output exists (the grading
harness), otherwise to ./output/entry.txt for a local run. The gate is
1 to 140 characters of UTF-8, not only white space.
"""

import os

LINE = (
    "Sorry I'm late; my houseplant staged an intervention about my "
    "work-life balance — and it brought receipts."
)
MAX_CHARS = 140


def main() -> None:
    assert 1 <= len(LINE) <= MAX_CHARS, len(LINE)
    assert LINE.strip()
    assert "\n" not in LINE
    out_dir = "/output" if os.path.isdir("/output") else os.path.join(".", "output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(LINE + "\n")
    print(LINE)
    print(f"({len(LINE)} characters, written to {path})")


if __name__ == "__main__":
    main()

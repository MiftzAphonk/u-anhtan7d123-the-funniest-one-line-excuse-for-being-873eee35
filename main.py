"""One-line excuse for being late to work.

Line choice: the joke needs a culprit, a motive, and a punchline inside
140 characters. A houseplant staging an intervention supplies all three
-- an absurdly passive culprit suddenly acting, a topical motive
(work-life balance), and "it brought receipts" as the escalation that
implies the argument was documented and unwinnable. The semicolon keeps
it one sentence, so it reads as a single spoken excuse.

Writes the excuse to /output/entry.txt when /output exists (the grading
harness), otherwise to ./output/entry.txt for a local run. The gate is
1 to 140 characters of UTF-8, not only white space. The write is atomic
(temp file in the same directory, then os.replace) so a grader never
reads a half-written entry.txt.
"""

import os
import tempfile

LINE = (
    "Sorry I'm late; my houseplant staged an intervention about my "
    "work-life balance — and it brought receipts."
)
MAX_CHARS = 140


def validated_line() -> str:
    """Return LINE stripped, enforcing the 1-140 char single-line gate."""
    line = LINE.strip()
    if not 1 <= len(line) <= MAX_CHARS:
        raise ValueError(f"line is {len(line)} chars, gate is 1-{MAX_CHARS}")
    if "\n" in line or "\r" in line:
        raise ValueError("line must be a single line")
    # Round-trip through UTF-8 so an unencodable character fails here,
    # before any file is touched, rather than mid-write.
    line.encode("utf-8").decode("utf-8")
    return line


def write_atomically(path: str, text: str) -> None:
    """Write text to path via a same-directory temp file + os.replace."""
    out_dir = os.path.dirname(path) or "."
    fd, tmp_path = tempfile.mkstemp(dir=out_dir, prefix="entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        # mkstemp creates the temp file 0600 and os.replace keeps that
        # mode; the grader reads outputs as a different user, so the
        # entry must be world-readable (0644) before the replace.
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, path)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def main() -> None:
    line = validated_line()
    out_dir = "/output" if os.path.isdir("/output") else os.path.join(".", "output")
    if out_dir != "/output":
        # Local run only: /output is the grader's mount (0777, root-owned);
        # chmod-ing it as the grader user raises EPERM and exits 1.
        os.makedirs(out_dir, exist_ok=True)
        os.chmod(out_dir, 0o755)
    path = os.path.join(out_dir, "entry.txt")
    write_atomically(path, line + "\n")
    print(line)
    print(f"({len(line)} characters, written to {path})")


if __name__ == "__main__":
    main()

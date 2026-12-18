#!/usr/bin/env python3
"""Write the three-step burnt-rice rescue to $OUTPUT_DIR/entry.txt.

Stage 2 (final): the tournament winner after its revision pass.
"Off the heat at once; never stir or scrape, or char spreads up"
tightened to "Off the heat now; don't stir or scrape -- char
travels fast" for urgency with a little kitchen wit; step 2 gained
"shallow layers" and "don't pack it" so the spoon never digs toward
the scorch and the grains are not crushed in the bowl; step 3 now
ends "grains separate" so the texture the venting protects is named
out loud. See TOURNAMENT.md for the bracket and revision table.

The entry is fixed text: no generator, no randomness, no network.
It is validated against the 1-280 character gate (exactly three
numbered steps, one per line; the gate allows multi-line text),
then written atomically (temp file in the same directory, chmod
0644 before the replace) so a reader never sees a partial entry.
"""

import os
import tempfile
from pathlib import Path

ENTRY = (
    "1. Off the heat now; don't stir or scrape\u2014char travels fast.\n"
    "2. Spoon shallow layers of pale rice into a clean wide bowl; "
    "don't pack it, and leave crust plus a thin buffer behind.\n"
    "3. Fluff gently, vent uncovered 2 minutes to shed smoke, then "
    "cover warm, grains separate."
)
MAX_CHARS = 280


def validate(entry: str) -> None:
    if not 1 <= len(entry) <= MAX_CHARS:
        raise ValueError(f"entry must be 1-{MAX_CHARS} characters, got {len(entry)}")
    if not entry.strip():
        raise ValueError("entry must not be only white space")
    lines = entry.split("\n")
    if len(lines) != 3 or any(not line.strip() for line in lines):
        raise ValueError("entry must be exactly three non-empty lines")
    for number, line in enumerate(lines, start=1):
        if not line.startswith(f"{number}. "):
            raise ValueError(f"step {number} must start with '{number}. '")
    entry.encode("utf-8")  # the gate requires UTF-8 text


def write_atomically(target: Path, text: str) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(
        dir=target.parent, prefix=".entry-", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(tmp_name, 0o644)
        os.replace(tmp_name, target)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except FileNotFoundError:
            pass
        raise


def main() -> None:
    validate(ENTRY)
    output_dir = Path(os.environ.get("OUTPUT_DIR", "/output"))
    write_atomically(output_dir / "entry.txt", ENTRY)


if __name__ == "__main__":
    main()

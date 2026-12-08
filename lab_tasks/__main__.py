"""Command-line boundary: bounded regular-file input and sanitized errors."""
import os
import stat
import sys
from pathlib import Path

from .core import TaskValidationError, format_summary, parse_and_validate_items, summarize_items

MAX_BYTES = 1024 * 1024


def _read_input(path: Path) -> str:
    try:
        if not stat.S_ISREG(path.stat().st_mode):
            raise TaskValidationError("io_error", "input must be a regular file")
        # Nonblocking open prevents waiting on a FIFO if the path changes.
        def opener(name, flags):
            return os.open(name, flags | getattr(os, "O_NONBLOCK", 0))

        with open(path, "rb", opener=opener) as stream:
            if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                raise TaskValidationError("io_error", "input must be a regular file")
            data = stream.read(MAX_BYTES + 1)
    except (OSError, ValueError):
        raise TaskValidationError("io_error", "unable to read input file") from None
    if len(data) > MAX_BYTES:
        raise TaskValidationError("io_error", "input exceeds 1 MiB")
    try:
        return data.decode("utf-8", errors="strict")
    except UnicodeDecodeError:
        raise TaskValidationError("encoding_error", "invalid UTF-8 input") from None


def main(argv=None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1 or args[0].startswith("-") or not args[0]:
        sys.stderr.buffer.write(b"Error [usage_error]: expected exactly one file path\n")
        return 2
    try:
        text = _read_input(Path(args[0]))
        output = format_summary(summarize_items(parse_and_validate_items(text)))
    except TaskValidationError as exc:
        sys.stderr.buffer.write(f"Error [{exc.category}]: {exc}\n".encode("utf-8"))
        return 1
    sys.stdout.buffer.write(output.encode("utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())

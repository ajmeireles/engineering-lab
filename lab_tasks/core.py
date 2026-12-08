"""Pure parsing, validation, aggregation and formatting for synthetic tasks."""
import json
from typing import Iterable

STATUSES = ("todo", "in_progress", "done")
MAX_DEPTH = 64


class TaskValidationError(Exception):
    """Domain error with a fixed, safe category and message."""

    def __init__(self, category: str, message: str):
        super().__init__(message)
        self.category = category


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise TaskValidationError("json_syntax_error", "duplicate JSON object key")
        result[key] = value
    return result


def _reject_constant(_value):
    raise TaskValidationError("json_syntax_error", "invalid JSON constant")


def _check_depth(raw_text: str):
    """Bound nesting before parsing, ignoring delimiters inside JSON strings."""
    depth = 0
    quoted = False
    escaped = False
    for char in raw_text:
        if quoted:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                quoted = False
        elif char == '"':
            quoted = True
        elif char in "[{":
            depth += 1
            if depth > MAX_DEPTH:
                raise TaskValidationError("json_syntax_error", "JSON nesting exceeds 64 levels")
        elif char in "]}":
            depth -= 1


def parse_and_validate_items(raw_text: str) -> tuple[tuple[str, str], ...]:
    if raw_text.startswith("\ufeff"):
        raise TaskValidationError("encoding_error", "UTF-8 BOM is not allowed")
    _check_depth(raw_text)
    try:
        data = json.loads(raw_text, object_pairs_hook=_unique_object,
                          parse_constant=_reject_constant)
    except (ValueError, RecursionError):
        raise TaskValidationError("json_syntax_error", "invalid JSON input") from None
    if not isinstance(data, list):
        raise TaskValidationError("schema_error", "expected a JSON array")
    seen = set()
    items = []
    for item in data:
        if not isinstance(item, dict) or set(item) != {"id", "status"}:
            raise TaskValidationError("schema_error", "expected exactly id and status")
        ident, status = item["id"], item["status"]
        if (not isinstance(ident, str) or not ident or ident != ident.strip()
                or any(0xD800 <= ord(char) <= 0xDFFF for char in ident)):
            raise TaskValidationError("schema_error", "invalid task id")
        if ident in seen:
            raise TaskValidationError("schema_error", "duplicate task id")
        if not isinstance(status, str) or status not in STATUSES:
            raise TaskValidationError("schema_error", "invalid task status")
        seen.add(ident)
        items.append((ident, status))
    return tuple(items)


def summarize_items(items: Iterable[tuple[str, str]]) -> dict[str, int]:
    """Count already validated items; order does not affect the result."""
    summary = {"total": 0, "todo": 0, "in_progress": 0, "done": 0}
    for _ident, status in items:
        summary[status] += 1
        summary["total"] += 1
    return summary


def format_summary(summary: dict[str, int]) -> str:
    ordered = {key: summary[key] for key in ("total", *STATUSES)}
    return json.dumps(ordered, separators=(",", ":")) + "\n"

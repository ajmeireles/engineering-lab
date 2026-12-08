"""Offline framework structure validation; no third-party dependencies."""
from pathlib import Path
import sys

REQUIRED = {
    "AGENTS.md": ("## Authority and scope", "## Roles", "## Workflow", "## Privacy and cost", "## Quality gates", "## Evidence"),
    "CLAUDE.md": ("AGENTS.md", "HANDOVER.md"),
    "GEMINI.md": ("AGENTS.md", "HANDOVER.md"),
    ".github/copilot-instructions.md": ("AGENTS.md", "HANDOVER.md"),
    "HANDOVER.md": ("## Current baseline", "## Resume procedure", "## Known limitations"),
    "CHANGELOG.md": ("## 0.1.0", "## Previous baseline"),
    ".github/ISSUE_TEMPLATE/development.md": ("## Acceptance criteria", "## Product Owner decision"),
    ".github/ISSUE_TEMPLATE/defect.md": ("## Expected behavior", "## Actual behavior"),
    ".github/pull_request_template.md": ("## Validation evidence", "## Product Owner approval", "## Rollback"),
    ".github/workflows/lab-smoke.yml": ("Synthetic smoke check",),
    ".github/workflows/framework-validation.yml": ("Framework validation",),
}

def validate(root):
    errors = []
    for name, markers in REQUIRED.items():
        path = root / name
        if not path.is_file():
            errors.append(f"Missing file: {name}")
            continue
        try:
            content = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            errors.append(f"Unreadable file: {name}: {exc}")
            continue
        for marker in markers:
            if marker not in content:
                errors.append(f"Missing marker in {name}: {marker}")
    return errors

def main():
    root = Path(__file__).resolve().parents[1]
    errors = validate(root)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"Framework structure passed: {len(REQUIRED)} required files.")
    return 0

if __name__ == "__main__":
    sys.exit(main())

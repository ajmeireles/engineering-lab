"""Full and incremental offline handover CLI."""
import sys

from . import models as m
from .bundle import build, verify_data
from .delta import build_delta, MAX_CHAIN
from .snapshot import read_regular

USAGE = (
    "usage: python -m lab_handover build --spec SPEC --repo REPO --out NEW_DIR\n"
    "       python -m lab_handover delta --spec SPEC --repo REPO --parent PACKAGE [--parent PACKAGE ...] --out NEW_DIR\n"
    "       python -m lab_handover verify PACKAGE [--parent PACKAGE ...] [--repo REPO] [--require-git-provenance]\n"
)


def arguments(argv):
    m.need(bool(argv), "usage_error")
    cmd, rest = argv[0], list(argv[1:])
    m.need(cmd in ("build", "verify", "delta"), "usage_error")
    values = {}
    if cmd == "verify":
        m.need(bool(rest) and not rest[0].startswith("-"), "usage_error")
        values["package"] = rest.pop(0)
    required = {"--spec", "--repo", "--out"}
    allowed = (required if cmd == "build" else
               required | {"--parent"} if cmd == "delta" else
               {"--repo", "--parent", "--require-git-provenance"})
    while rest:
        key = rest.pop(0)
        m.need(key in allowed and (key == "--parent" or key not in values), "usage_error")
        if key == "--require-git-provenance":
            values[key] = True
        else:
            m.need(bool(rest) and bool(rest[0]) and not rest[0].startswith("-"), "usage_error")
            val = rest.pop(0)
            if key == "--parent":
                values.setdefault(key, []).append(val)
                m.need(len(values[key]) <= MAX_CHAIN, "limit_error")
            else:
                values[key] = val
    if cmd in ("build", "delta"):
        m.need(required <= set(values), "usage_error")
        if cmd == "delta":
            m.need(bool(values.get("--parent")), "usage_error")
    return cmd, values


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv == ["--help"]:
        sys.stdout.write(USAGE)
        return 0
    try:
        cmd, values = arguments(argv)
        parents = values.get("--parent", [])
        if cmd == "build":
            result = build(values["--spec"], values["--repo"], values["--out"])
        elif cmd == "delta":
            result = build_delta(values["--spec"], values["--repo"], values["--out"], parents)
        else:
            raw = read_regular(values["package"], m.MAX_CONTAINER)
            result = verify_data(raw, values.get("--repo"), values.get("--require-git-provenance", False),
                                 (read_regular(path, m.MAX_CONTAINER) for path in parents))
        sys.stdout.buffer.write(m.canonical(result))
        return 0
    except m.Invalid as exc:
        print(str(exc), file=sys.stderr)
        return 2 if str(exc) == "usage_error" else 1
    except (OSError, UnicodeError, ValueError, RecursionError, OverflowError):
        print("io_error", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

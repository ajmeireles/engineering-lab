"""Read bounded pinned Git objects and explicitly selected local evidence."""
import os
from pathlib import Path
import stat
import subprocess

from . import models as m


def read_regular(path, limit=m.MAX_FILE):
    path = Path(path)
    try:
        info = path.lstat()
        m.need(stat.S_ISREG(info.st_mode) and info.st_size <= limit, "io_error")
        flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
        fd = os.open(path, flags)
        with os.fdopen(fd, "rb") as stream:
            m.need(stat.S_ISREG(os.fstat(stream.fileno()).st_mode), "io_error")
            raw = stream.read(limit + 1)
        m.need(len(raw) <= limit, "limit_error")
        return raw
    except OSError:
        raise m.Invalid("io_error") from None


def text_bytes(raw):
    try:
        raw.decode("utf-8")
    except UnicodeError:
        raise m.Invalid("encoding_error") from None
    return raw


class Git:
    def __init__(self, path, repo, context):
        self.root = Path(path).resolve(strict=True)
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
                        GIT_TERMINAL_PROMPT="0", GIT_NO_REPLACE_OBJECTS="1",
                        GIT_NO_LAZY_FETCH="1", GIT_OPTIONAL_LOCKS="0",
                        GIT_LITERAL_PATHSPECS="1", GIT_ALLOW_PROTOCOL="", LC_ALL="C")
        root = self.run("rev-parse", "--show-toplevel").decode("utf-8").rstrip("\n")
        m.need(Path(root).resolve() == self.root, "provenance_error")
        origin = self.run("config", "--local", "--get", "remote.origin.url").decode("utf-8").rstrip("\n")
        url = m.repo_url(repo)
        m.need(origin in (url, url + ".git"), "provenance_error")
        self.repo, self.context = repo, context
        for commit in {context["base_commit_sha"], context["head_commit_sha"]} - {None}:
            m.need(self.run("cat-file", "-t", commit) == b"commit\n", "provenance_error")
        head = context["head_commit_sha"] or context["base_commit_sha"]
        tree = self.run("rev-parse", head + "^{tree}").decode("ascii").strip()
        m.hexstr(tree, 40)
        m.need(context["expected_tree_sha"] is not None and tree == context["expected_tree_sha"],
               "provenance_error")

    def run(self, *args):
        try:
            result = subprocess.run(
                ["git", "-c", "protocol.allow=never", "-C", str(self.root), *args],
                env=self.env, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                stdin=subprocess.DEVNULL, timeout=15, check=True, shell=False)
            m.need(len(result.stdout) <= m.MAX_FILE + m.MAX_FIELD, "limit_error")
            return result.stdout
        except (OSError, subprocess.SubprocessError):
            raise m.Invalid("provenance_error") from None

    def blob(self, origin):
        commit, source = m.git_origin(origin, self.repo, self.context)
        result = self.run("ls-tree", "-z", commit, "--", source)
        records = result.split(b"\0")
        m.need(len(records) == 2 and records[1] == b"", "provenance_error")
        header, sep, name = records[0].partition(b"\t")
        fields = header.split(b" ")
        m.need(bool(sep) and name == source.encode("utf-8") and len(fields) == 3, "provenance_error")
        mode, kind, sha = (part.decode("ascii") for part in fields)
        m.need(mode in ("100644", "100755") and kind == "blob", "provenance_error")
        m.hexstr(sha, 40)
        size = int(self.run("cat-file", "-s", sha))
        m.need(0 <= size <= m.MAX_FILE, "limit_error")
        raw = self.run("cat-file", "blob", sha)
        m.need(len(raw) == size and m.blob_sha(raw) == sha, "provenance_error")
        return text_bytes(raw), sha, mode


def collect(spec, git, spec_dir):
    payloads, entries, total = {}, [], 0
    root = Path(spec_dir).resolve(strict=True)
    for source in spec["sources"]:
        item = {key: value for key, value in source.items() if key != "local_path"}
        p = dict(item["provenance"])
        if p["source_kind"] == "git_object":
            raw, sha, mode = git.blob(p["origin_ref"])
        else:
            local = root
            for part in source["local_path"].split("/"):
                local = local / part
                m.need(not local.is_symlink(), "io_error")
            m.need(not local.resolve().is_relative_to(git.root), "io_error")
            raw, sha, mode = text_bytes(read_regular(local)), None, None
        total += len(raw)
        m.need(total <= m.MAX_TOTAL, "limit_error")
        p.update(git_blob_sha=sha, git_mode=mode)
        item.update(provenance=p, byte_length=len(raw), sha256=m.sha256(raw))
        entries.append(item)
        payloads[item["path"]] = raw
    meta = dict(spec["manifest"], payloads=sorted(entries, key=lambda x: x["path"]))
    m.manifest(meta)
    return meta, payloads

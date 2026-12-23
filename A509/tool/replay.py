"""Compare public diff replay on clean snapshot directories. Requires git."""

import argparse, json, os, shutil, subprocess, tempfile
from pathlib import Path


def content(root):
    d = {}
    for p in root.rglob("*"):
        if ".git" in p.relative_to(root).parts:
            continue
        if p.is_symlink():
            d[str(p.relative_to(root))] = ("link", os.readlink(p))
        elif p.is_file():
            d[str(p.relative_to(root))] = ("file", p.read_bytes())
    return d


def check(src, landing, patch):
    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp) / "repo"
        shutil.copytree(
            src, target, symlinks=True, ignore=shutil.ignore_patterns(".git")
        )
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env["GIT_CEILING_DIRECTORIES"] = str(Path(tmp).resolve())
        p = subprocess.run(
            ["git", "apply", "--whitespace=nowarn", "-"],
            input=patch,
            cwd=target,
            capture_output=True,
            env=env,
        )
        if p.returncode:
            return dict(
                status="rejected", reason=p.stderr.decode(errors="replace")[:500]
            )
        a = content(target)
        m = content(landing)
        delta = sorted(k for k in a.keys() | m.keys() if a.get(k) != m.get(k))
        return dict(status="different" if delta else "equal", paths=delta)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("base", "parent", "landing", "diff"):
        p.add_argument(key, type=Path)
    a = p.parse_args()
    print(
        json.dumps(
            {
                k: check(s, a.landing, a.diff.read_bytes())
                for k, s in [("B", a.base), ("H", a.parent)]
            },
            indent=2,
        )
    )

"""Offline history and test-list audit for Python SWE-rebench rows. No task code execution."""

import argparse, ast, csv, json, re, sys
from collections import defaultdict, Counter
from pathlib import Path
from functools import lru_cache
import grade21

F, P = "FAIL_TO_PASS", "PASS_TO_PASS"


def rows(data):
    path = Path(data)
    if path.is_dir():
        for f in sorted(path.glob("*.json")):
            yield from rows(f)
    elif str(path).endswith((".parquet", ".pq")):
        import duckdb

        con = duckdb.connect(config={"threads": 2})
        r = con.execute(
            "select instance_id,base_commit,repo,patch,test_patch,FAIL_TO_PASS,PASS_TO_PASS,pr_description from read_parquet(?,union_by_name=true) where language='python'",
            [str(path)],
        )
        keys = [x[0] for x in r.description]
        while batch := r.fetchmany(100):
            for x in batch:
                yield dict(zip(keys, x))
    elif path.suffix == ".jsonl":
        with path.open(encoding="utf8") as f:
            for line in f:
                if line.strip():
                    yield json.loads(line)
    else:
        obj = json.loads(path.read_text(encoding="utf8"))
        yield from (obj if isinstance(obj, list) else [obj])


def load(path):
    d = {}
    for q in rows(path):
        if q.get("language", "python") != "python":
            continue
        k = q["instance_id"].lower()
        if k in d:
            raise ValueError("Duplicate instance " + k)
        d[k] = q
    return d


def files(patch):
    return set(re.findall(r"^diff --git a/.*? b/(.*)$", patch, re.M))


def declarations(t):
    out = {}
    for f, s in re.findall(
        r"^diff --git a/\S+ b/(\S+)\n((?:(?!^diff --git ).)*)", t, re.S | re.M
    ):
        for h, n in re.findall(r"^(\+[ \t]*(?:async )?def (test\w+)\(.*)$", s, re.M):
            out[f, n] = h.strip()
    return out


def key(t):
    return t.split("::")[0], t.split("[")[0].split("::")[-1]


def screen(q, ids):
    code = {i: files(q[i]["patch"]) for i in ids}
    index = defaultdict(set)
    for i in ids:
        r = q[i]
        d = declarations(r["test_patch"])
        for t in r[F]:
            if key(t) in d:
                index[r["repo"].lower(), t, d[key(t)]].add(i)
    flags = defaultdict(dict)
    for (_, t, _), group in index.items():
        for i in group:
            js = sorted(j for j in group if code[j] and code[j] < code[i])
            if js:
                flags[i][t] = js
    return flags


def pair(old, new, exclude=()):
    ids = {
        i
        for i in old.keys() & new.keys()
        if old[i]["base_commit"] == new[i]["base_commit"]
        and old[i]["repo"].lower() not in exclude
    }
    a = screen(old, ids)
    b = screen(new, ids)
    for i in sorted(ids):
        x = a.get(i, {})
        y = b.get(i, {})
        retained = sorted(set(x) & set(new[i][F]))
        group = "current" if y else "retained" if retained else "lost" if x else "other"
        yield dict(
            task=i,
            group=group,
            old_links=x,
            new_links=y,
            retained=retained,
            removed=sorted(set(old[i][F]) - set(new[i][F])),
            added=sorted(set(new[i][F]) - set(old[i][F])),
        )


def nodeparts(t):
    return t.split("[", 1)[0].split("::")


@lru_cache(256)
def methods(root, f):
    path = (Path(root) / f).resolve()
    if not path.is_relative_to(Path(root).resolve()):
        return None
    if not path.exists():
        return {}
    try:
        mod = ast.parse(path.read_bytes())
    except (SyntaxError, ValueError, OSError):
        return None
    out = {}

    def walk(nodes, prefix):
        for n in nodes:
            if isinstance(n, ast.ClassDef):
                walk(n.body, prefix + (n.name,))
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                k = prefix + (n.name,)
                out[k] = ast.dump(n) if k not in out else "?"

    walk(mod.body, ())
    return out


def history(q, B, H, M):
    for group in (F, P):
        for t in q[group]:
            f, *ns = nodeparts(t)
            v = []
            for root in (B, H, M):
                d = methods(root, f)
                v.append("?" if d is None else d.get(tuple(ns)))
            b, h, m = v
            if "?" in v or not ns or not any(v):
                tag = "unmapped"
            elif h != m:
                tag = "changed_at_landing"
            elif b == h:
                tag = "stable"
            elif b is None:
                tag = "introduced_before"
            elif h is None:
                tag = "retired_before"
            else:
                tag = "edited_before"
            yield dict(task=q["instance_id"], kind=group, test=t, history=tag)


def norm(n):
    n = re.sub(r"\s*\[\s*\d+(?:\.\d+)?\s*(?:ms|s)\s*\]\s*$", "", n, flags=re.I)
    n = re.sub(r"\s+in\s+\d+(?:\.\d+)?\s+(?:msec|sec)\b", "", n, flags=re.I)
    return re.sub(
        r"\s*\(\s*\d+(?:\.\d+)?\s*(?:ms|s)\s*\)\s*$", "", n, flags=re.I
    ).strip()


def grade(q, txt, v):
    if (
        q.get("install_config", {}).get("log_parser", "parse_log_pytest")
        != "parse_log_pytest"
    ):
        raise ValueError("Only parse_log_pytest is supported")
    if v == "v21":
        g = grade21.grade(q, txt)
        absent = [
            n
            for k in ("fail_to_pass", "pass_to_pass")
            for n, ok in g[k].items()
            if not ok
        ]
        score = g["resolved"]
        extra = None
        count = sum(g["parsed_counts"].values())
    else:
        d = {}
        for l in txt.split("\n"):
            if l.startswith("FAILED"):
                l = l.replace(" - ", " ")
            if (
                l.startswith(("PASSED", "FAILED", "ERROR", "SKIPPED"))
                and len(l.split()) > 1
            ):
                s, n = l.split()[:2]
                d[n] = s
        d = {norm(k): z for k, z in d.items()}
        count = len(d)
        got = Counter(k for k, s in d.items() if s == "PASSED")
        req = Counter(map(norm, q[F] + q[P]))
        score = got == req
        absent = list((req - got).elements())
        extra = list((got - req).elements())
    return dict(
        score=int(score),
        observed=count,
        missing_F=sorted(x for x in absent if x in q[F] or x in set(map(norm, q[F]))),
        missing_P=sorted(x for x in absent if x in q[P] or x in set(map(norm, q[P]))),
        extra=extra,
    )


def compare(q, v, logs):
    out = {k: grade(q, t, v) for k, t in logs.items()}
    if not all(x["observed"] for x in out.values()):
        label = "no_observations"
    elif out["B"]["score"] or not out["G"]["score"]:
        label = "control_unresolved"
    elif out["P"]["score"]:
        label = "focal_passes"
    elif out["P"]["extra"]:
        label = "extra_passes"
    else:
        label = "inspect_requirements"
    return dict(task=q["instance_id"], label=label, outcomes=out)


def write(out, records):
    with Path(out).open("w", encoding="utf8", newline="") as f:
        for x in records:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="op", required=True)
    s = sub.add_parser("screen")
    s.add_argument("old")
    s.add_argument("new")
    s.add_argument("--exclude")
    for op, paths in [("history", "B H M"), ("score", "log"), ("compare", "B G P")]:
        a = sub.add_parser(op)
        a.add_argument("row")
        if op != "history":
            a.add_argument("--version", choices=["v2", "v21"], required=True)
        for path in paths.split():
            a.add_argument(path)
    p.add_argument("--out", default="audit.jsonl")
    a = p.parse_args()
    if a.op == "screen":
        exclude = (
            set(Path(a.exclude).read_text().lower().split()) if a.exclude else set()
        )
        r = list(pair(load(a.old), load(a.new), exclude))
        print(dict(Counter(x["group"] for x in r)))
    else:
        (q,) = rows(a.row)

        def text(f):
            return Path(f).read_text(encoding="utf8", errors="replace")

        if a.op == "history":
            r = history(q, a.B, a.H, a.M)
        elif a.op == "score":
            r = [grade(q, text(a.log), a.version)]
        else:
            r = [compare(q, a.version, {k: text(getattr(a, k)) for k in "BGP"})]
    write(a.out, r)


if __name__ == "__main__":
    main()

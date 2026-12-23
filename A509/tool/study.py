"""Batch contrasts, reading only task rows, recorded log paths and optional history labels."""

import json, sys, argparse
from pathlib import Path
from audit import grade, F, P, write


def analyze(q, version, arms, tags):
    # Each repetition is a pair of exit status and captured raw output.
    outcomes = {}
    for name, runs in arms.items():
        scores = [grade(q, t, version) if rc in (0, 1) else None for rc, t in runs]
        observed = all(s and s["observed"] for s in scores)

        def canonical(s):
            return {k: v for k, v in s.items() if k != "observed"}

        stable = (
            len(scores) >= 2
            and observed
            and all(canonical(s) == canonical(scores[0]) for s in scores)
        )
        outcomes[name] = dict(
            reps=len(scores), stable=bool(stable), result=scores[0] if stable else None
        )

    def get(a):
        return (outcomes.get(a, {}).get("result") or {}).get("score")

    controls = (get("B"), get("G")) == (0, 1)
    state = (
        "control_unresolved"
        if not controls
        else "unresolved"
        if get("P") is None
        else "passes"
        if get("P")
        else "inspect"
    )
    intro = [t for t in q[F] if tags.get(t) == "introduced_before"]
    alt = {**q, F: [t for t in q[F] if t not in intro]}
    checks = {}
    if controls and intro and alt[F] and get("P") == 0:
        tests = [log for rc, log in arms["P"]]

        def passes(x):
            return [grade(x, t, version)["score"] for t in tests]

        checks["minus_pre"] = passes(alt)
        checks["single_readd"] = {t: passes({**alt, F: alt[F] + [t]}) for t in intro}
        if all(checks["minus_pre"]) and all(
            not any(s) for s in checks["single_readd"].values()
        ):
            state = "list_sensitive"
            if (get("Q"), get("PQ"), get("H"), get("HP"), get("M")) == (0, 1, 0, 1, 1):
                state = "paired_evidence"
    return dict(
        task=q["instance_id"],
        version=version,
        state=state,
        outcomes=outcomes,
        pre_ids=intro,
        retired_P=[t for t in q[P] if tags.get(t) == "retired_before"],
        checks=checks,
    )


def batch(path):
    base = path.parent
    for line in path.read_text(encoding="utf8").splitlines():
        if not line.strip():
            continue
        a = json.loads(line)
        q = json.loads((base / a["row"]).read_text(encoding="utf8"))
        runs = {
            k: [
                (
                    rc,
                    (base / f).read_text(encoding="utf8", errors="replace")
                    if f
                    else "",
                )
                for rc, f in group
            ]
            for k, group in a["arms"].items()
        }
        yield analyze(q, a["version"], runs, a.get("tags", {}))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest", type=Path)
    p.add_argument("out")
    a = p.parse_args()
    write(a.out, batch(a.manifest))

# Historical test-list audit

These offline commands cover Python SWE-rebench rows with the parse_log_pytest parser. Python 3.10 or newer suffices for JSON and logs. Parquet input requires duckdb, snapshot replay requires git. None of these commands imports the subject or executes its tests. Use copies of clean snapshots, original raw logs, and rows from the appropriate release.

    python test_audit.py
    python audit.py --out pairs.jsonl screen old.jsonl new.jsonl --exclude repos.txt
    python audit.py --out history.jsonl history row.json B/ H/ M/
    python replay.py B/ H/ M/ upstream.diff
    python audit.py --out score.jsonl score row.json --version v21 run.log
    python audit.py --out quick.jsonl compare row.json --version v2 B.log G.log P.log
    python study.py manifest.jsonl findings.jsonl

## Inputs and outputs

The screen joins lowercase instance_id with identical base_commit. Supply JSONL, a directory of JSON row files or quoted Parquet patterns with the public schema. Optional exclusion file has one lowercase repository per line. In both releases, only paired rows can supply a match. Links require the same repository, exact FAIL_TO_PASS ID and added Python declaration line plus strict containment of nonempty donor patch paths. The small patch may be a backport. Group names indicate the new signal, a lost signal retaining at least one linked recovery ID, a lost signal retaining none, or other. A signal is a lead for review.

Use B for the recorded base, H for the first parent immediately before the landing, M for that landing. Keep the public PR diff separate from the benchmark patch. Replay compares file bytes and symlink targets in exported archives, ignoring .git and modes. It copies each source in a temporary directory. Account for export-subst. The history pass uses class-qualified function names and ASTs, ignoring parameter values. Labels describe when the named definition appears or changes. Inherited tests, generated cases, renames, changed fixtures, and hidden dependencies need inspection. Use the actual test text and issue to judge relevance.

Score uses exact V2 pass-list equality or the generated V2.1 Harbor grader. A raw 0 can accompany an empty log. The quick comparison reports one run and cannot distinguish all setup failures. Prefer the repeated analysis for empirical claims.

## Repeated analysis

Each manifest line is a JSON object with row, version (v2 or v21), tags (exact test ID to history label), and arms. Each arm is a list of [process exit code, log filename] pairs. Paths are relative to the manifest. Example structure follows.

    {"row":"r.json","version":"v2","tags":{"tests/x.py::test_a":"introduced_before"},"arms":{"B":[[1,"b1.log"],[1,"b2.log"]],"G":[[0,"g1.log"],[0,"g2.log"]],"P":[[1,"p1.log"],[1,"p2.log"]]}}

B is unpatched, G uses the release reference, P uses the originating PR's production edit on B. Optional Q carries earlier source changes alone, PQ both. H, HP and M use the parent, parent plus the focal edit, and landing, respectively. Supply a consistent test overlay and environment. Additional named arms are graded separately. Study accepts exit 0 or 1 with parsed events and at least two repetitions with identical grading outcomes and unmet/extra IDs. Check full logs for partial execution or environment faults. Introduced-before F IDs are withheld together on the same P logs and reintroduced individually. The paired_evidence label additionally requires Q/H to score 0 and PQ/HP/M to score 1. This records a pattern. Inspect whether Q repairs the specific failures and whether tests belong to the stated task. The counterfactual is conditional on frozen logs. It changes no official results.

V2.1 grade21.py was rendered without editing by lib.harbor_tasks.task_files.grader_source('parse_log_pytest') from https://github.com/SWE-rebench/SWE-rebench-V2/tree/c24af324a648fe21673b253f628e42b5d596040f . See LICENSE-SWE-rebench. V2 uses the Python parser and timing-normalization semantics of the archived evaluator. Run bash verify-events.sh from the archive root for the V2 cross-check.

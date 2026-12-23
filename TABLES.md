# Reading the tables

* summary.csv pairs task and version (old = V2, new = V2.1). B is the published base, G the reference on B, P the focal production edit on B, Q earlier changes alone, PQ both. H is the integration parent, HP the parent with the focal edit, M the landing. A question mark marks an unresolved decision. A blank cell has no recorded value.
* ledger.csv records 440 runs including diagnostic runs. Keep task, version, arm and rep together. Inspect rc and valid before interpreting score. missing_F and missing_P separate recovery and preservation failures. extra lists unexpected IDs.
* decisive.csv and migration.csv track individual requirements by task and full test identity. selectors.csv compares review rules. Preserve parameter suffixes in joins.
* projection.csv contains 140 rescoring observations. original is the original grade, list_only changes the expected list, symmetric also filters observed IDs. Repeats are paired checks on the same task.
* branch.csv and issue.csv record interventions and probes. For the six-library comparisons start with study.json and recount.py. releases.py reconstructs the release contrasts. checks.py writes the selection table.
* screen-0.jsonl.gz and screen-1.jsonl.gz contain arrays of task ID, repository, base, reference paths, recovery IDs and aligned added declaration lines or null. paired.jsonl.gz supports checking the matched records. screen.py checks 7,243 and 11,925 Python tasks, 3,990 same-base pairs and 3,873 after exclusions.

# Verification record

| Evidence | Expected check |
| --- | --- |
| A509/ledger.py --stored | 440 selected run records, including invalid trials. Compare ledger, decisive and summary with data/. |
| A509/independent.py | 210 valid V2 executions agree with the archived scoring statements. Compare counterfactual.csv. |
| A510/project.py | Compare 140 projections with projection.csv and check eight statement event files against the archived grader. |
| A511/baselines.py and advice.py | Compare selectors, protection, fields and advice after input verification. |
| screen.py | 7,243 and 11,925 Python tasks, 3,990 same-base pairs and 3,873 after exclusions. |
| reproduce.sh | Five event-derived tables, seven unit tests, exact results.txt match and 11 rebuilt PDFs. |
| cloudpickle.sh | Compare 16 user probe records and eight interventions byte for byte. |

All 78 upstream files were checked against their hashes. The table recomputation used matching cached bytes. Live execution used saved interpreter files and dependencies on Linux. The plotting check verifies generation and file presence. Rendering may depend on local fonts. The full Parquet rebuild is optional.

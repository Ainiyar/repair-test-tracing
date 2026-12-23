# When a Repair Is Graded on Earlier Fixes

**Tracing Individual Test Requirements in Software Repair Benchmarks**

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25548443.svg)](https://doi.org/10.5281/zenodo.25548443)

Two cloudpickle patches each passed 44 of the same 45 tests. Each passed the test the other failed. Both earned zero credit. One restored an exception. The other let a class travel between Python interpreters. By the time the exception fix arrived, the receiving branch already knew how to transfer the class.

![The cloudpickle example, with each edit run separately and together](opening.svg)

[Download version 1.0.0](https://github.com/Ainiyar/repair-test-tracing/releases/tag/v1.0.0) | [Verification record](VERIFICATION.md) | [Data and code licenses](LICENSE.md)

## See the two failures

Run `python3 example.py` from the repository root with Python 3.10. The example reads the recorded observations and prints the test each edit missed. Follow [the worked example](EXAMPLE.md) to see what happens if a curator drops the test that guards class transfer.

## Choose a reproduction path

Start each path from a fresh copy. The scripts write results beside their inputs. The archive uses Linux paths, Bash, GNU coreutils and Python 3.10. Some CSV files use CRLF. Preserve original bytes when extracting.

| Question | Command | Evidence |
| --- | --- | --- |
| Can I recompute the grades offline? | `bash verify-events.sh` | Rebuild five tables from test events and history tags. Python standard library only. |
| Can I reproduce the paper's analysis and figures? | `bash reproduce.sh` | Verify hashes, replay grades, run seven tests, check the numerical report and draw 11 figures. Requires Matplotlib and DejaVu Sans. |
| Can I check how the authors selected tests? | `bash verify-inputs.sh` | Fetch and verify 68 historical modules and ten patch files. Recompute four more tables. Requires internet access. |
| Can I run the cloudpickle intervention? | [LIVE.md](LIVE.md) | Execute the user probe and statement interventions in a separate environment. |

The recorded plotting environment used Python 3.10.12, NumPy 1.21.5 and Matplotlib 3.5.1. For a new Python 3.10 environment, install the direct dependencies with `python3 -m pip install -r requirements.txt`. The offline checks use local inputs only.

## Follow the evidence

* **Across releases.** [summary.csv](data/summary.csv) records 13 tasks selected for signs of test reuse. Ten supported paired comparisons. Five edits gained full credit on unchanged starting code. [selectors.csv](data/selectors.csv) lets readers compare parent runs with three-snapshot tracing.
* **Across six libraries.** [recount.py](recount.py) works from the observations in [study.json](study.json). Six additional links between tests and repairs lowered three grades while the same seven repairs qualified in the complete comparisons.
* **Archived submissions.** [advice.csv](data/advice.csv) separates changes to installation guidance from executable test outcomes for pytest #5559.
* **Reuse the method.** The [offline tool](A509/tool/README.md) accepts new tasks and logs. See [TABLES.md](TABLES.md) for record keys, [schema.csv](schema.csv) for the 36 analysis tables and [SOURCES.md](SOURCES.md) for versions and transformations.

The event files preserve scoring inputs. The original terminal transcripts and most project runtimes stay outside the archive. Full live execution here covers cloudpickle #153. Other analyses start from archived inputs and observations.

## Citation and corrections

[Ainiyaer Xilali](https://orcid.org/0009-0006-7780-1019) and [Yutian Chen](https://orcid.org/0009-0003-6180-0378), Fudan University. [Citation metadata](CITATION.cff) and [licenses](LICENSE.md).

Xilali, A., & Chen, Y. (2026). *Replication package for When a Repair Is Graded on Earlier Fixes: Tracing Individual Test Requirements in Software Repair Benchmarks* (Version 1.0.0) [Software]. Zenodo. https://doi.org/10.5281/zenodo.25548443

Cite the exact archive version you use and the upstream datasets identified in SOURCES.md. For a discrepancy, include the relevant task ID, file hash, command and software versions. Remove personal information and credentials from any logs you share.

[Rights and attribution](RIGHTS.md) | [Verification](VERIFICATION.md)

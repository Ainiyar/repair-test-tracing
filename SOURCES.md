# Upstream sources and changes

The release indexes and derived comparisons use the following datasets. The dataset cards identify CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). We selected Python records, extracted paths, test identities and declaration lines, matched releases by task and base, and computed comparisons. Repository content retains its own terms.

* nebius, SWE-rebench-V2, https://huggingface.co/datasets/nebius/SWE-rebench-V2/tree/d7608f017a29ab256400ad4b73d5248d97204966
* ibragim-bad, SWE-rebench-V2.1, https://huggingface.co/datasets/ibragim-bad/SWE-rebench-V2.1/tree/26c0145ded93168b0d5d095420155901ad2d5a2f

Optional full re-indexing in a separate working copy requires DuckDB. Save the first dataset's data/train-00000-of-00001.parquet as v2.parquet and all six training shards from the second under v21/. Run python3 rebuild-index.py v2.parquet 'v21/*.parquet'.

The V2.1 grader in A509/tool/grade21.py comes from SWE-rebench at https://github.com/SWE-rebench/SWE-rebench-V2/tree/c24af324a648fe21673b253f628e42b5d596040f . See A509/tool/LICENSE-SWE-rebench and A509/tool/README.md. The MIT notice applies to the upstream component. See LICENSE.md for original contributions.
Email-like substrings in the three compressed JSONL indexes were replaced with stable tokens to preserve equality across records. Run python3 screen.py after rebuilding the filtered indexes. Use raw inputs only in a private working copy.

## Recorded events and comparisons

The task records preserve test lists and base IDs. The older cloudpickle #153 row also keeps live execution inputs. Problem statements and interfaces use comparison digests. The questions were trimmed and CRLF normalized to LF. Values were serialized as JSON with sorted keys before hashing. A511/baselines.py compares these digests. Original text remains in the cited release versions.

For aiohttp #8566, refold and refnew hold the selected replacement trials. The event files omit stack traces, machine details and failure messages. V2 retains the status and ID tokens consumed by the original parser. V2.1 uses the release parser, keeping the ID before the status when spaces occur inside the ID. Scores are recomputed from these events. Omitted transcript text cannot be reparsed here.

A511/inputs.csv records the historical module or archived submission and expected SHA-256. See https://github.com/SWE-bench/experiments/tree/main/evaluation/test and https://huggingface.co/datasets/princeton-nlp/SWE-bench . The optional source checks read historical modules with the Python AST parser and examine submission diffs as text.

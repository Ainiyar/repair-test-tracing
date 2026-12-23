# Replay cloudpickle #153

Use a fresh, disposable Linux x86-64 environment with Git, Bash, GNU timeout, Python 3.10, bubblewrap and permitted user namespaces. Only this optional path runs historical project code. Review A509/box.sh before execution. The runner uses an isolated network namespace and a writable temporary case directory.

The recorded interpreter was the Linux CPython 3.7.16 build python-3.7.16-h7a1cb2a_0.tar.bz2 from https://repo.anaconda.com/pkgs/main/linux-64/ . Its SHA-256 is e151c370b49bc7b8970ada28d3094bab8c4b0be0a8a0771e6de19f414bd258a6. Use an authorized copy under the provider's terms. Extract it into A509/py37 so that A509/py37/bin/python3.7 exists. From the root, install the recorded Python packages in a separate directory.

    python3 -m pip install --target A509/cp37 --python-version 3.7 --only-binary=:all: --no-deps -r cloudpickle-requirements.txt
    bash cloudpickle.sh

The command runs 16 user probes and eight statement interventions. It checks both CSV outputs against data/issue.csv and data/branch.csv. It replaces the compact branch events in the working copy with fresh logs. Keep the archive unchanged. The authors verified this path using their saved interpreter and packages with an empty A509/more directory. Package downloads and user namespace availability depend on the host.

import unittest, tempfile
from audit import *
from study import analyze

n = "tests/f.py::test_first"
m = "tests/f.py::test_second"
q = {
    "instance_id": "r-1",
    "repo": "r",
    "base_commit": "ab",
    "patch": "diff --git a/a b/a\ndiff --git a/b b/b\n",
    "test_patch": "diff --git a/tests/f.py b/tests/f.py\n+def test_first():\n",
    "FAIL_TO_PASS": [n, m],
    "PASS_TO_PASS": [],
}


def log(*ids):
    return "".join("PASSED " + x + "\n" for x in ids)


class Checks(unittest.TestCase):
    def test_repeat(self):
        self.assertEqual(
            grade(q, log(m) + "FAILED " + n + "\n" + log(n), "v21")["score"], 0
        )

    def test_extra(self):
        self.assertEqual(
            [grade(q, log(n, m, "extra"), v)["score"] for v in ("v2", "v21")], [0, 1]
        )

    def test_pool(self):
        qq = {**q, "instance_id": "r-2", "patch": "diff --git a/a b/a\n"}
        a = {"r-1": q, "r-2": qq}
        self.assertEqual(list(pair(a, a))[0]["group"], "current")
        self.assertEqual(list(pair(a, {"r-1": q}))[0]["group"], "other")

    def test_tags(self):
        with tempfile.TemporaryDirectory() as td:
            roots = [Path(td) / i for i in "BHM"]
            for r in roots:
                (r / "tests").mkdir(parents=True)
                (r / "tests/f.py").write_text(
                    "def test_" + ("second" if r == roots[0] else "first") + "(): pass"
                )
            self.assertEqual(
                [z["history"] for z in history(q, *roots)],
                ["introduced_before", "retired_before"],
            )

    def test_matrix(self):
        a = {
            "B": [(1, "FAILED " + n)] * 2,
            "G": [(0, log(n, m))] * 2,
            "P": [(1, log(m))] * 2,
        }

        def state():
            return analyze(q, "v2", a, {n: "introduced_before"})["state"]

        self.assertEqual(state(), "list_sensitive")
        a["P"][1] = (2, "")
        self.assertEqual(state(), "unresolved")
        a["G"] = []
        self.assertEqual(state(), "control_unresolved")


if __name__ == "__main__":
    unittest.main()

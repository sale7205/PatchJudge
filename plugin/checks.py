import tempfile, difflib
from pathlib import Path
from engine import main, rank_candidates

SAMPLE = {"candidates": {"A": {"edge": "failed"}, "B": {"edge": "passed"}}}


def benchmark():
    with tempfile.TemporaryDirectory() as t:
        d = Path(t)
        p = d / "project"
        p.mkdir()
        base = "def clamp(n):\n    return n\n"
        (p / "logic.py").write_text(base)
        (p / "test_logic.py").write_text(
            'from logic import clamp\nimport pytest\n@pytest.mark.parametrize("n",[-1,0,2,10,11])\ndef test_clamp(n): assert clamp(n)==min(10,max(0,n))\n'
        )
        files = []
        for name, value in [
            ("floor", "max(0,n)"),
            ("ceiling", "min(10,n)"),
            ("both", "min(10,max(0,n))"),
        ]:
            file = d / (name + ".patch")
            file.write_text(
                "".join(
                    difflib.unified_diff(
                        base.splitlines(True),
                        base.replace("return n", "return " + value).splitlines(True),
                        "a/logic.py",
                        "b/logic.py",
                    )
                )
            )
            files.append(str(file))
        r = main(["--trusted", str(p), *files])
        assert r["winner"] == files[2] and list(r["passed"].values()) == [4, 4, 5]
        assert len(r["disagreements"]) == 2 and (p / "logic.py").read_text() == base
        return dict(
            candidates=3,
            tests_per_candidate=5,
            passed={Path(k).stem: v for k, v in r["passed"].items()},
            winner="both",
            disagreements=list(r["disagreements"]),
        )


def test_ties():
    assert not rank_candidates({"a": {"t": "passed"}, "b": {"t": "passed"}})["winner"]


def test_missing():
    assert (
        rank_candidates({"a": {"t": "passed"}, "b": {"u": "passed"}})["winner"] is None
    )

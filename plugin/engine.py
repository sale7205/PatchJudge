"""Run the same pytest suite against multiple unified diffs."""

import tempfile, subprocess, sys, shutil
from pathlib import Path
import xml.etree.ElementTree as ET


def rank_candidates(candidates: dict[str, dict[str, str]]) -> dict[str, object]:
    """Compare candidate IDs mapped to test IDs and passed, failed, skipped or error outcomes."""
    if len(candidates) < 2 or not all(candidates.values()):
        raise ValueError("Provide at least two nonempty results")
    cases = sorted(set().union(*candidates.values()))
    scores = {}
    for name, result in candidates.items():
        if set(result.values()) - {"passed", "failed", "skipped", "error"}:
            raise ValueError("Unknown outcome")
        scores[name] = sum(v == "passed" for v in result.values())
    winners = [k for k, v in scores.items() if v == len(cases)]
    return dict(
        passed=scores,
        total=len(cases),
        clean=winners,
        winner=winners[0] if len(winners) == 1 else None,
        disagreements={
            c: {n: r.get(c, "missing") for n, r in candidates.items()}
            for c in cases
            if len({r.get(c) for r in candidates.values()}) > 1
        },
    )


def main(args):
    if len(args) < 4 or args[0] != "--trusted":
        raise ValueError("--trusted PROJECT PATCH1 PATCH2 [...]")
    results = {}
    for patch in args[2:]:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "copy"
            shutil.copytree(
                args[1],
                root,
                ignore=shutil.ignore_patterns(
                    ".venv", ".git", "__pycache__", ".pytest_cache"
                ),
            )
            subprocess.run(
                ["git", "apply", "--whitespace=nowarn", str(Path(patch).resolve())],
                cwd=root,
                check=True,
                timeout=20,
            )
            xml = Path(tmp) / "results.xml"
            run = subprocess.run(
                [sys.executable, "-m", "pytest", "-q", "--junitxml", str(xml)],
                cwd=root,
                capture_output=True,
                text=True,
                timeout=120,
            )
            if run.returncode not in (0, 1):
                raise ValueError(run.stdout[-1000:] + run.stderr[-500:])
            tests = {}
            for case in ET.parse(xml).iter("testcase"):
                key = case.get("classname", "") + "::" + case.get("name", "")
                if key in tests:
                    raise ValueError("Ambiguous test identity")
                tests[key] = next(
                    (
                        status
                        for tag, status in [
                            ("error", "error"),
                            ("failure", "failed"),
                            ("skipped", "skipped"),
                        ]
                        if case.find(tag) is not None
                    ),
                    "passed",
                )
            results[patch] = tests
    return dict(rank_candidates(results), outcomes=results)


TOOLS = [rank_candidates]

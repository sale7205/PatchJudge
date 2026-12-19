# PatchJudge

**Compare Python patches against the same regression suite.**

[Quickstart](#quickstart) · [Measured results](benchmark.json) · [Skill](plugin/skills/patch-judge/SKILL.md) · [Source](plugin/engine.py) · [MIT](LICENSE)

## Quickstart

From this folder on macOS or Linux, run the bundled example.

```sh
./run benchmark
```

Three actual patches ran against five boundary tests each. The two partial fixes passed four cases each. Only the two-sided clamp passed all five. The [fixture](plugin/checks.py) uses synthetic inputs. These checks exercise deterministic logic. They do not measure live model quality.

## Use your own data

```sh
./run --trusted ./project first.patch second.patch
```

Requires Git and a pytest-compatible project. Each diff runs in a temporary copy with a 120-second pytest timeout. Copies are not security sandboxes. Use trusted code only. The test environment must contain all project dependencies. A patch can change tests, so review diffs first.

## Codex skill and MCP server

```sh
codex plugin marketplace add "$PWD"
codex plugin add patch-judge@patch-judge-tools
```

Start a new session and ask the agent to use `$patch-judge`. For another MCP client use the absolute path to `run` as the command and `["serve"]` as arguments. The MCP interface accepts structured data. File handling and local execution belong to the CLI. Your host model supplies the reasoning.

Use rank_candidates with candidate names mapped to test IDs and their passed, failed, skipped or error outcomes.

Read the issue and propose an edge test that fails before the fix. Check that all patches leave the tests and harness intact. Run only authorized, trusted candidates. Compare disagreements using the test IDs. Report ties and missing coverage explicitly. A single clean candidate still needs review against the issue.

## Development

Use Python 3 with venv and pip or an existing uv installation. On first launch the script installs uv locally if needed. uv resolves a compatible Python runtime and installs the locked packages. Initial setup needs network access. No model key is required for the CLI.

```sh
./run test
./run benchmark
```

The tests exercise the benchmark, edge cases and a real client connected to the server over stdio. CI runs the suite on Linux and compares benchmark output with the committed report.

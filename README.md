![PatchJudge — Compare patches with pytest](docs/banner.svg)

[![Checks](https://github.com/sale7205/PatchJudge/actions/workflows/test.yml/badge.svg)](https://github.com/sale7205/PatchJudge/actions/workflows/test.yml)
![Python](https://img.shields.io/badge/Python-3.12--3.14-376998)
[![MCP](https://img.shields.io/badge/MCP-stdio-246b64)](#codex-and-mcp)
[![MIT](https://img.shields.io/badge/license-MIT-56647a)](LICENSE)

Run competing Python diffs in fresh working copies. PatchJudge compares outcomes by test ID and names a winner only when exactly one candidate passes every observed case.

[Quickstart](#quickstart) · [Benchmark](#benchmark) · [CLI](#cli) · [Codex and MCP](#codex-and-mcp) · [Source](plugin/engine.py)

## Quickstart

Run the self-contained example on macOS or Linux with Git and either uv or Python 3 with pip and venv.

```sh
git clone https://github.com/sale7205/PatchJudge.git
cd PatchJudge
./run benchmark
```

The first run downloads locked dependencies and sets up a local environment. The launcher installs uv locally if needed. The CLI works without a model or API key.

## Benchmark

### Which patch handles both boundaries?

The fixture asks three patches to keep a number between 0 and 10. All three pass the middle cases. Two inputs separate them.

| Candidate | Input −1 | Input 11 | Tests passed |
| --- | --- | --- | ---: |
| Lower bound only | Pass | Fail | 4/5 |
| Upper bound only | Fail | Pass | 4/5 |
| Both bounds | Pass | Pass | **5/5** |

A tie returns a null winner. Missing and skipped tests cannot count as passes. Review the patches for changes to the tests before relying on the result.

[Raw JSON](benchmark.json) · [Reproduce the fixture](plugin/checks.py)

The benchmark uses synthetic inputs to test deterministic behavior. It does not measure model accuracy.

## CLI

```sh
./run --trusted ./project first.patch second.patch
```

Requires Git and a pytest-compatible project. Each diff runs in a temporary copy with a 120-second pytest timeout. Copies are not security sandboxes. Use trusted code only. The test environment must contain all project dependencies. A patch can change tests, so review diffs first.

## Codex and MCP

From the repository root, install the [Codex skill](plugin/skills/patch-judge/SKILL.md) and its local MCP server together.

```sh
codex plugin marketplace add "$PWD"
codex plugin add patch-judge@patch-judge-tools
```

In a new session, try this prompt.

> Use `$patch-judge` to compare two trusted patches against the issue, identify the tests on which they disagree and propose a missing edge case.

Use `rank_candidates` with candidate names mapped to test IDs and their passed, failed, skipped or error outcomes.

Other MCP clients can start the server over stdio with this configuration. Replace the path with the absolute location of your checkout.

```json
{
  "mcpServers": {
    "patch-judge": {
      "command": "/absolute/path/to/PatchJudge/run",
      "args": [
        "serve"
      ]
    }
  }
}
```

The MCP tools process structured inputs. Use the CLI for local files and the host model for interpretation.

## Development

```sh
./run test
./run benchmark > result.json
diff -u benchmark.json result.json
```

The [test suite](plugin/test_plugin.py) connects a real MCP client over stdio. [CI](.github/workflows/test.yml) also checks that the generated results match the committed benchmark on Linux.

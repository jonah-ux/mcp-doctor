# MCP Doctor

![MCP server contract linter workflow](docs/header.svg)

**Check tools, resources, prompts, schemas, and safety metadata before an agent sees them.**

[![CI](https://github.com/jonah-ux/mcp-doctor/actions/workflows/ci.yml/badge.svg)](https://github.com/jonah-ux/mcp-doctor/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.11%2B-3776ab)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-22c55e)](LICENSE)

MCP Doctor is a small, offline-friendly CLI for catching missing names, descriptions,
input schemas, resource URIs, and undefined required fields in an MCP server manifest
(for example, a saved `tools/list` result). It emits stable diagnostic codes
for humans and machine callers, so a CI job or coding agent can act on the same result.

## Try it in 30 seconds

```bash
git clone https://github.com/jonah-ux/mcp-doctor.git
cd mcp-doctor
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install .
mcp-doctor check examples/valid-server.json
```

```text
MCP Doctor 0.3.0
ok contract passed (1 tools, 1 resources, 1 prompts)
```

Try the failing fixture to see actionable diagnostics:

```bash
mcp-doctor check examples/invalid-server.json
mcp-doctor check examples/valid-server.json --json
mcp-doctor check examples/valid-server.json --baseline examples/valid-server.json --json
```

The JSON schema is intentionally tiny and stable:

```json
{"schema":"mcp-doctor/v1","ok":true,"findings":[],"counts":{"tools":1,"resources":1,"prompts":1},"fingerprint":"...","baseline":null}
```

## Agent-friendly usage

Pass `-` to read a manifest from stdin. Use `--strict` to turn warnings into CI failures.
`timeout` is not part of the MCP Tool object (clients own timeouts), so a missing timeout is
only reported when you opt in with `--require-timeout` for your own manifest extension. Exit codes are `0` for a clean or warning-only report,
`1` for contract findings, and `2` for unreadable or malformed input.

JSON tokens `NaN` and `Infinity` are rejected as malformed input (`MCP000`, exit `2`).
A parsed timeout must be finite and greater than zero. Positive numeric overflow such as
`1e999` produces `MCP009`; zero or negative values produce `MCP007` (exit `1`).

```bash
cat server.json | mcp-doctor check - --strict --json
```

Use `--baseline=PATH` to compare a manifest with a saved contract fingerprint.
The report exposes only stable entry names and SHA-256 digests, plus added,
removed, and changed entries. Drift is a warning by default; add
`--fail-on-drift` to make it fail CI with exit code `1`.

### Review a contract change

The synthetic ticket example shows an added tool, a removed tool, and a changed
input schema. Run the comparison from the repository root after installing the CLI.

```bash
mcp-doctor check examples/ticket-server-changed.json \
  --baseline examples/ticket-server-baseline.json --json
```

The report identifies `tools:list_labels` as added, `tools:summarize_ticket` as
removed, and `tools:search_tickets` as changed. It includes entry digests and
reports `MCP010` as a warning. Add `--fail-on-drift` to return exit code 1 in CI.
An invalid baseline returns `MCP008` and exit code 2.

## See it work

The demo shows both sides of the contract: a clean manifest passes, while a missing description and a resource without a URI fail with stable diagnostic codes.

```text
MCP Doctor 0.3.0
ok contract passed (1 tools, 1 resources, 1 prompts)

x MCP002 search: tool needs a non-empty description
x MCP011 resources[0]: resource needs a non-empty uri
```

## Open the contract walkthrough

The [MCP contract walkthrough](docs/walkthrough.html) is a standalone, dependency-free inspection
desk for a valid manifest, missing descriptions, missing resource URIs, and baseline drift. Its buttons
show a synthetic browser model only; the command panel is the reproducible path against the real
CLI. No server is contacted and no provider behavior is implied.

## Related tools

Use [Agent Policy](https://github.com/jonah-ux/agent-policy) for capability decisions, [Agent Eval Kit](https://github.com/jonah-ux/agent-eval-kit) for repeatable command fixtures, and [Agent Proof](https://github.com/jonah-ux/agent-proof) to retain the diagnostic result.

## Development

```bash
python3 -m unittest discover -s tests
python3 -m build --sdist --wheel
python demos/demo.py
```

Read the [release guide](docs/releasing.md) before publishing. The project does not claim
permissions, isolation, verification, or provider behavior beyond the fields it can prove.

## Public surface audit

Run the owner-native supply-chain and privacy audit from a clean checkout:

```bash
python3 scripts/audit_public_surface.py --json
```

The static receipt checks dependency and license declarations, release-workflow provenance markers,
and high-signal secret patterns across tracked text files. Pass a built `dist/` directory with
`--dist-dir dist` to compare wheel and sdist bytes with `SHA256SUMS`. Missing artifacts remain
`unavailable`; a passing audit does not claim security, deployment, adoption, or production
readiness.

MIT licensed. Contributions and sanitized bug reports are welcome.

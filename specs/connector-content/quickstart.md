# CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT — Quickstart

Governing spec: [spec.md](spec.md).

## Scenario: the served surface covers the Vaultwarden universe

Rows: `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R006` to
`CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R006.2`.

```bash
pytest tests/test_runtime_coverage.py tests/test_surface_contracts.py
```

Expected: every test passes (planned: the verification and
regenerating changes add the tests; the scenarios are red until
then). Every operation of the pinned universe fixture is reachable
through exactly one served tool, every served binding's `(verb,
path)` pair matches the pinned routes, and the tests list any
uncovered operation or mismatch.

# CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R001` | `tests/test_default_content_surfaces.py::test_default_content_surfaces` (planned) | `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt. |
| T-003 | `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R003` | `tests/test_crypto_vectors.py::test_default_rsa_wrap_is_type_three`; `tests/test_crypto_vectors.py::test_explicit_type_four_wrap_roundtrips` | A default wrap carries type 3 and round-trips; an explicit type-4 request yields a SHA-1 wrap that round-trips; the file's type-0 refusal and type-2 MAC tests keep passing. |
| T-004 | `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R004` | `tests/test_kdf_floor.py::test_pbkdf2_floor_policy` | A below-floor PBKDF2 count is refused with `CryptoError`; an at-or-above-floor count derives the master key. |
| T-005 | `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R008` | `tests/test_agent_rows.py` | The prompt `vaultwarden-mcp-account-owner` has exactly one row and the row names only tools the prompt holds. |
| T-006 | `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R009` | `tests/test_agent_rows.py` | The prompt `vaultwarden-mcp-operator` has exactly one row and the row names only tools the prompt holds. |
| T-007 | `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R010` | `tests/test_agent_rows.py` | The prompt `vaultwarden-mcp-organization-administrator` has exactly one row and the row names only tools the prompt holds. |
| T-008 | `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R011` | `tests/test_agent_rows.py` | The prompt `vaultwarden-mcp-server-administrator` has exactly one row and the row names only tools the prompt holds. |
| T-009 | `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R012` | `tests/test_agent_rows.py` | The prompt `vaultwarden-mcp-vault-curator` has exactly one row and the row names only tools the prompt holds. |
| T-010 | `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R013` | `tests/test_connector_declaration.py::test_the_declaration_names_only_what_the_connector_serves` | Test: every named tool and parameter is served. |

## Negative and boundary cases

Each proving test above includes the refusal or error case that its row names. A vendor outage or an unauthorised call must return the SDK typed error.

## Quality and release proof

Run `uv run pytest tests` and `pre-commit run --all-files` from the repository root. A planned test is added by the code change that lands the row.

## Adoption of scion-sdk 0.10.0 (`CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R002`)

| Requirement | Test | Observation |
|---|---|---|
| `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R002` | `tests/test_scion_sdk_0_10_imports.py::test_every_scion_sdk_import_resolves_on_the_pinned_release` | Every `scion_sdk` import resolves on the pinned release; a removed path fails the test. |

## Row test entries

- `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R005`: `tests/test_scion_sdk_served.py::test_the_installed_scion_sdk_satisfies_every_declared_requirement` — reads every scion-sdk requirement from pyproject.toml, asserts the installed scion-sdk satisfies each, and drives the SDK RefusalError the served refusals ride on.
- `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R006.1`: `tests/test_runtime_coverage.py::test_vaultwarden_universe_is_covered` (planned; the change adds the test): every operation of the pinned universe fixture maps to exactly one served tool, and the test fails while listing any uncovered operation.
- `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R006.2`: `tests/test_surface_contracts.py::test_method_mismatches_are_reconciled` (planned; the change adds the test): every served binding's `(verb, path)` pair matches the pinned Vaultwarden routes for its operation, and a second generation pass is byte-identical to the committed surface.
- `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R007`: `tests/test_surface_aggregator.py::test_the_served_surface_is_byte_identical` (planned): the served surface reads byte-identical through the declaration module alone and through the aggregator's reachable modules.
- `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R013`: `tests/test_tool_effects.py::test_every_served_tool_states_read_only_destructive_or_an_effect` — builds the real server and asserts every tool states its effect.


## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R005` | n/a: the row reads a manifest and the installed distribution, it takes no input | n/a: the dependency set is fixed by pyproject.toml | n/a: resolution is single-threaded at build time | n/a: an unsatisfied requirement fails the bound test whole | n/a: reading them is a pure read | n/a: no I/O beyond the local files | n/a: the row holds no credential | `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R005` (the bound test fails when the installed scion-sdk leaves a declared range) |
| `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R006.1` | n/a: the test validates the pinned universe fixture before it maps anything | n/a: the test input is the pinned universe fixture; a missing fixture refuses the verification before any claim is made | n/a: the verification is a single test pass over a static registry; no runtime state | `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R006.1` (a partially mapped surface fails the test; coverage is all-or-nothing) | `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R006.1` (the mapping is deterministic: same fixture and registry, same result) | n/a: no runtime limit; the fixture is bounded by the pinned universe | n/a: the tool surface is the boundary; the verification reads the registry, not the server | `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R006.1` (a new upstream version re-extracts the fixture and re-proves the row) |
| `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R006.2` | n/a: the generation validates the pinned routes before any surface change | n/a: the generation input is the pinned routes; a missing or unparsable source refuses the generation before any surface changes | n/a: regeneration is a single build-time pass; no runtime state | `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R006.2` (a partially regenerated surface is never committed; the pass is all-or-nothing and the suite must stay green) | `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R006.2` (regeneration is deterministic: same input source, byte-identical output) | n/a: no runtime limit; the generation budget is set by the builder, not the served surface | n/a: the tool surface is the boundary; upstream auth stays with the existing token handling | `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R006.2` (a regeneration against new upstream routes re-points the pinned source and re-proves the row) |
| `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R007` | `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R007` (a malformed aggregator re-export refuses at the reader, naming the module and the line). | `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R007` (the reader follows the aggregator's in-package imports; without the reachable modules it reads nothing rather than a partial surface). | n/a: the audit reads the package offline and holds no shared state. | n/a: the audit reads every reachable module in one run and reports all gaps at once. | n/a: the read is deterministic over the package content. | n/a: the read sets no limit and walks the package only. | n/a: the audit reads the package and holds no credentials. | n/a: the re-export is a module shape inside the package; a rollback restores the single-module declaration file. |
| `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R008` | n/a: the declaration is authored code | n/a: it needs only the SDK | n/a: read once at start | n/a: built whole | n/a: deterministic | n/a: bounded | n/a: it gates certification only | n/a: older SDKs never import the module |
| `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R019` | `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R019` (a served tool that states no effect fails the proving test) | n/a: the row declares a static table; it holds no runtime state | n/a: the row declares a static table; it holds no runtime state | n/a: the declaration and the served tools are read together by the proving test | n/a: reading a declaration is repeatable | n/a: the row sets no limit | `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R019` (the effect declaration is what the caller's approval rules read) | n/a: removing the row restores the prior declaration |

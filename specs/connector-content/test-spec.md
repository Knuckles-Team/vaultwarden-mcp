# CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R001` | `tests/test_default_content_surfaces.py::test_default_content_surfaces` (planned) | `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt. |
| T-003 | `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R003` | `tests/test_crypto_vectors.py::test_default_rsa_wrap_is_type_three`; `tests/test_crypto_vectors.py::test_explicit_type_four_wrap_roundtrips` | A default wrap carries type 3 and round-trips; an explicit type-4 request yields a SHA-1 wrap that round-trips; the file's type-0 refusal and type-2 MAC tests keep passing. |
| T-004 | `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R004` | `tests/test_kdf_floor.py::test_pbkdf2_floor_policy` | A below-floor PBKDF2 count is refused with `CryptoError`; an at-or-above-floor count derives the master key. |

## Negative and boundary cases

Each proving test above includes the refusal or error case that its row names. A vendor outage or an unauthorised call must return the SDK typed error.

## Quality and release proof

Run `uv run pytest tests` and `pre-commit run --all-files` from the repository root. A planned test is added by the code change that lands the row.

## Adoption of scion-sdk 0.10.0 (`CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R002`)

| Requirement | Test | Observation |
|---|---|---|
| `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R002` | `tests/test_scion_sdk_0_10_imports.py::test_every_scion_sdk_import_resolves_on_the_pinned_release` | Every `scion_sdk` import resolves on the pinned release; a removed path fails the test. |

## Row test entries

- `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R005`: `tests/test_scion_0_16.py::test_the_scion_sdk_0_16_line_is_served` — parses pyproject.toml, asserts every scion-sdk requirement holds >=0.16.0,<0.17, reads uv.lock for a resolved 0.16.x scion-sdk, and imports the SDK RefusalError the served refusals ride on.

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R005` | n/a: the row reads a manifest and a lock, it takes no input | n/a: the dependency set is fixed by pyproject.toml | n/a: resolution is single-threaded at build time | n/a: the manifest and the lock resolve whole or not at all | n/a: reading them is a pure read | n/a: no I/O beyond the local files | n/a: the row holds no credential | `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R005` (the bound test fails when a pin leaves the 0.16 line or the lock resolves another line) |

# CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT — Implementation plan

Governing spec: [spec.md](spec.md). Rows: [requirements.md](requirements.md).

## Summary

This plan states how `vaultwarden-mcp` delivers the rows of `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT`. The live caller is the `vaultwarden-mcp` console script. The owner is the `vaultwarden_mcp` package. The rows reuse the `scion-sdk` helpers and add no second authority. The plan changes no runtime code.

## Technical Context

- **Language/Version**: Python >=3.12, <3.15
- **Primary Dependencies**: scion-sdk[mcp]>=0.6.4,<0.7.0; fastmcp; further pins in `pyproject.toml` (scion-sdk[mcp]>=0.6.4,<0.7.0, argon2-cffi>=25.1.0,<26.0.0, cryptography>=50.0.2,<51.0.0)
- **Storage**: N/A, the connector keeps no store of its own
- **Testing**: pytest; each row names the proving test as `path::name`
- **Target Platform**: Linux container and stdio or streamable HTTP MCP clients
- **Project Type**: connector
- **Performance Goals**: N/A, the vendor service sets the latency
- **Constraints**: vendor calls go through the SDK governed client; no connector-local transport
- **Scale/Scope**: 1 active row(s) in this spec

## Constitution Check

- Organization constitution 1.5.0, spec-first change: pass. Every behaviour is a row of this spec with a bound or planned test.
- Repository article R-I, connector scope: pass. The rows stay inside this connector's one external system and reuse the SDK for shared capabilities.

## Project Structure

- `pyproject.toml` (existing)
- `vaultwarden_mcp/__init__.py` (existing)
- `tests/test_default_content_surfaces.py` (new, planned)

## Phase 0: Research

No unknowns. Every row names its code and test; the caller chain of each row was read from the code.

## Phase 1: Design

### Summary

This plan states how `vaultwarden-mcp` delivers the rows of `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT`. The live caller is the `vaultwarden-mcp` console script. The owner is the `vaultwarden_mcp` package. The rows reuse the `scion-sdk` helpers and add no second authority. The plan changes no runtime code.

### Technical Context

- **Language/Version**: Python >=3.12, <3.15
- **Primary Dependencies**: scion-sdk[mcp]>=0.6.4,<0.7.0; fastmcp; further pins in `pyproject.toml` (scion-sdk[mcp]>=0.6.4,<0.7.0, argon2-cffi>=25.1.0,<26.0.0, cryptography>=50.0.2,<51.0.0)
- **Storage**: N/A, the connector keeps no store of its own
- **Testing**: pytest; each row names the proving test as `path::name`
- **Target Platform**: Linux container and stdio or streamable HTTP MCP clients
- **Project Type**: connector
- **Performance Goals**: N/A, the vendor service sets the latency
- **Constraints**: vendor calls go through the SDK governed client; no connector-local transport
- **Scale/Scope**: 1 active row(s) in this spec

### Constitution Check

- Organization constitution 1.5.0, spec-first change: pass. Every behaviour is a row of this spec with a bound or planned test.
- Repository article R-I, connector scope: pass. The rows stay inside this connector's one external system and reuse the SDK for shared capabilities.

### Project Structure

- `pyproject.toml` (existing)
- `vaultwarden_mcp/__init__.py` (existing)
- `tests/test_default_content_surfaces.py` (new, planned)

### Phase 0: Research

No unknowns. Every row names its code and test; the caller chain of each row was read from the code.

### Phase 1: Design

### Summary

This plan states how `vaultwarden-mcp` delivers the rows of `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT`. The live caller is the `vaultwarden-mcp` console script. The owner is the `vaultwarden_mcp` package. The rows reuse the `scion-sdk` helpers and add no second authority. The plan changes no runtime code.

### Technical Context

- **Language/Version**: Python >=3.12, <3.15
- **Primary Dependencies**: scion-sdk[mcp]>=0.6.4,<0.7.0; fastmcp; further pins in `pyproject.toml` (scion-sdk[mcp]>=0.6.4,<0.7.0, argon2-cffi>=25.1.0,<26.0.0, cryptography>=50.0.2,<51.0.0)
- **Storage**: N/A, the connector keeps no store of its own
- **Testing**: pytest; each row names the proving test as `path::name`
- **Target Platform**: Linux container and stdio or streamable HTTP MCP clients
- **Project Type**: connector
- **Performance Goals**: N/A, the vendor service sets the latency
- **Constraints**: vendor calls go through the SDK governed client; no connector-local transport
- **Scale/Scope**: 1 active row(s) in this spec

### Constitution Check

- Organization constitution 1.5.0, spec-first change: pass. Every behaviour is a row of this spec with a bound or planned test.
- Repository article R-I, connector scope: pass. The rows stay inside this connector's one external system and reuse the SDK for shared capabilities.

### Project Structure

- `pyproject.toml` (existing)
- `vaultwarden_mcp/__init__.py` (existing)
- `tests/test_default_content_surfaces.py` (new, planned)

### Phase 0: Research

No unknowns. Every row names its code and test; the caller chain of each row was read from the code.

### Phase 1: Design

### Summary

This plan states how `vaultwarden-mcp` delivers the rows of `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT`. The live caller is the `vaultwarden-mcp` console script. The owner is the `vaultwarden_mcp` package. The rows reuse the `scion-sdk` helpers and add no second authority. The plan changes no runtime code.

### Technical Context

- **Language/Version**: Python >=3.12, <3.15
- **Primary Dependencies**: scion-sdk[mcp]>=0.6.4,<0.7.0; fastmcp; further pins in `pyproject.toml` (scion-sdk[mcp]>=0.6.4,<0.7.0, argon2-cffi>=25.1.0,<26.0.0, cryptography>=50.0.2,<51.0.0)
- **Storage**: N/A, the connector keeps no store of its own
- **Testing**: pytest; each row names the proving test as `path::name`
- **Target Platform**: Linux container and stdio or streamable HTTP MCP clients
- **Project Type**: connector
- **Performance Goals**: N/A, the vendor service sets the latency
- **Constraints**: vendor calls go through the SDK governed client; no connector-local transport
- **Scale/Scope**: 1 active row(s) in this spec

### Constitution Check

- Organization constitution 1.5.0, spec-first change: pass. Every behaviour is a row of this spec with a bound or planned test.
- Repository article R-I, connector scope: pass. The rows stay inside this connector's one external system and reuse the SDK for shared capabilities.

### Project Structure

- `pyproject.toml` (existing)
- `vaultwarden_mcp/__init__.py` (existing)
- `tests/test_default_content_surfaces.py` (new, planned)

### Phase 0: Research

No unknowns. Every row names its code and test; the caller chain of each row was read from the code.

### Phase 1: Design

### Architecture

`pyproject.toml` declares `vaultwarden-mcp` as the connector identity. `create_mcp_server` resolves the packaged content of `vaultwarden_mcp` from it.

### Phase 2: Task approach

`tasks.md` holds one task per row, producer first. Rows that depend on none run in parallel. A task is checked when its `Spec:` trailer is on the default branch.

### Complexity Tracking

None. The constitution check passed.

### Build contract

- `pre-commit run --all-files` runs ruff check, ruff format, the shared `connector-standard`, `spec`, `secrets` and `dependency-readiness` gates at the pinned shared revision.
- `uv run pytest tests` runs the proving tests; the shared complexity, duplication and KISS gates apply their org thresholds and this repository sets no local override.
- A change adds no scanner suppression and no duplicate implementation of an SDK helper.

### Production caller chain

- `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R001`: `vaultwarden-mcp` in `pyproject.toml` runs `scion_sdk.cli:serve`, which builds the server from the `scion_sdk.connector` entry point `vaultwarden_mcp:connector` (`vaultwarden_mcp/__init__.py:62`); the SDK `Connector` then lists the packaged skills, ontology and prompts.

### Cross-repo seams

None. The rows depend only on the published `scion-sdk` package, which the connector imports.

### Phase 2: Task approach

`tasks.md` holds one task per row, producer first. Rows that depend on none run in parallel. A task is checked when its `Spec:` trailer is on the default branch.

### Complexity Tracking

None. The constitution check passed.

### Build contract

- `pre-commit run --all-files` runs ruff check, ruff format, the shared `connector-standard`, `spec`, `secrets` and `dependency-readiness` gates at the pinned shared revision.
- `uv run pytest tests` runs the proving tests; the shared complexity, duplication and KISS gates apply their org thresholds and this repository sets no local override.
- A change adds no scanner suppression and no duplicate implementation of an SDK helper.

### Production caller chain

- `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R001`: `vaultwarden-mcp` in `pyproject.toml` runs `scion_sdk.cli:serve`, which builds the server from the `scion_sdk.connector` entry point `vaultwarden_mcp:connector` (`vaultwarden_mcp/__init__.py:62`); the SDK `Connector` then lists the packaged skills, ontology and prompts.

### Cross-repo seams

None. The rows depend only on the published `scion-sdk` package, which the connector imports.

### Phase 2: Task approach

`tasks.md` holds one task per row, producer first. Rows that depend on none run in parallel. A task is checked when its `Spec:` trailer is on the default branch.

### Complexity Tracking

None. The constitution check passed.

### Build contract

- `pre-commit run --all-files` runs ruff check, ruff format, the shared `connector-standard`, `spec`, `secrets` and `dependency-readiness` gates at the pinned shared revision.
- `uv run pytest tests` runs the proving tests; the shared complexity, duplication and KISS gates apply their org thresholds and this repository sets no local override.
- A change adds no scanner suppression and no duplicate implementation of an SDK helper.

### Production caller chain

- `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R001`: `vaultwarden-mcp` in `pyproject.toml` runs `scion_sdk.cli:serve`, which builds the server from the `scion_sdk.connector` entry point `vaultwarden_mcp:connector` (`vaultwarden_mcp/__init__.py:62`); the SDK `Connector` then lists the packaged skills, ontology and prompts.

### Cross-repo seams

None. The rows depend only on the published `scion-sdk` package, which the connector imports.

### Adoption of scion-sdk 0.10.0 (CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R002)

- **Owner.** This repository, the import lines named in `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R002`. The paths belong to scion-sdk.
- **Cohesion.** The import edits, the pin and the lock change together and sit in one change.
- **Dependency direction.** The connector imports public modules of the SDK units; no import points to a private module.
- **Interface depth.** The connector uses the public surface only.
- **Special cases.** None. Every removed path takes the same replacement, with no alias.
- **State.** None.
- **Environment.** None. The pin is package metadata, not environment code.

### RSA-OAEP SHA-256 default wrap (CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R003)

- **Owner.** This repository, `encrypt_rsa` in `vaultwarden_mcp/crypto/encstring.py`. The wrap types belong to the package's EncString module.
- **Cohesion.** The default edit, the bound tests and the AGENTS.md limitation note change together and sit in one change.
- **Dependency direction.** The edit stays inside the module; no new import and no call direction changes.
- **Interface depth.** The public surface stays `encrypt_rsa(plaintext, public_key, enc_type)`. Its call sites today are `tests/test_native_crypto.py` and `tests/test_crypto_vectors.py`.
- **Special cases.** None. The legacy type-4 path runs the same code with an explicit argument.
- **State.** None.
- **Environment.** None.

## Phase 2: Task approach

`tasks.md` holds one task per row, producer first. Rows that depend on none run in parallel. A task is checked when its `Spec:` trailer is on the default branch.

## Complexity Tracking

None. The constitution check passed.

## Build contract

- `pre-commit run --all-files` runs ruff check, ruff format, the shared `connector-standard`, `spec`, `secrets` and `dependency-readiness` gates at the pinned shared revision.
- `uv run pytest tests` runs the proving tests; the shared complexity, duplication and KISS gates apply their org thresholds and this repository sets no local override.
- A change adds no scanner suppression and no duplicate implementation of an SDK helper.

## Production caller chain

- `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R001`: `vaultwarden-mcp` in `pyproject.toml` runs `scion_sdk.cli:serve`, which builds the server from the `scion_sdk.connector` entry point `vaultwarden_mcp:connector` (`vaultwarden_mcp/__init__.py:62`); the SDK `Connector` then lists the packaged skills, ontology and prompts.
- `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R008`: MCP `prompts/list` -> `vaultwarden_mcp/prompts/vaultwarden-mcp-account-owner.json` served by the SDK from the package.
- `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R009`: MCP `prompts/list` -> `vaultwarden_mcp/prompts/vaultwarden-mcp-operator.json` served by the SDK from the package.
- `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R010`: MCP `prompts/list` -> `vaultwarden_mcp/prompts/vaultwarden-mcp-organization-administrator.json` served by the SDK from the package.
- `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R011`: MCP `prompts/list` -> `vaultwarden_mcp/prompts/vaultwarden-mcp-server-administrator.json` served by the SDK from the package.
- `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R012`: MCP `prompts/list` -> `vaultwarden_mcp/prompts/vaultwarden-mcp-vault-curator.json` served by the SDK from the package.

## Cross-repo seams

None. The rows depend only on the published `scion-sdk` package, which the connector imports.

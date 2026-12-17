# vaultwarden-mcp — Concept Overview

> **Category**: Integration | **Ecosystem Role**: MCP Server + A2A Agent
> Built on [`scion-sdk`](https://github.com/Knuckles-Team/scion-sdk) — the unified AGI Harness.

## Description

Vaultwarden (Bitwarden-compatible) API client, Bitwarden CLI wrapper, and MCP Server +
A2A Agent for Agentic AI!

## Architecture

This project follows the standardized agent-package pattern:

- **Modular Design**: split into `api/` (HTTP transport, the 281-operation route
  catalog, and the generated verbose-tool parameter manifest), `crypto/` (pluggable
  decrypted-vault backends), `vault/` (deduplication), and `mcp/` (action-routed
  tool modules) for cleaner organization.
- **Dynamic Tool Registration**: nine action-routed dynamic tools — `system`,
  `accounts`, `ciphers`, `folders`, `organizations`, `sends`, `admin`, `maintenance` —
  plus the read-only `vaultwarden_metadata_snapshot` source surface. Registration tags remain
  strictly lowercase and togglable with a `*TOOL` environment flag. Setting
  `MCP_TOOL_MODE=verbose` also exposes one fully-typed tool per API operation.
- **Two crypto backends behind one contract**: `native` (pure-Python Bitwarden key
  derivation and EncString handling) and `bw_cli` (delegates to an installed Bitwarden
  CLI), both implementing the same `VaultCrypto` protocol so higher-level operations —
  item read/write, deduplication — behave identically on either backend.
- **Metadata-only knowledge graph**: `kg_ingest.py` builds the certified structural
  projection consumed by Scion SDK `source_sync`; it never writes independently
  or emits item names, usernames, passwords, notes, URIs, or keys.
- **A2A Agent Server**: a Pydantic-AI graph agent (console script `vaultwarden-agent`)
  that calls the MCP tool surface and exposes an AG-UI web interface.

### HTTP transport and authentication

`vaultwarden_mcp/api/api_client_base.py` (`VaultwardenApiBase`) owns HTTP transport and authentication. It never follows redirects, stays pinned to the configured origin and bounds response size and time. Each request uses one of three auth modes:

- `user`: a bearer token from the account's personal API key (`grant_type=client_credentials`), cached until shortly before expiry and renewed once on a `401`;
- `admin`: the `VW_ADMIN` session cookie issued after posting the instance admin token to `/admin`;
- `none`: public endpoints (`/alive`, `/api/version`, `/api/config`, prelogin).

`api/_operation_manifest.py` derives a fully typed parameter schema per operation from the route catalog in `api/_routes.py`. It is consumed when `MCP_TOOL_MODE=verbose` to synthesize one MCP tool per operation instead of a generic `params_json` fallback.

### Soft versus permanent removal

`PUT /api/ciphers/delete` moves items to trash (recoverable for 30 days) and is the only bulk-remove route this package's tools call. `POST /api/ciphers/delete` and `DELETE /api/ciphers` are permanent in Vaultwarden and are deliberately not wired to any bulk-remove tool action.

### Decrypted vault backends

The `native` backend does key derivation (PBKDF2-SHA256 or Argon2id) and HKDF stretching, AES-256-CBC with HMAC-SHA256 EncStrings (the MAC is checked before any decryption), and RSA-OAEP unwrap of organization and per-item keys. Only strict type-2 EncStrings are decrypted; anything else passes through unchanged. The `bw_cli` backend delegates key handling to an installed Bitwarden CLI, driving a private per-instance CLI data directory rather than the invoking user's login state, with credentials passed only through the child process environment. Both produce and accept records in the Bitwarden CLI JSON shape, so `vault/dedupe.py` (exact or loose duplicate matching, keep-newest selection, bulk soft-remove apply) behaves identically on either.

### Provider profile fields

| Field | Notes |
|---|---|
| `enabled` | Toggles the profile. |
| `endpoint_ref` | Must resolve to an HTTPS or loopback origin. |
| `tls_profile` / `tls_profile_ref` | Exactly one of the two: a named trust policy. |
| `credential_refs.CLIENT_ID` / `CLIENT_SECRET` | The account's personal API key (`client_credentials` grant). Upper-case aliases. |
| `credential_refs.MASTER_PASSWORD` | Only for decrypted vault operations (`vaultwarden_ciphers_*`, `vaultwarden_folders_*`, maintenance). |
| `credential_refs.ADMIN_TOKEN` | The plaintext instance admin token, only for the admin tools. |
| `selector_refs.CRYPTO_BACKEND` | `native` (default) or `bw_cli`. |

## Concept Registry

This project implements or inherits the following ecosystem concepts. See
[Concepts](concepts.md) for the full, code-derived registry.

| Concept ID | Description | Source |
|:-----------|:------------|:-------|
| `VW-ECO.mcp.system-operations` | Action-routed system tag (liveness, version, config) | `vaultwarden-mcp` |
| `VW-OS.identity.provider-profile` | Reference-only `provider_configs.vaultwarden` profile, upper-case credential aliases | `vaultwarden-mcp` |
| `VW-OS.crypto.native-vault-crypto` | Pure-Python Bitwarden key derivation and EncString handling | `vaultwarden-mcp` |
| `VW-KG.ingest.metadata-only` | Vault contents never reach the knowledge graph | `vaultwarden-mcp` |
| `VW-ECO.vault.deduplication` | Exact/loose duplicate planning and bulk soft-delete apply | `vaultwarden-mcp` |
| `AU-KG.ontology.federation-provider-leg` | Ontology federation via the `scion_sdk.ontology_providers` entry point | `scion-sdk` (inherited) |
| `AU-KG.ingest.enterprise-source-extractor` | Source-sync validation and native commit authority for enterprise connectors | `scion-sdk` (inherited) |
| `AU-ECO.mcp.tool-mode-standardization` | Shared `MCP_TOOL_MODE` (`intent`/`condensed`/`verbose`/`both`) surface | `scion-sdk` (inherited) |

> 📖 **Full Registry**: See [`scion-sdk/docs/overview.md`](https://github.com/Knuckles-Team/scion-sdk/blob/main/docs/overview.md) for the complete 5-Pillar concept index.

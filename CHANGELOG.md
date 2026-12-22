# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.4.2] - 2026-12-22

### Fixed
- Creating and editing an item works again with Vaultwarden 1.37.5. The server needs the id of the user whose key encrypted the item, and refused each write with 422.
- A refused request without a message of the server says the kind of refusal instead of only "request failed".

## [0.4.1] - 2026-12-22

### Fixed
- The package installs only its own module. Earlier wheels also installed top-level `tests` and `scripts` folders.
- `vaultwarden_purge_org_vault` sent the organization id under a name the server does not read. The server then purged the caller's PERSONAL vault. The id is now sent as `organizationId`, is required, and must be a UUID; the client refuses anything else before it sends a request.
- Query parameters of the sync, member, event, organization item and organization import routes carry the names the server reads.
- `vaultwarden_ciphers_edit_item` keeps every field the caller does not name. The native backend keeps an item's own key, archive date and passkeys.
- Exact deduplication no longer treats copies with different passkeys or attachments as duplicates.
- Closed read tools return the facts of the real server replies, and a refused call no longer fails output validation in the client.

### Changed
- Tools that destroy vault items for good need `permanent=true` besides `confirm=true`: the permanent cipher deletes, both purges, and account, user and organization deletion.
- `vaultwarden_ciphers_create_item` returns a reference to the new item, not its decrypted contents.

## [0.2.9] - 2026-12-03

### Changed
- Require scion-sdk 0.14.1. The server starts under the SDK's served-security profile and its owner-approval check.

## [0.2.8] - 2026-11-06

### Changed
- Connector surface: agent-definition prompts (operator, vault curator, organization administrator, server administrator, account owner), task skills, tool-use contracts for all tools, data locations and roles; ontology classes extend core classes.
- Require `scion-sdk>=0.9.0`; `uv.lock` relocked.
- The action-routed `vaultwarden_{system,accounts,ciphers,folders,organizations,sends,admin,maintenance,metadata}` tools are replaced by typed tools: `vaultwarden_ciphers_*`, `vaultwarden_folders_*`, `vaultwarden_maintenance_*`, `vaultwarden_metadata_snapshot`, and one tool per API route (already served).

## [0.2.7] - 2026-10-30

### Changed
- Require `scion-sdk>=0.6.4,<0.7.0`; `uv.lock` relocked.

## [0.2.4] - 2026-10-24

### Changed
- Central connector migration: requires `agent-connector-sdk>=0.5.4`; server bootstrap, version, containers, ontology artifacts, security scaffold and pre-commit config are provided centrally.

## [0.2.3] - 2026-10-23

### Changed
- Requires `agent-connector-sdk>=0.4.1`; data sources are declared in code (`connector_sources`).

## [Unreleased]

### Changed
- Replaced the generic cipher-document preset and connector-local graph writes with the
  certified, read-only `vaultwarden.metadata-entities/v1` structural projection.
  Agent Utilities `source_sync` now owns validation, commit, checkpoint, and reconcile.

## [0.1.0] - 2026-09-14

### Added
- Initial release: a Vaultwarden (Bitwarden-compatible) API client, Bitwarden CLI
  wrapper, and MCP server built on `agent-utilities`.
- A committed, data-only catalog of all 281 Vaultwarden 1.37.3 API operations across
  13 domains (`vaultwarden_mcp/api/_routes.py`), with a generated per-operation
  parameter manifest for the verbose MCP tool surface.
- Nine action-routed MCP tools: `vaultwarden_system`, `vaultwarden_accounts`,
  `vaultwarden_ciphers`, `vaultwarden_folders`, `vaultwarden_organizations`,
  `vaultwarden_sends`, `vaultwarden_admin`, and `vaultwarden_maintenance`, each
  independently togglable and requiring `confirm: true` for destructive actions,
  plus the read-only `vaultwarden_metadata` structural source tool.
- Two pluggable decrypted-vault crypto backends behind one `VaultCrypto` protocol:
  `native` (pure-Python Bitwarden key derivation, HKDF stretching, AES-256-CBC +
  HMAC-SHA256 EncStrings, RSA-OAEP organization/item key unwrap, validated against
  Bitwarden's own published SDK test vectors) and `bw_cli` (delegates to an installed
  Bitwarden CLI in a private per-instance data directory).
- Vault maintenance: exact/loose duplicate-item planning and bulk soft-delete
  application (`vaultwarden_mcp/vault/dedupe.py`), and password rotation.
- Metadata-only knowledge-graph projection (`vaultwarden_mcp/kg_ingest.py`) mapping
  items, folders, collections, and the server into typed OWL nodes
  (`vaultwarden_mcp/ontology/vaultwarden.ttl`) — vault contents are never ingested.
- Modular subfolders for API wrappers (`api/`) and action-routed MCP tools (`mcp/`).
- Material-theme mkdocs documentation site (7 standard pages).
- Full pre-commit quality gate and flat `tests/` structure.

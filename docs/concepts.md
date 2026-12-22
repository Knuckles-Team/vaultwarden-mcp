# Concept Registry — vaultwarden-mcp

> **Prefix**: `VW` (OKF-CIS form `VW-<PILLAR>.<domain>.<concept>`)
> **Version**: 0.1.0
> **Bridge**: [`AU-ECO.mcp.tool-mode-standardization`](https://github.com/Knuckles-Team/scion-sdk/blob/main/docs/overview.md) (shared MCP tool-mode surface)

This registry lists every OKF-CIS concept id this package defines or references. It is a
superset of the `CONCEPT:VW-…` markers actually present in `vaultwarden_mcp/**/*.py` —
`tests/test_concept_parity.py` asserts every marker found in code appears here.

---

## Project-Specific Concepts

| Concept ID | Name | Description |
|------------|------|--------------|
| `VW-ECO.mcp.system-operations` | System Operations | `vaultwarden_alive`, `vaultwarden_version` and `vaultwarden_config` tools: server liveness, version, and public config. |
| `VW-ECO.mcp.account-operations` | Account Operations | account route tools: profile, two-factor, emergency access, and events. |
| `VW-ECO.mcp.cipher-operations` | Cipher Operations | `vaultwarden_ciphers_*` tools: decrypted item list/get/create/edit, move-to-trash, and raw cipher routes. |
| `VW-ECO.mcp.folder-operations` | Folder Operations | `vaultwarden_folders_*` tools: personal-vault folder CRUD. |
| `VW-ECO.mcp.organization-operations` | Organization Operations | organization route tools: organizations, collections, members, and the public API. |
| `VW-ECO.mcp.send-operations` | Send Operations | Send route tools: Bitwarden Send create/list/remove. |
| `VW-ECO.mcp.admin-operations` | Admin Operations | admin route tools: instance admin panel, identity, and icons. |
| `VW-ECO.mcp.maintenance-operations` | Maintenance Operations | `vaultwarden_maintenance_*` tools: plan/apply deduplication, rotate/generate password, ingest metadata. |
| `VW-OS.identity.provider-profile` | Provider Profile | Reference-only `provider_configs.vaultwarden` (`endpoint_ref`, `tls_profile`/`tls_profile_ref`, upper-case `credential_refs` aliases `CLIENT_ID`/`CLIENT_SECRET`/`MASTER_PASSWORD`/`ADMIN_TOKEN`, `selector_refs.CRYPTO_BACKEND`). |
| `VW-OS.crypto.native-vault-crypto` | Native Vault Crypto | Pure-Python Bitwarden key derivation (PBKDF2-SHA256/Argon2id), HKDF stretching, AES-256-CBC + HMAC-SHA256 EncStrings, and RSA-OAEP key unwrap, validated against Bitwarden's published SDK test vectors. |
| `VW-OS.crypto.bw-cli-vault-crypto` | Bitwarden CLI Vault Crypto | Decrypted-vault backend delegating to an installed `bw` CLI in a private per-instance data directory. |
| `VW-KG.ingest.metadata-only` | Metadata-Only KG Ingest | Only identifiers, type codes, lifecycle dates, counts, and relationships ever reach the knowledge graph; vault contents (names, usernames, passwords, notes, URIs, keys) are never ingested. |
| `VW-ECO.vault.deduplication` | Vault Deduplication | Exact/loose duplicate-item planning, keep-newest selection, and bulk soft-remove apply (`vaultwarden_maintenance`). |
| `VW-OS.transport.soft-hard-delete-boundary` | Soft/Hard Remove Boundary | `PUT /api/ciphers/delete` (soft, trash) is the only route behind the bulk-remove tool action; `POST /api/ciphers/delete` and `DELETE /api/ciphers` (permanent) are reachable only through their route tools, which need `permanent: true` besides `confirm: true`. |

## Test & Governance Concepts

| Concept ID | Name | Description |
|------------|------|--------------|
| `VW-OS.governance.concept-registry` | Concept Registry Parity | This registry exists, registers the `VW-` prefix, and is a superset of every `CONCEPT:VW-*` marker found in `vaultwarden_mcp/**/*.py` (`tests/test_concept_parity.py`). |
| `VW-OS.init.package-public-api` | Package Public API | The top-level `vaultwarden_mcp` package exposes `__all__` and imports cleanly (`tests/test_init_dynamics.py`). |
| `VW-OS.init.mcp-server-startup` | MCP Server Startup | `vaultwarden_mcp.mcp_server` imports cleanly at startup (`tests/test_startup.py`). |
| `VW-OS.error.agent-problem-details` | Agent Problem Details | Errors render consistently as RFC-9457-style Problem Details across JSON, structured-markdown, and browser-HTML representations, with detail bounded and non-retryable denials never marked retryable (`tests/test_error_authority.py`). |

## Cross-Project References (from scion-sdk)

| Concept ID | Name | Origin |
|------------|------|--------|
| `AU-KG.ontology.federation-provider-leg` | Ontology Federation Provider Leg | scion-sdk — `scion_sdk.ontology_providers` entry point federates `vaultwarden_mcp/ontology/vaultwarden.ttl`. |
| `AU-KG.ingest.enterprise-source-extractor` | Enterprise Source Extractor | scion-sdk — `source_sync` validates and commits the certified structural projection emitted by `kg_ingest.py`. |
| `AU-ECO.mcp.tool-mode-standardization` | MCP Tool-Mode Standardization | scion-sdk — the shared `MCP_TOOL_MODE` (`intent`/`condensed`/`verbose`/`both`) surface every connector inherits. |

> 📖 **Full Registry**: See [`scion-sdk/docs/concepts.md`](https://github.com/Knuckles-Team/scion-sdk/blob/main/docs/concepts.md) for the complete cross-ecosystem concept index.

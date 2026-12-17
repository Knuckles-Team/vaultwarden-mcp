# CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT — The connector serves its packaged content

Owner: vaultwarden-mcp. Cross-repo IDs: `SCION-CONNECTOR-CONTROL-R071`, `SCION-CONNECTOR-CONTROL-R073`.

## Purpose and user stories

The `vaultwarden-mcp` server serves its packaged skills, prompts and ontology to any client, with no wiring of its own.

## Delivery mapping

Component: vaultwarden-mcp connector
Part: conn.security.vaultwarden-mcp — vaultwarden-mcp

Code: ../../vaultwarden_mcp/__init__.py

## Why a new spec

Searched `specs/` of `vaultwarden-mcp` with `git grep` for the terms of this spec. No other spec of this repository owns the capability, so this spec owns it.

## User Scenarios & Testing

### User Story 1 - Default content (Priority: P1)

The fleet operator and the engine rely on this behaviour of `vaultwarden-mcp`: `pyproject.toml` declares `vaultwarden-mcp` as the single `scion_sdk.connector` entry point. It is proven independently of the other stories.

**Acceptance Scenarios**:

1. **Given** the `vaultwarden-mcp` connector built from the default branch, **When** `tests/test_default_content_surfaces.py::test_default_content_surfaces` runs, **Then** `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt.

### User Story 2 - Safe default RSA wrap (Priority: P1)

The fleet operator relies on this behaviour of `vaultwarden-mcp`: key wraps the connector produces default to RSA-OAEP with SHA-256 (EncString type 3). A SHA-1 type-4 wrap appears only when a caller asks for it explicitly. It is proven independently of the other stories.

**Acceptance Scenarios**:

1. **Given** the connector's RSA wrap primitive, **When** `tests/test_crypto_vectors.py::test_default_rsa_wrap_is_type_three` runs, **Then** a wrap produced without an `enc_type` argument carries EncString type 3 and round-trips through `decrypt_rsa`.
2. **Given** a caller that needs the legacy format, **When** `tests/test_crypto_vectors.py::test_explicit_type_four_wrap_roundtrips` runs, **Then** an explicit type-4 request produces a SHA-1 wrap that round-trips through `decrypt_rsa`.

### Edge Cases

- The vendor service is unreachable or rejects the credential: the connector returns the SDK typed error and never a partial result.
- An argument outside the documented inputs is refused with the SDK typed refusal and causes no effect on the vendor service.
- A caller that omits the `enc_type` argument never receives a SHA-1 wrap; only an explicit type-4 request does.

## Requirements

- **FR-001**: Default content. Rows: `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R001`.
- **FR-002**: RSA-OAEP SHA-256 default wrap. Rows: `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R003`.
- **FR-003**: Vaultwarden account owner agent. Rows: `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R008`.
- **FR-004**: Vaultwarden operator agent. Rows: `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R009`.
- **FR-005**: Vaultwarden organization administrator agent. Rows: `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R010`.
- **FR-006**: Vaultwarden server administrator agent. Rows: `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R011`.
- **FR-007**: Vaultwarden vault curator agent: every credential has one current, correctly filed item and no duplicates. Rows: `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R012`.

## Success Criteria

- **SC-001**: `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt. Rows: `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R001`.
- **SC-002**: A default RSA wrap carries EncString type 3; an explicit type-4 request still yields a SHA-1 wrap. Rows: `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R003`.
- **SC-003**: The prompt `vaultwarden-mcp-account-owner` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R008`.
- **SC-004**: The prompt `vaultwarden-mcp-operator` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R009`.
- **SC-005**: The prompt `vaultwarden-mcp-organization-administrator` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R010`.
- **SC-006**: The prompt `vaultwarden-mcp-server-administrator` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R011`.
- **SC-007**: The prompt `vaultwarden-mcp-vault-curator` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R012`.

## Assumptions

- The `vaultwarden-mcp` package keeps the entry point and module layout named in the rows.
- The shared SDK supplies the transport, authentication, retry and certification helpers the rows reuse.

## Traceability

| Label | Rows | Design section | Test ID | Evidence |
|---|---|---|---|---|
| FR-001 | `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R001` | plan.md Production caller chain | T-001 | tests/test_default_content_surfaces.py::test_default_content_surfaces |
| FR-002 | `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R003` | plan.md RSA-OAEP SHA-256 default wrap | T-003 | tests/test_crypto_vectors.py::test_default_rsa_wrap_is_type_three |
| FR-003 | `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R008` | [plan.md](plan.md) | T-005 | [test-spec.md](test-spec.md) |
| FR-004 | `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R009` | [plan.md](plan.md) | T-006 | [test-spec.md](test-spec.md) |
| FR-005 | `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R010` | [plan.md](plan.md) | T-007 | [test-spec.md](test-spec.md) |
| FR-006 | `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R011` | [plan.md](plan.md) | T-008 | [test-spec.md](test-spec.md) |
| FR-007 | `CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R012` | [plan.md](plan.md) | T-009 | [test-spec.md](test-spec.md) |

## Cross-connector use cases

The vaultwarden-mcp connector's served record classes join with the classes other fleet connectors serve through the identities below. Each competency question joins a class this connector serves with a declared core class the fleet's queries read.

### CQ-1 Which served vaultwarden server records do the fleet's server queries cover?

- Join keys: the served vaultwarden server identity to the server catalog it rolls up onto.
- OWL: :VaultwardenServer rdfs:subClassOf core:Server.
- SHACL: every served vaultwarden server resolves to its declared core:Server parent.
- UQL: SELECT ?x WHERE { ?x a vaultwarden:VaultwardenServer }.

### CQ-2 Which served vaultwarden item records do the fleet's credential queries cover?

- Join keys: the served vaultwarden item identity to the credential catalog it rolls up onto.
- OWL: :VaultwardenItem rdfs:subClassOf core:Credential.
- SHACL: every served vaultwarden item resolves to its declared core:Credential parent.
- UQL: SELECT ?x WHERE { ?x a vaultwarden:VaultwardenItem }.

### CQ-3 Which served vaultwarden folder records do the fleet's collection queries cover?

- Join keys: the served vaultwarden folder identity to the collection catalog it rolls up onto.
- OWL: :VaultwardenFolder rdfs:subClassOf core:Collection.
- SHACL: every served vaultwarden folder resolves to its declared core:Collection parent.
- UQL: SELECT ?x WHERE { ?x a vaultwarden:VaultwardenFolder }.

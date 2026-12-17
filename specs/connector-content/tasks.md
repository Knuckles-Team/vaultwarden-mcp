# CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT — Implementation tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

Each task line reads `- [ ] T001 [P] [US1] <ID>-R012.4 description`. Tasks run producer first; a checked task has landed.

- [x] T001 [US1] CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R001 Default content.
- [ ] T002 [US1] CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R002 Adopt scion-sdk 0.10.0 import paths. Size: S, 1 PR, 30 minutes.
- [ ] T003 [US2] CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R003 Default RSA key wraps to RSA-OAEP SHA-256 (type 3); explicit type-4 requests keep the SHA-1 wrap producible.
- [x] T004 [US1] CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R004 PBKDF2 iteration floor policy. Document and validate the accepted floor; raising the floor is future work contingent on the server side.
- [x] T005 [US1] CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R005 Run on the scion-sdk the connector declares: bind the installed-version test.
- [ ] T006 [US1] CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R006.1 Add the runtime coverage verification: `tests/test_runtime_coverage.py` loads the pinned Vaultwarden API universe fixture and the served tool registry and asserts that every universe operation maps to exactly one served tool; bound test `tests/test_runtime_coverage.py::test_vaultwarden_universe_is_covered` (planned).
- [ ] T007 [US1] CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R006.2 Regenerate the client and the served surface from the pinned Vaultwarden routes so the 4 method-mismatched bindings match the routes' methods; bound test `tests/test_surface_contracts.py::test_method_mismatches_are_reconciled` (planned).
- [ ] T008 [US1] CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R007 Serve the surface through the package aggregator: keep the declaration module as the re-export, keep the served surface byte-identical and bind the differential test.
- [ ] T009 [US1] CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R008 Vaultwarden account owner agent.
- [ ] T010 [US1] CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R009 Vaultwarden operator agent.
- [ ] T011 [US1] CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R010 Vaultwarden organization administrator agent.
- [ ] T012 [US1] CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R011 Vaultwarden server administrator agent.
- [ ] T013 [US1] CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R012 Vaultwarden vault curator agent: every credential has one current, correctly filed item and no duplicates.
- [ ] T014 [US1] CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R013 The connector declares what it provides to the core.
- [ ] T015 [US1] CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R019 Every hand-written tool states its effect: read, write or destructive.

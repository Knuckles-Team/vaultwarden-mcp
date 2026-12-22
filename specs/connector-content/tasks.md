# CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT — Implementation tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

Each task line reads `- [ ] T001 [P] [US1] <ID>-R012.4 description`. Tasks run producer first; a checked task has landed.

- [x] T001 [US1] CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R001 Default content.
- [ ] T002 [US1] CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R002 Adopt scion-sdk 0.10.0 import paths. Size: S, 1 PR, 30 minutes.
- [ ] T003 [US2] CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R003 Default RSA key wraps to RSA-OAEP SHA-256 (type 3); explicit type-4 requests keep the SHA-1 wrap producible.
- [x] T004 [US1] CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R004 PBKDF2 iteration floor policy. Document and validate the accepted floor; raising the floor is future work contingent on the server side.
- [x] T005 [US1] CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R005 Serve the scion-sdk 0.16 line: move the pin, relock, and bind the test.
- [ ] T006 [US1] CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R006.1 Add the runtime coverage verification: `tests/test_runtime_coverage.py` loads the pinned Vaultwarden API universe fixture and the served tool registry and asserts that every universe operation maps to exactly one served tool; bound test `tests/test_runtime_coverage.py::test_vaultwarden_universe_is_covered` (planned).
- [ ] T007 [US1] CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R006.2 Regenerate the client and the served surface from the pinned Vaultwarden routes so the 4 method-mismatched bindings match the routes' methods; bound test `tests/test_surface_contracts.py::test_method_mismatches_are_reconciled` (planned).
- [ ] T008 [US1] CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R007 Serve the surface through the package aggregator: keep the declaration module as the re-export, keep the served surface byte-identical and bind the differential test.
- [x] T009 [US1] CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R008 Close the served surface: one import-time mechanism declares every generated route method's verb and effect, a served-surface facade exposes the generated tools, the 100 uncloseable route tools are hand-registered with closed named output models and confirm gates, and the 13 hand tools serve the same contract; bound tests `tests/test_closed_effects.py::test_every_served_tool_declares_its_effect`, `::test_read_tools_carry_closed_named_models`, `::test_models_drop_unlisted_upstream_fields`.
- [x] T010 [US1] CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R010 The client refuses a query the server would misread; bound tests `tests/test_vault_safety.py::test_org_purge_never_reaches_the_personal_purge`, `tests/test_vault_safety.py::test_query_parameters_carry_the_names_the_server_reads`, `tests/test_vault_safety.py::test_route_methods_refuse_misread_arguments`.
- [x] T011 [US1] CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R011 A permanent removal needs its own acknowledgement; bound tests `tests/test_vault_safety.py::test_permanent_tools_refuse_a_plain_confirmation`, `tests/test_vault_safety.py::test_permanent_tools_run_with_both_acknowledgements`, `tests/test_vault_safety.py::test_bulk_permanent_delete_needs_ids`, `tests/test_vault_safety.py::test_every_past_trash_route_is_declared_permanent`.
- [x] T012 [US1] CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R012 A closed output model matches the reply the server sends; bound tests `tests/test_vault_safety.py::test_closed_reads_serve_the_facts_of_the_real_reply`, `tests/test_vault_safety.py::test_a_refused_read_passes_client_validation`.
- [x] T013 [US1] CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R013 An edit keeps every field it does not name; bound tests `tests/test_vault_safety.py::test_edit_tool_keeps_unnamed_fields`, `tests/test_vault_safety.py::test_merge_rules`, `tests/test_vault_safety.py::test_native_edit_keeps_the_item_key_and_archive_date`.
- [x] T014 [US1] CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R014 Deduplication never trashes the only passkey or attachment; bound tests `tests/test_vault_safety.py::test_dedupe_keeps_copies_that_differ_in_passkeys_or_attachments`.
- [ ] T015 [US1] CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R015 Ensure the place of a person.
  - Files: new: `vaultwarden_mcp/mcp/mcp_person.py`, new: `tests/test_person_entry.py`.
  - Outcome: The test must make the place, call again, change one entry by hand, read as another member and search every answer for the value.
  - Refusal triggers: SECRET_REFERENCE_UNREADABLE, COLLECTION_SHARED.
  - Accept: `pytest tests/test_person_entry.py::test_a_person_reads_only_the_own_entries -q`.
- [ ] T016 [US1] CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R015.1 Revoke a person.
  - Files: new: `vaultwarden_mcp/mcp/mcp_person.py`, new: `tests/test_person_entry.py`.
  - Outcome: The test must revoke, call again, count the entries and refuse the last owner.
  - Refusal triggers: PERSON_NOT_FOUND.
  - Accept: `pytest tests/test_person_entry.py::test_a_revoked_person_reads_nothing_and_nothing_is_lost -q`.
- [x] T017 [US1] CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R020 Name the owner of the key in each written item; bound test `tests/test_native_crypto.py::test_every_written_item_names_the_owner_of_its_key`.
- [x] T018 [US1] CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R021 Name the kind of a refusal; bound test `tests/test_api_wrapper.py::test_a_refusal_without_a_message_names_its_kind_and_never_the_body`.

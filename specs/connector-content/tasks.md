# CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT — Implementation tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

Each task line reads `- [ ] T001 [P] [US1] <ID>-R012.4 description`. Tasks run producer first; a checked task has landed.

- [x] T001 [US1] CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R001 Default content.
- [ ] T002 [US1] CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R002 Adopt scion-sdk 0.10.0 import paths. Size: S, 1 PR, 30 minutes.
- [ ] T003 [US2] CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R003 Default RSA key wraps to RSA-OAEP SHA-256 (type 3); explicit type-4 requests keep the SHA-1 wrap producible.
- [x] T004 [US1] CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R004 PBKDF2 iteration floor policy. Document and validate the accepted floor; raising the floor is future work contingent on the server side.
- [x] T005 [US1] CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R005 Serve the scion-sdk 0.16 line: move the pin, relock, and bind the test.

# Vaultwarden

[Pages](https://knuckles-team.github.io/vaultwarden-mcp/) | [Canopy](https://knuckles-team.github.io/architecture/#repo=vaultwarden-mcp) | [Organization](https://knuckles-team.github.io/)

[![PyPI](https://img.shields.io/pypi/v/vaultwarden-mcp)](https://pypi.org/project/vaultwarden-mcp/) [![License](https://img.shields.io/pypi/l/vaultwarden-mcp)](LICENSE) [![CI](https://github.com/Knuckles-Team/vaultwarden-mcp/actions/workflows/connector.yml/badge.svg)](https://github.com/Knuckles-Team/vaultwarden-mcp/actions/workflows/connector.yml)

Read and manage the items, folders and sharing of a Vaultwarden or Bitwarden password vault, its organizations and its two-factor settings, with deletes refused until you confirm them.

## What you can ask

- Find my vault login for example.com and tell me its username and when the password last changed.
- Which items in my vault share the same password, and move the duplicates to the trash.
- Generate a new strong password and use it to rotate the password of my hosting login.

## Use it through Arbora

```bash
arbora plugin install --harness <harness>
```

`<harness>` is one of `claude-code`, `opencode`, `codex`, `grok`. Then ask your harness to find the tools: `find(intent="Vaultwarden tools")`. Arbora serves this connector as the fleet server `vaultwarden-mcp`.

If `find` does not list the tools, the connector is not enabled in your Arbora yet. Ask the operator of your Arbora to enable `vaultwarden-mcp`, or start it yourself as below.

Without Arbora, install the package and start the server yourself:

```bash
pip install vaultwarden-mcp
VAULTWARDEN_URL=https://vault.example.com VAULTWARDEN_CLIENT_ID=user.00000000-0000-0000-0000-000000000000 VAULTWARDEN_CLIENT_SECRET=your-client-secret vaultwarden-mcp --transport stdio
```

## Example

Lists the folders of your personal vault with their names; nothing is changed.

```python
act(
    op="fleet.call",
    params={
        "server": "vaultwarden-mcp",
        "tool": "vaultwarden_folders_list_folders",
        "arguments": {},
    },
)
```

## Tools by purpose

294 tools; 91 only read and change nothing. The last column names every tool that changes or removes data.

| Purpose | What you can do | Tools that change or remove data |
|---|---|---|
| Vault items | List, read, create and edit vault items with decrypted contents, and move items to the trash. | `vaultwarden_ciphers_create_item`, `vaultwarden_ciphers_edit_item`, `vaultwarden_ciphers_move_to_trash` |
| Folders | List, create, rename and delete vault folders. | `vaultwarden_delete_folder`, `vaultwarden_delete_folder_post`, `vaultwarden_folders_create_folder`, `vaultwarden_post_folder`, `vaultwarden_post_folders`, `vaultwarden_put_folder` |
| Vault clean-up | Find and trash duplicate items, generate a password, and replace an item's password with a new one. | `vaultwarden_maintenance_apply_deduplication`, `vaultwarden_maintenance_rotate_password` |
| Vault metadata | Read a metadata-only snapshot of the vault; it never includes secrets. | none |
| Items, attachments and sharing (server interface) | Work with vault items at the server interface: create, update, archive, restore, delete, share, move, import and attach files. | `vaultwarden_archive_cipher_put`, `vaultwarden_archive_cipher_selected`, `vaultwarden_delete_attachment`, `vaultwarden_delete_attachment_admin`, `vaultwarden_delete_attachment_post`, `vaultwarden_delete_attachment_post_admin`, `vaultwarden_delete_cipher`, `vaultwarden_delete_cipher_admin`, `vaultwarden_delete_cipher_post`, `vaultwarden_delete_cipher_post_admin`, `vaultwarden_delete_cipher_put`, `vaultwarden_delete_cipher_put_admin`, `vaultwarden_delete_cipher_selected`, `vaultwarden_delete_cipher_selected_admin`, `vaultwarden_delete_cipher_selected_post`, `vaultwarden_delete_cipher_selected_post_admin`, `vaultwarden_delete_cipher_selected_put`, `vaultwarden_delete_cipher_selected_put_admin`, `vaultwarden_move_cipher_selected`, `vaultwarden_move_cipher_selected_put`, `vaultwarden_post_attachment`, `vaultwarden_post_attachment_admin`, `vaultwarden_post_attachment_share`, `vaultwarden_post_attachment_v2`, `vaultwarden_post_attachment_v2_data`, `vaultwarden_post_cipher`, `vaultwarden_post_cipher_admin`, `vaultwarden_post_cipher_partial`, `vaultwarden_post_cipher_share`, `vaultwarden_post_ciphers`, `vaultwarden_post_ciphers_admin`, `vaultwarden_post_ciphers_create`, `vaultwarden_post_ciphers_import`, `vaultwarden_post_collections2_update`, `vaultwarden_post_collections_admin`, `vaultwarden_post_collections_update`, `vaultwarden_purge_org_vault`, `vaultwarden_purge_personal_vault`, `vaultwarden_put_cipher`, `vaultwarden_put_cipher_admin`, `vaultwarden_put_cipher_partial`, `vaultwarden_put_cipher_share`, `vaultwarden_put_cipher_share_selected`, `vaultwarden_put_collections2_update`, `vaultwarden_put_collections_admin`, `vaultwarden_put_collections_update`, `vaultwarden_restore_cipher_put`, `vaultwarden_restore_cipher_put_admin`, `vaultwarden_restore_cipher_selected`, `vaultwarden_restore_cipher_selected_admin`, `vaultwarden_unarchive_cipher_put`, `vaultwarden_unarchive_cipher_selected` |
| Account and sign-in | Read and update your profile, change the master password or key settings, manage API keys and devices, and register an account. | `vaultwarden_accounts_post_api_key`, `vaultwarden_accounts_rotate_api_key`, `vaultwarden_delete_account`, `vaultwarden_identity_register`, `vaultwarden_password_hint`, `vaultwarden_post_auth_request`, `vaultwarden_post_clear_device_token`, `vaultwarden_post_delete_account`, `vaultwarden_post_delete_recover`, `vaultwarden_post_delete_recover_token`, `vaultwarden_post_device_token`, `vaultwarden_post_email`, `vaultwarden_post_email_token`, `vaultwarden_post_kdf`, `vaultwarden_post_keys`, `vaultwarden_post_password`, `vaultwarden_post_profile`, `vaultwarden_post_rotatekey`, `vaultwarden_post_set_password`, `vaultwarden_post_sstamp`, `vaultwarden_post_verify_email`, `vaultwarden_post_verify_email_token`, `vaultwarden_put_auth_request`, `vaultwarden_put_avatar`, `vaultwarden_put_clear_device_token`, `vaultwarden_put_device_token`, `vaultwarden_put_profile`, `vaultwarden_register_finish`, `vaultwarden_register_verification_email` |
| Two-factor sign-in | Set up, check and remove authenticator app, email, Duo, YubiKey and WebAuthn two-factor methods. | `vaultwarden_activate_authenticator`, `vaultwarden_activate_authenticator_put`, `vaultwarden_activate_duo`, `vaultwarden_activate_duo_put`, `vaultwarden_activate_webauthn`, `vaultwarden_activate_webauthn_put`, `vaultwarden_activate_yubikey`, `vaultwarden_activate_yubikey_put`, `vaultwarden_delete_webauthn`, `vaultwarden_disable_authenticator`, `vaultwarden_disable_twofactor`, `vaultwarden_disable_twofactor_put`, `vaultwarden_email`, `vaultwarden_generate_authenticator`, `vaultwarden_generate_webauthn_challenge`, `vaultwarden_generate_yubikey`, `vaultwarden_request_otp`, `vaultwarden_send_email`, `vaultwarden_send_email_login` |
| Sends | Create, update, read and delete Sends, which share text or files in a time-limited link. | `vaultwarden_delete_send`, `vaultwarden_download_send`, `vaultwarden_get_send`, `vaultwarden_post_access`, `vaultwarden_post_access_file`, `vaultwarden_post_access_file_legacy`, `vaultwarden_post_access_legacy`, `vaultwarden_post_send`, `vaultwarden_post_send_file`, `vaultwarden_post_send_file_v2`, `vaultwarden_post_send_file_v2_data`, `vaultwarden_put_remove_password`, `vaultwarden_put_send` |
| Emergency access | Invite, approve, reject and use emergency contacts who can reach your vault if you cannot. | `vaultwarden_approve_emergency_access`, `vaultwarden_confirm_emergency_access`, `vaultwarden_delete_emergency_access`, `vaultwarden_emergency_access_accept_invite`, `vaultwarden_emergency_access_send_invite`, `vaultwarden_initiate_emergency_access`, `vaultwarden_password_emergency_access`, `vaultwarden_policies_emergency_access`, `vaultwarden_post_delete_emergency_access`, `vaultwarden_post_emergency_access`, `vaultwarden_put_emergency_access`, `vaultwarden_reject_emergency_access`, `vaultwarden_resend_invite`, `vaultwarden_takeover_emergency_access` |
| Organizations | Create, read, update, delete and import into organizations, and manage their keys, billing details and API keys. | `vaultwarden_create_organization`, `vaultwarden_organizations_delete_organization`, `vaultwarden_organizations_post_api_key`, `vaultwarden_organizations_rotate_api_key`, `vaultwarden_post_delete_organization`, `vaultwarden_post_org_import`, `vaultwarden_post_org_keys`, `vaultwarden_post_organization`, `vaultwarden_put_organization` |
| Organization members | Invite, confirm, edit, revoke, restore and remove organization members, and handle their password recovery. | `vaultwarden_bulk_confirm_invite`, `vaultwarden_bulk_delete_member`, `vaultwarden_bulk_reinvite_members`, `vaultwarden_bulk_restore_members`, `vaultwarden_bulk_revoke_members`, `vaultwarden_confirm_invite`, `vaultwarden_delete_member`, `vaultwarden_edit_member`, `vaultwarden_leave_organization`, `vaultwarden_organizations_accept_invite`, `vaultwarden_organizations_send_invite`, `vaultwarden_put_member`, `vaultwarden_put_recover_account`, `vaultwarden_put_reset_password`, `vaultwarden_put_reset_password_enrollment`, `vaultwarden_reinvite_member`, `vaultwarden_restore_member`, `vaultwarden_restore_member_vnext`, `vaultwarden_revoke_member` |
| Organization groups | Create, update and delete groups of members and set who belongs to them. | `vaultwarden_bulk_delete_groups`, `vaultwarden_delete_group`, `vaultwarden_post_delete_group`, `vaultwarden_post_delete_group_member`, `vaultwarden_post_group`, `vaultwarden_post_groups`, `vaultwarden_put_group`, `vaultwarden_put_group_members` |
| Organization collections | Create, update and delete collections and set which users and groups can use them. | `vaultwarden_bulk_delete_organization_collections`, `vaultwarden_delete_organization_collection`, `vaultwarden_post_bulk_access_collections`, `vaultwarden_post_bulk_collections`, `vaultwarden_post_organization_collection_delete`, `vaultwarden_post_organization_collection_update`, `vaultwarden_post_organization_collections`, `vaultwarden_put_organization_collection_update` |
| Organization policies | Read and change the policies of an organization, including master password rules. | `vaultwarden_put_policy`, `vaultwarden_put_policy_vnext` |
| Instance administration | Manage the users of the whole server, its configuration, diagnostics and backups, and send a test email. | `vaultwarden_admin_delete_organization`, `vaultwarden_backup_db`, `vaultwarden_deauth_user`, `vaultwarden_delete_config`, `vaultwarden_delete_sso_user`, `vaultwarden_delete_user`, `vaultwarden_disable_user`, `vaultwarden_enable_user`, `vaultwarden_invite_user`, `vaultwarden_post_config`, `vaultwarden_remove_2fa`, `vaultwarden_resend_user_invite`, `vaultwarden_test_smtp`, `vaultwarden_update_membership_type`, `vaultwarden_update_revision_users` |
| Server and activity | Check that the server is alive, read its version, time and settings, and read the audit-log events of items, members and organizations. | `vaultwarden_post_events_collect`, `vaultwarden_post_settings_domains`, `vaultwarden_put_settings_domains` |
| Directory import | Add and remove organization members and groups from an external directory. | `vaultwarden_ldap_import` |

## Settings

| Setting | Required | What it does |
|---|---|---|
| `VAULTWARDEN_URL` | yes | Address of your Vaultwarden or Bitwarden server. |
| `VAULTWARDEN_CLIENT_ID` | yes | Client id of your account's personal API key. |
| `VAULTWARDEN_CLIENT_SECRET` | yes | Client secret of your account's personal API key. |
| `VAULTWARDEN_MASTER_PASSWORD` | no | Your master password, needed only to read or write decrypted vault items. |
| `VAULTWARDEN_ADMIN_TOKEN` | no | The server's admin token, needed only for instance administration. |
| `VAULTWARDEN_CRYPTO_BACKEND` | no | How items are decrypted: native, the default, or bw_cli to use the Bitwarden command line. |

Transport, port, TLS profile and telemetry settings that every connector shares come from the SDK (`SCION_*` and `MCP_*`; see the scion-sdk documentation). Secrets are never written to logs.

## Development

```bash
scripts/bootstrap.sh
uv run pytest
```

Architecture and the full environment-variable reference are in [`docs/`](docs/).

## License

MIT. See [LICENSE](LICENSE).

"""The one effect mechanism for the generated route surface (R008).

One declared mechanism, applied at import time, instead of hand-editing
hundreds of generated methods:

* every route method whose declared HTTP verb is POST/PUT/PATCH/DELETE gets
  its ``__http_method__`` from the route and an explicit
  :func:`scion_sdk.mcp.destructive.destructive_operation` declaration, so
  its served tool is destructive and gated behind the live caller's
  confirmation;
* every other route method — the conservative default — is declared
  destructive too, EXCEPT the routes in :data:`CLEAN_READ_ROUTES` whose
  responses are provably free of vault content and configuration secrets
  (server version, health, server time, the vault revision timestamp, folder
  and collection names and ids);
* two base-transport methods the checker's suffix match resolves to are
  declared explicitly: ``request`` (the auth-request tools) and
  ``soft_delete_ciphers`` (the trash-move tool's Api method).

The routes in :data:`HAND_REGISTERED_ROUTES` are served as hand-registered
tools instead of generated method tools (see
``vaultwarden_mcp/mcp/_closed_route_tools.py``): the generator cannot give
them a closed named output model, and every one of them either returns
configuration or credential-capable data or writes. The served-surface
facade (``_served_surface.py``) exposes exactly the remaining routes, so the
generated surface and the hand registrations never collide.
"""

from __future__ import annotations

from scion_sdk.mcp.destructive import destructive_operation

from ._routes import ROUTES
from .api_client_base import VaultwardenApiBase
from .api_client_operations import _DOMAIN_CLASSES

#: Row: CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R008
#: The routes whose served tool stays a plain read: a closed allowlist model
#: provably contains no vault content and no configuration secret.
CLEAN_READ_ROUTES: frozenset[str] = frozenset(
    {
        "alive",
        "get_folder",
        "get_folders",
        "get_org_collections",
        "now",
        "revision_date",
        "version",
    }
)

#: Row: CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R011
#: The bulk permanent deletes: the ids travel in the request body.
BULK_PERMANENT_ROUTES: frozenset[str] = frozenset(
    {
        "delete_cipher_selected",
        "delete_cipher_selected_admin",
        "delete_cipher_selected_post",
        "delete_cipher_selected_post_admin",
    }
)

#: Row: CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R011
#: The routes that destroy vault items for good: they bypass the trash, so
#: nothing restores what they remove. Each one needs its own ``permanent``
#: acknowledgement besides the ``confirm`` every write needs. Mapped to what
#: the confirmation prompt says is destroyed.
PERMANENT_ROUTES: dict[str, str] = {
    "admin_delete_organization": "the organization and its whole vault",
    "delete_account": "the account and its whole personal vault",
    "delete_cipher": "this vault item",
    "delete_cipher_admin": "this organization vault item",
    "delete_cipher_post": "this vault item",
    "delete_cipher_post_admin": "this organization vault item",
    "delete_cipher_selected": "the listed vault items",
    "delete_cipher_selected_admin": "the listed organization vault items",
    "delete_cipher_selected_post": "the listed vault items",
    "delete_cipher_selected_post_admin": "the listed organization vault items",
    "delete_user": "the user and their whole personal vault",
    "organizations_delete_organization": "the organization and its whole vault",
    "post_delete_account": "the account and its whole personal vault",
    "post_delete_organization": "the organization and its whole vault",
    "post_delete_recover_token": "the account and its whole personal vault",
    "purge_org_vault": "EVERY item of the organization vault",
    "purge_personal_vault": "EVERY item and folder of the personal vault",
}

#: Row: CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R008
#: The routes served as hand-registered tools (closed named output model, and
#: the destructive confirmation gate unless the route is a clean read). Every
#: other route keeps a generated method tool behind the served-surface facade.
HAND_REGISTERED_ROUTES: frozenset[str] = frozenset(
    {
        "admin_delete_organization",
        "alive",
        "backup_db",
        "bulk_public_keys",
        "bulk_reinvite_members",
        "bulk_restore_members",
        "config",
        "confirm_emergency_access",
        "deauth_user",
        "delete_account",
        "delete_cipher",
        "delete_cipher_admin",
        "delete_cipher_post",
        "delete_cipher_post_admin",
        "delete_cipher_selected",
        "delete_cipher_selected_admin",
        "delete_cipher_selected_post",
        "delete_cipher_selected_post_admin",
        "delete_user",
        "edit_member",
        "email",
        "generate_authenticator",
        "generate_webauthn_challenge",
        "generate_yubikey",
        "get_all_devices",
        "get_api_webauthn",
        "get_attachment",
        "get_auth_requests",
        "get_auth_requests_pending",
        "get_auto_enroll_status",
        "get_billing_metadata",
        "get_billing_warnings",
        "get_cipher",
        "get_cipher_admin",
        "get_cipher_details",
        "get_cipher_events",
        "get_ciphers",
        "get_collection_users",
        "get_contacts",
        "get_device",
        "get_device_verification_settings",
        "get_diagnostics_config",
        "get_diagnostics_http",
        "get_duo",
        "get_email",
        "get_emergency_access",
        "get_folder",
        "get_folders",
        "get_grantees",
        "get_group",
        "get_group_details",
        "get_group_members",
        "get_groups",
        "get_groups_details",
        "get_known_device",
        "get_members",
        "get_org_collection_detail",
        "get_org_collections",
        "get_org_collections_details",
        "get_org_details",
        "get_org_domain_sso_verified",
        "get_org_events",
        "get_org_export",
        "get_org_user_mini_details",
        "get_organization",
        "get_organization_keys",
        "get_organization_public_key",
        "get_plans",
        "get_policy",
        "get_public_keys",
        "get_recover",
        "get_self_host_billing_metadata",
        "get_sends",
        "get_settings_domains",
        "get_tasks",
        "get_twofactor",
        "get_user",
        "get_user_by_mail_json",
        "get_user_collections",
        "get_user_events",
        "get_user_json",
        "get_users_json",
        "get_webauthn",
        "hibp_breach",
        "icon_external",
        "icon_internal",
        "identity_register",
        "initiate_emergency_access",
        "leave_organization",
        "list_policies",
        "list_policies_token",
        "now",
        "organizations_delete_organization",
        "policies_emergency_access",
        "post_delete_account",
        "post_delete_organization",
        "post_delete_recover_token",
        "prevalidate",
        "profile",
        "purge_org_vault",
        "purge_personal_vault",
        "register_finish",
        "register_verification_email",
        "reinvite_member",
        "reject_emergency_access",
        "restore_cipher_selected",
        "restore_cipher_selected_admin",
        "restore_member",
        "restore_member_vnext",
        "revision_date",
        "takeover_emergency_access",
        "test_smtp",
        "verify_otp",
        "version",
        "view_emergency_access",
    }
)

_WRITE_VERBS = frozenset({"POST", "PUT", "PATCH", "DELETE"})


def apply_declarations() -> None:
    """Declare the effect of every generated route method, once, at import."""
    for route in ROUTES:
        method = getattr(_DOMAIN_CLASSES[route.domain], route.name)
        if route.http_method in _WRITE_VERBS:
            # Row: CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R008
            method.__http_method__ = route.http_method
        if route.name not in CLEAN_READ_ROUTES:
            # Row: CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R008
            destructive_operation(method)
    # Row: CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R008
    # The transport can carry any payload, and the auth-request tools resolve
    # to it; declare it so every one of those tools is backed by a declaration.
    destructive_operation(VaultwardenApiBase.request)
    # Row: CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R008
    # The Api method behind vaultwarden_ciphers_move_to_trash (soft remove).
    destructive_operation(VaultwardenApiBase.soft_delete_ciphers)


apply_declarations()

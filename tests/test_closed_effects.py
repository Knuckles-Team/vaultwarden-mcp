"""The served surface's bindings: every tool declares its effect, and every
read carries a closed named output model that drops unlisted upstream fields.
"""

import asyncio
import importlib
import inspect
import json
import pkgutil
import secrets
from unittest.mock import MagicMock

import pytest
from pydantic import BaseModel
from scion_sdk.connector import build_server
from scion_sdk.mcp.destructive import is_declared_destructive

from vaultwarden_mcp.mcp import _closed_models
from vaultwarden_mcp.mcp._closed_models import (
    CipherRef,
    list_schema,
    project_list,
    project_object,
)

HOLLOW_FIELDS = {"id", "name", "uid", "uuid", "title", "label"}
FORBIDDEN_FIELD_WORDS = ("secret", "token", "password", "key", "credential")


@pytest.fixture(scope="module")
def surface():
    """Build the served surface once per worker, exactly the way the check does."""

    async def collect():
        _, mcp = build_server(
            "vaultwarden_mcp",
            command_args=["--transport", "stdio", "--auth-type", "none"],
        )
        return mcp, {tool.name: tool for tool in await mcp.list_tools()}

    return asyncio.run(collect())


def _api_methods() -> dict[str, object]:
    """The checker's method map: public callables of the api package's classes."""
    import vaultwarden_mcp.api as api_pkg

    methods: dict[str, object] = {}
    for module_info in pkgutil.iter_modules(api_pkg.__path__):
        try:
            module = importlib.import_module(f"vaultwarden_mcp.api.{module_info.name}")
        except Exception:
            continue
        for _class_name, cls in inspect.getmembers(module, inspect.isclass):
            if cls.__module__ != module.__name__:
                continue
            for method_name, fn in vars(cls).items():
                if callable(fn) and not method_name.startswith("_"):
                    methods.setdefault(method_name, fn)
    return methods


def _inline_defs(schema: dict) -> dict:
    """Mirror fastmcp's ``$defs`` inlining so served schemas compare equal."""
    defs = schema.get("$defs", {})

    def walk(node):
        if isinstance(node, dict):
            if "$ref" in node:
                target = defs.get(node["$ref"].rsplit("/", 1)[-1], {})
                merged = {k: walk(v) for k, v in node.items() if k != "$ref"}
                return {**walk(target), **merged} if merged else walk(target)
            return {k: walk(v) for k, v in node.items() if k != "$defs"}
        if isinstance(node, list):
            return [walk(item) for item in node]
        return node

    return walk(schema)


def _closed_schemas() -> set[str]:
    """Every closed named model schema and its list envelope, as JSON keys."""
    schemas: set[str] = set()
    for _name, obj in inspect.getmembers(_closed_models, inspect.isclass):
        if not issubclass(obj, BaseModel) or obj.__module__ != _closed_models.__name__:
            continue
        for schema in (obj.model_json_schema(), list_schema(obj)):
            schemas.add(json.dumps(_inline_defs(schema), sort_keys=True))
    return schemas


#: The explicit tool-to-effect table over ALL served tools: (read_only_hint,
#: destructive_hint). The enumeration test fails for any served tool this
#: table does not name, and for any annotation that drifts from it.
EFFECT_TABLE: dict[str, tuple[bool | None, bool | None]] = {
    "vaultwarden_accounts_post_api_key": (False, True),
    "vaultwarden_accounts_post_prelogin": (False, True),
    "vaultwarden_accounts_rotate_api_key": (False, True),
    "vaultwarden_activate_authenticator": (False, True),
    "vaultwarden_activate_authenticator_put": (False, True),
    "vaultwarden_activate_duo": (False, True),
    "vaultwarden_activate_duo_put": (False, True),
    "vaultwarden_activate_webauthn": (False, True),
    "vaultwarden_activate_webauthn_put": (False, True),
    "vaultwarden_activate_yubikey": (False, True),
    "vaultwarden_activate_yubikey_put": (False, True),
    "vaultwarden_admin_delete_organization": (False, True),
    "vaultwarden_alive": (True, None),
    "vaultwarden_approve_emergency_access": (False, True),
    "vaultwarden_archive_cipher_put": (False, True),
    "vaultwarden_archive_cipher_selected": (False, True),
    "vaultwarden_backup_db": (False, True),
    "vaultwarden_bulk_confirm_invite": (False, True),
    "vaultwarden_bulk_delete_groups": (False, True),
    "vaultwarden_bulk_delete_member": (False, True),
    "vaultwarden_bulk_delete_organization_collections": (False, True),
    "vaultwarden_bulk_public_keys": (False, True),
    "vaultwarden_bulk_reinvite_members": (False, True),
    "vaultwarden_bulk_restore_members": (False, True),
    "vaultwarden_bulk_revoke_members": (False, True),
    "vaultwarden_ciphers_create_item": (False, True),
    "vaultwarden_ciphers_edit_item": (False, True),
    "vaultwarden_ciphers_get_item": (False, True),
    "vaultwarden_ciphers_list_items": (False, True),
    "vaultwarden_ciphers_move_to_trash": (False, True),
    "vaultwarden_config": (False, True),
    "vaultwarden_confirm_emergency_access": (False, True),
    "vaultwarden_confirm_invite": (False, True),
    "vaultwarden_create_organization": (False, True),
    "vaultwarden_deauth_user": (False, True),
    "vaultwarden_delete_account": (False, True),
    "vaultwarden_delete_attachment": (False, True),
    "vaultwarden_delete_attachment_admin": (False, True),
    "vaultwarden_delete_attachment_post": (False, True),
    "vaultwarden_delete_attachment_post_admin": (False, True),
    "vaultwarden_delete_cipher": (False, True),
    "vaultwarden_delete_cipher_admin": (False, True),
    "vaultwarden_delete_cipher_post": (False, True),
    "vaultwarden_delete_cipher_post_admin": (False, True),
    "vaultwarden_delete_cipher_put": (False, True),
    "vaultwarden_delete_cipher_put_admin": (False, True),
    "vaultwarden_delete_cipher_selected": (False, True),
    "vaultwarden_delete_cipher_selected_admin": (False, True),
    "vaultwarden_delete_cipher_selected_post": (False, True),
    "vaultwarden_delete_cipher_selected_post_admin": (False, True),
    "vaultwarden_delete_cipher_selected_put": (False, True),
    "vaultwarden_delete_cipher_selected_put_admin": (False, True),
    "vaultwarden_delete_config": (False, True),
    "vaultwarden_delete_emergency_access": (False, True),
    "vaultwarden_delete_folder": (False, True),
    "vaultwarden_delete_folder_post": (False, True),
    "vaultwarden_delete_group": (False, True),
    "vaultwarden_delete_member": (False, True),
    "vaultwarden_delete_organization_collection": (False, True),
    "vaultwarden_delete_send": (False, True),
    "vaultwarden_delete_sso_user": (False, True),
    "vaultwarden_delete_user": (False, True),
    "vaultwarden_delete_webauthn": (False, True),
    "vaultwarden_disable_authenticator": (False, True),
    "vaultwarden_disable_twofactor": (False, True),
    "vaultwarden_disable_twofactor_put": (False, True),
    "vaultwarden_disable_user": (False, True),
    "vaultwarden_download_send": (False, True),
    "vaultwarden_edit_member": (False, True),
    "vaultwarden_email": (False, True),
    "vaultwarden_emergency_access_accept_invite": (False, True),
    "vaultwarden_emergency_access_send_invite": (False, True),
    "vaultwarden_enable_user": (False, True),
    "vaultwarden_folders_create_folder": (False, True),
    "vaultwarden_folders_list_folders": (True, None),
    "vaultwarden_generate_authenticator": (False, True),
    "vaultwarden_generate_webauthn_challenge": (False, True),
    "vaultwarden_generate_yubikey": (False, True),
    "vaultwarden_get_all_devices": (False, True),
    "vaultwarden_get_api_webauthn": (False, True),
    "vaultwarden_get_attachment": (False, True),
    "vaultwarden_get_auth_request": (False, True),
    "vaultwarden_get_auth_request_response": (False, True),
    "vaultwarden_get_auth_requests": (False, True),
    "vaultwarden_get_auth_requests_pending": (False, True),
    "vaultwarden_get_auto_enroll_status": (False, True),
    "vaultwarden_get_billing_metadata": (False, True),
    "vaultwarden_get_billing_warnings": (False, True),
    "vaultwarden_get_cipher": (False, True),
    "vaultwarden_get_cipher_admin": (False, True),
    "vaultwarden_get_cipher_details": (False, True),
    "vaultwarden_get_cipher_events": (False, True),
    "vaultwarden_get_ciphers": (False, True),
    "vaultwarden_get_collection_users": (False, True),
    "vaultwarden_get_contacts": (False, True),
    "vaultwarden_get_device": (False, True),
    "vaultwarden_get_device_verification_settings": (False, True),
    "vaultwarden_get_diagnostics_config": (False, True),
    "vaultwarden_get_diagnostics_http": (False, True),
    "vaultwarden_get_dummy_master_password_policy": (False, True),
    "vaultwarden_get_duo": (False, True),
    "vaultwarden_get_email": (False, True),
    "vaultwarden_get_emergency_access": (False, True),
    "vaultwarden_get_folder": (True, None),
    "vaultwarden_get_folders": (True, None),
    "vaultwarden_get_grantees": (False, True),
    "vaultwarden_get_group": (False, True),
    "vaultwarden_get_group_details": (False, True),
    "vaultwarden_get_group_members": (False, True),
    "vaultwarden_get_groups": (False, True),
    "vaultwarden_get_groups_details": (False, True),
    "vaultwarden_get_known_device": (False, True),
    "vaultwarden_get_master_password_policy": (False, True),
    "vaultwarden_get_members": (False, True),
    "vaultwarden_get_org_collection_detail": (False, True),
    "vaultwarden_get_org_collections": (True, None),
    "vaultwarden_get_org_collections_details": (False, True),
    "vaultwarden_get_org_details": (False, True),
    "vaultwarden_get_org_domain_sso_verified": (False, True),
    "vaultwarden_get_org_events": (False, True),
    "vaultwarden_get_org_export": (False, True),
    "vaultwarden_get_org_user_mini_details": (False, True),
    "vaultwarden_get_organization": (False, True),
    "vaultwarden_get_organization_keys": (False, True),
    "vaultwarden_get_organization_public_key": (False, True),
    "vaultwarden_get_plans": (False, True),
    "vaultwarden_get_policy": (False, True),
    "vaultwarden_get_public_keys": (False, True),
    "vaultwarden_get_recover": (False, True),
    "vaultwarden_get_reset_password_details": (False, True),
    "vaultwarden_get_self_host_billing_metadata": (False, True),
    "vaultwarden_get_send": (False, True),
    "vaultwarden_get_sends": (False, True),
    "vaultwarden_get_settings_domains": (False, True),
    "vaultwarden_get_tasks": (False, True),
    "vaultwarden_get_twofactor": (False, True),
    "vaultwarden_get_user": (False, True),
    "vaultwarden_get_user_by_mail_json": (False, True),
    "vaultwarden_get_user_collections": (False, True),
    "vaultwarden_get_user_events": (False, True),
    "vaultwarden_get_user_json": (False, True),
    "vaultwarden_get_users_json": (False, True),
    "vaultwarden_get_webauthn": (False, True),
    "vaultwarden_hibp_breach": (False, True),
    "vaultwarden_icon_external": (False, True),
    "vaultwarden_icon_internal": (False, True),
    "vaultwarden_identity_post_prelogin": (False, True),
    "vaultwarden_identity_register": (False, True),
    "vaultwarden_initiate_emergency_access": (False, True),
    "vaultwarden_invite_user": (False, True),
    "vaultwarden_ldap_import": (False, True),
    "vaultwarden_leave_organization": (False, True),
    "vaultwarden_list_policies": (False, True),
    "vaultwarden_list_policies_token": (False, True),
    "vaultwarden_maintenance_apply_deduplication": (False, True),
    "vaultwarden_maintenance_generate_password": (False, True),
    "vaultwarden_maintenance_plan_deduplication": (True, None),
    "vaultwarden_maintenance_rotate_password": (False, True),
    "vaultwarden_metadata_backfeed": (True, None),
    "vaultwarden_metadata_snapshot": (True, None),
    "vaultwarden_move_cipher_selected": (False, True),
    "vaultwarden_move_cipher_selected_put": (False, True),
    "vaultwarden_now": (True, None),
    "vaultwarden_organizations_accept_invite": (False, True),
    "vaultwarden_organizations_delete_organization": (False, True),
    "vaultwarden_organizations_post_api_key": (False, True),
    "vaultwarden_organizations_rotate_api_key": (False, True),
    "vaultwarden_organizations_send_invite": (False, True),
    "vaultwarden_password_emergency_access": (False, True),
    "vaultwarden_password_hint": (False, True),
    "vaultwarden_policies_emergency_access": (False, True),
    "vaultwarden_post_access": (False, True),
    "vaultwarden_post_access_file": (False, True),
    "vaultwarden_post_access_file_legacy": (False, True),
    "vaultwarden_post_access_legacy": (False, True),
    "vaultwarden_post_attachment": (False, True),
    "vaultwarden_post_attachment_admin": (False, True),
    "vaultwarden_post_attachment_share": (False, True),
    "vaultwarden_post_attachment_v2": (False, True),
    "vaultwarden_post_attachment_v2_data": (False, True),
    "vaultwarden_post_auth_request": (False, True),
    "vaultwarden_post_bulk_access_collections": (False, True),
    "vaultwarden_post_bulk_collections": (False, True),
    "vaultwarden_post_cipher": (False, True),
    "vaultwarden_post_cipher_admin": (False, True),
    "vaultwarden_post_cipher_partial": (False, True),
    "vaultwarden_post_cipher_share": (False, True),
    "vaultwarden_post_ciphers": (False, True),
    "vaultwarden_post_ciphers_admin": (False, True),
    "vaultwarden_post_ciphers_create": (False, True),
    "vaultwarden_post_ciphers_import": (False, True),
    "vaultwarden_post_clear_device_token": (False, True),
    "vaultwarden_post_collections2_update": (False, True),
    "vaultwarden_post_collections_admin": (False, True),
    "vaultwarden_post_collections_update": (False, True),
    "vaultwarden_post_config": (False, True),
    "vaultwarden_post_delete_account": (False, True),
    "vaultwarden_post_delete_emergency_access": (False, True),
    "vaultwarden_post_delete_group": (False, True),
    "vaultwarden_post_delete_group_member": (False, True),
    "vaultwarden_post_delete_organization": (False, True),
    "vaultwarden_post_delete_recover": (False, True),
    "vaultwarden_post_delete_recover_token": (False, True),
    "vaultwarden_post_device_token": (False, True),
    "vaultwarden_post_email": (False, True),
    "vaultwarden_post_email_token": (False, True),
    "vaultwarden_post_emergency_access": (False, True),
    "vaultwarden_post_events_collect": (False, True),
    "vaultwarden_post_folder": (False, True),
    "vaultwarden_post_folders": (False, True),
    "vaultwarden_post_group": (False, True),
    "vaultwarden_post_groups": (False, True),
    "vaultwarden_post_kdf": (False, True),
    "vaultwarden_post_keys": (False, True),
    "vaultwarden_post_org_import": (False, True),
    "vaultwarden_post_org_keys": (False, True),
    "vaultwarden_post_organization": (False, True),
    "vaultwarden_post_organization_collection_delete": (False, True),
    "vaultwarden_post_organization_collection_update": (False, True),
    "vaultwarden_post_organization_collections": (False, True),
    "vaultwarden_post_password": (False, True),
    "vaultwarden_post_profile": (False, True),
    "vaultwarden_post_rotatekey": (False, True),
    "vaultwarden_post_send": (False, True),
    "vaultwarden_post_send_file": (False, True),
    "vaultwarden_post_send_file_v2": (False, True),
    "vaultwarden_post_send_file_v2_data": (False, True),
    "vaultwarden_post_set_password": (False, True),
    "vaultwarden_post_settings_domains": (False, True),
    "vaultwarden_post_sstamp": (False, True),
    "vaultwarden_post_verify_email": (False, True),
    "vaultwarden_post_verify_email_token": (False, True),
    "vaultwarden_prelogin_password": (False, True),
    "vaultwarden_prevalidate": (False, True),
    "vaultwarden_profile": (False, True),
    "vaultwarden_purge_org_vault": (False, True),
    "vaultwarden_purge_personal_vault": (False, True),
    "vaultwarden_put_auth_request": (False, True),
    "vaultwarden_put_avatar": (False, True),
    "vaultwarden_put_cipher": (False, True),
    "vaultwarden_put_cipher_admin": (False, True),
    "vaultwarden_put_cipher_partial": (False, True),
    "vaultwarden_put_cipher_share": (False, True),
    "vaultwarden_put_cipher_share_selected": (False, True),
    "vaultwarden_put_clear_device_token": (False, True),
    "vaultwarden_put_collections2_update": (False, True),
    "vaultwarden_put_collections_admin": (False, True),
    "vaultwarden_put_collections_update": (False, True),
    "vaultwarden_put_device_token": (False, True),
    "vaultwarden_put_emergency_access": (False, True),
    "vaultwarden_put_folder": (False, True),
    "vaultwarden_put_group": (False, True),
    "vaultwarden_put_group_members": (False, True),
    "vaultwarden_put_member": (False, True),
    "vaultwarden_put_organization": (False, True),
    "vaultwarden_put_organization_collection_update": (False, True),
    "vaultwarden_put_policy": (False, True),
    "vaultwarden_put_policy_vnext": (False, True),
    "vaultwarden_put_profile": (False, True),
    "vaultwarden_put_recover_account": (False, True),
    "vaultwarden_put_remove_password": (False, True),
    "vaultwarden_put_reset_password": (False, True),
    "vaultwarden_put_reset_password_enrollment": (False, True),
    "vaultwarden_put_send": (False, True),
    "vaultwarden_put_settings_domains": (False, True),
    "vaultwarden_register_finish": (False, True),
    "vaultwarden_register_verification_email": (False, True),
    "vaultwarden_reinvite_member": (False, True),
    "vaultwarden_reject_emergency_access": (False, True),
    "vaultwarden_remove_2fa": (False, True),
    "vaultwarden_request_otp": (False, True),
    "vaultwarden_resend_invite": (False, True),
    "vaultwarden_resend_user_invite": (False, True),
    "vaultwarden_restore_cipher_put": (False, True),
    "vaultwarden_restore_cipher_put_admin": (False, True),
    "vaultwarden_restore_cipher_selected": (False, True),
    "vaultwarden_restore_cipher_selected_admin": (False, True),
    "vaultwarden_restore_member": (False, True),
    "vaultwarden_restore_member_vnext": (False, True),
    "vaultwarden_revision_date": (True, None),
    "vaultwarden_revoke_member": (False, True),
    "vaultwarden_send_email": (False, True),
    "vaultwarden_send_email_login": (False, True),
    "vaultwarden_sync": (False, True),
    "vaultwarden_takeover_emergency_access": (False, True),
    "vaultwarden_test_smtp": (False, True),
    "vaultwarden_unarchive_cipher_put": (False, True),
    "vaultwarden_unarchive_cipher_selected": (False, True),
    "vaultwarden_update_membership_type": (False, True),
    "vaultwarden_update_revision_users": (False, True),
    "vaultwarden_verify_otp": (False, True),
    "vaultwarden_verify_password": (False, True),
    "vaultwarden_version": (True, None),
    "vaultwarden_view_emergency_access": (False, True),
}


# spec: CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R008
async def test_every_served_tool_declares_its_effect(surface):
    _mcp, served = surface
    assert set(EFFECT_TABLE) == set(served), (
        f"undeclared tools: {sorted(set(served) - set(EFFECT_TABLE))}; "
        f"table-only: {sorted(set(EFFECT_TABLE) - set(served))}"
    )
    methods = _api_methods()
    for tool, t in sorted(served.items()):
        read_only, destructive = EFFECT_TABLE[tool]
        ann = t.annotations
        assert ann is not None, f"{tool}: no annotations (no declared effect)"
        assert ann.read_only_hint is read_only, f"{tool}: read_only_hint drifted"
        assert ann.destructive_hint is destructive, f"{tool}: destructive_hint drifted"
        if destructive is not True:
            continue
        assert "confirm" in t.parameters.get("properties", {}), (
            f"{tool}: destructive tool without an explicit confirm gate"
        )
        meth = next(
            (mn for mn in methods if tool.endswith("_" + mn) or tool == mn), None
        )
        if meth is not None:
            assert is_declared_destructive(methods[meth]), (
                f"{tool}: Api.{meth} has no explicit @destructive_operation declaration"
            )


# spec: CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R008
async def test_no_served_tool_is_read_only_and_destructive(surface):
    """No served tool may carry both hints.

    Under the MCP spec ``destructiveHint`` means nothing while
    ``readOnlyHint`` is true: a value-bearing read annotated read-only is
    served as a plain read and never prompts, so the contradiction would
    hide the gate behind a read-only lie.
    """
    _mcp, served = surface
    for tool, t in sorted(served.items()):
        ann = t.annotations
        assert ann is not None, f"{tool}: no annotations (no declared effect)"
        assert not (
            ann.read_only_hint is True and ann.destructive_hint is True
        ), (
            f"{tool}: served read_only_hint True AND destructive_hint True "
            "(contradictory: destructive means nothing when read-only; a "
            "value-bearing read must be read_only_hint False + "
            "destructive_hint True)"
        )


# spec: CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R008
async def test_conflict_reads_are_destructive_and_refuse_without_confirm(
    surface, monkeypatch
):
    """The value-bearing reads are served destructive-only and refuse the
    unconfirmed call before any vault access."""
    import vaultwarden_mcp.mcp._closed_route_tools as route_tools
    import vaultwarden_mcp.mcp.mcp_ciphers as ciphers_tools
    import vaultwarden_mcp.mcp.mcp_maintenance as maintenance_tools

    _mcp, served = surface
    closed = _closed_schemas()

    conflict_reads = sorted(
        f"vaultwarden_{entry.route}"
        for entry in route_tools.CLOSED_ROUTE_TOOLS
        if entry.mode == "conflict_read"
    )
    hand_value_tools = [
        "vaultwarden_ciphers_list_items",
        "vaultwarden_ciphers_get_item",
        "vaultwarden_ciphers_edit_item",
        "vaultwarden_maintenance_apply_deduplication",
    ]
    assert len(conflict_reads) == 60, (
        f"the conflict-read set moved: {len(conflict_reads)} route tools"
    )
    targets = conflict_reads + hand_value_tools

    for tool in targets:
        ann = served[tool].annotations
        assert (ann.read_only_hint, ann.destructive_hint) == (False, True), (
            f"{tool}: a value-bearing read must be served exactly "
            f"read_only_hint False + destructive_hint True, got "
            f"({ann.read_only_hint}, {ann.destructive_hint})"
        )
        schema = served[tool].output_schema or {}
        assert json.dumps(_inline_defs(schema), sort_keys=True) in closed, (
            f"{tool}: the destructive read lost its closed named output model"
        )

    def _no_client():
        raise AssertionError(
            "an unconfirmed conflict read reached the API client"
        )

    def _no_crypto():
        raise AssertionError(
            "an unconfirmed conflict read reached the crypto backend"
        )

    monkeypatch.setattr(route_tools, "get_client", _no_client)
    monkeypatch.setattr(ciphers_tools, "get_vault_crypto", _no_crypto)
    monkeypatch.setattr(maintenance_tools, "get_vault_crypto", _no_crypto)

    for tool in conflict_reads:
        result = await served[tool].fn(confirm=False, ctx=None)
        assert result["cancelled"] is True, (
            f"{tool}: the unconfirmed call was not refused: {result!r}"
        )
        assert result["operation"] == tool, (
            f"{tool}: the refusal names another operation: {result!r}"
        )

    for tool in (
        "vaultwarden_ciphers_list_items",
        "vaultwarden_ciphers_get_item",
        "vaultwarden_ciphers_edit_item",
    ):
        result = await served[tool].fn(confirm=False, ctx=None)
        assert result["cancelled"] is True, (
            f"{tool}: the unconfirmed call was not refused: {result!r}"
        )
        assert result["operation"] == tool, (
            f"{tool}: the refusal names another operation: {result!r}"
        )

    client = MagicMock()
    result = await served["vaultwarden_maintenance_apply_deduplication"].fn(
        include_org=False, confirm=False, client=client, ctx=None
    )
    assert result["confirm_required"] is True, (
        f"vaultwarden_maintenance_apply_deduplication: the unconfirmed call "
        f"was not refused: {result!r}"
    )
    assert client.mock_calls == [], (
        f"vaultwarden_maintenance_apply_deduplication: the unconfirmed call "
        f"reached the client: {client.mock_calls!r}"
    )


# spec: CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R008
async def test_read_tools_carry_closed_named_models(surface):
    _mcp, served = surface
    closed = _closed_schemas()
    for tool, t in sorted(served.items()):
        ann = t.annotations
        if not (ann and ann.read_only_hint is True):
            continue
        schema = t.output_schema or {}
        props = schema.get("properties") or schema.get("$defs")
        assert props, f"{tool}: read tool without a closed named output model"
        assert schema.get("additionalProperties") is not True, (
            f"{tool}: output_schema allows unlisted fields"
        )
        assert json.dumps(_inline_defs(schema), sort_keys=True) in closed, (
            f"{tool}: output_schema is not a closed named model"
        )
        top = set(schema.get("properties") or {})
        assert not (top and top <= HOLLOW_FIELDS), (
            f"{tool}: hollow read model {sorted(top)}"
        )


# spec: CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R008
async def test_models_drop_unlisted_upstream_fields(surface, monkeypatch):
    for _name, obj in inspect.getmembers(_closed_models, inspect.isclass):
        if not issubclass(obj, BaseModel) or obj.__module__ != _closed_models.__name__:
            continue
        for field in obj.model_fields:
            lowered = field.lower()
            assert not any(
                lowered == word or lowered.startswith(word + "_")
                for word in FORBIDDEN_FIELD_WORDS
            ), f"{obj.__name__}.{field} names a secret-bearing identifier"

    minted = secrets.token_hex(16)
    raw = {
        "id": "c1",
        "type": 1,
        "revisionDate": "2026-01-01T00:00:00Z",
        "password": f"leak-{minted}",
        "api_key": f"leak-{minted}",
        "session_token": f"leak-{minted}",
        "secret": f"leak-{minted}",
        "notes": f"leak-{minted}",
        "login": {"username": f"leak-{minted}", "password": f"leak-{minted}"},
    }
    projected = project_object(CipherRef, raw)
    assert projected == {
        "id": "c1",
        "type": 1,
        "revisionDate": "2026-01-01T00:00:00Z",
    }
    assert minted not in str(projected)
    listed = project_list(CipherRef, {"data": [raw]})
    assert listed == {"data": [projected]}
    assert minted not in str(listed)

    # The served tool drops the same extras: a raw upstream dict through one
    # modeled tool must never reach the caller.
    import vaultwarden_mcp.mcp._closed_route_tools as route_tools

    client = MagicMock()
    client.get_cipher.return_value = raw
    monkeypatch.setattr(route_tools, "get_client", lambda: client)

    _mcp, served = surface
    result = await served["vaultwarden_get_cipher"].fn(cipher_id="c1", confirm=True)
    assert result == projected
    assert minted not in str(result)

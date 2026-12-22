"""Hand-registered replacements for the route tools the generator cannot close.

Row: CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R008

Every route in :data:`vaultwarden_mcp.api._effects.HAND_REGISTERED_ROUTES`
is served by a tool registered here instead of by the SDK's generated method
tool, because a generated tool can never carry a closed named output model
(the SDK's parameter builder keeps only plain dict/list return hints) or a
second acknowledgement. Each tool here serves one of four declared modes:

* **clean read** (``CLEAN_READ_ROUTES``): ``readOnlyHint: True``, a closed
  named output model, no confirmation gate — the response is provably free
  of vault content and configuration secrets;
* **conflict read** (a GET route the fleet flagged): a value-bearing read —
  the response can carry credentials or configuration — served
  ``readOnlyHint: False`` with ``destructiveHint: True``. Under the MCP spec
  ``destructiveHint`` means nothing while ``readOnlyHint`` is true, so a
  value-bearing read that stays annotated read-only is served as a plain
  read and never prompts; these tools are destructive by the served-effect
  rule for value-bearing tools. They keep an explicit ``confirm`` gate
  through :func:`scion_sdk.mcp.destructive.guard_destructive` and a closed
  named output model projected in the body, so a new upstream field cannot
  leak;
* **conflict write** (a write-verb route the fleet flagged):
  ``readOnlyHint: False``, ``destructiveHint: True``, the same ``confirm``
  gate, and the raw response — a destructive tool, so no closed read model
  is claimed for it;
* **permanent write** (``PERMANENT_ROUTES``): a conflict write that destroys
  vault items for good, past the trash. It also needs ``permanent=true``,
  which neither ``confirm`` nor the operator's unattended setting replaces,
  and its prompt says that nothing restores the items.

Every tool calls the real client method by name, so the
``@destructive_operation`` declarations in ``vaultwarden_mcp.api._effects``
stay the single declaration point for the Api methods. The input schema
mirrors the generated tools' parameter for parameter (the manifest's
parameters, then ``confirm`` and the injected MCP ``ctx`` when gated).

The generated surface (``vaultwarden_mcp/api/_served_surface.py``) serves
exactly the remaining routes, so no tool name collides.
"""

from __future__ import annotations

import inspect
from dataclasses import dataclass
from typing import Any

from fastmcp import Context, FastMCP
from pydantic import BaseModel
from scion_sdk.mcp.concurrency import run_blocking
from scion_sdk.mcp.destructive import guard_destructive
from scion_sdk.mcp.method_tools import GATED_TAG, GRANULAR_TAG, OPERATION_TAG

from ..api._effects import (
    BULK_PERMANENT_ROUTES,
    CLEAN_READ_ROUTES,
    HAND_REGISTERED_ROUTES,
    PERMANENT_ROUTES,
)
from ..api._operation_manifest import OPERATIONS
from ..api._routes import ROUTES
from ..api.api_client_base import VaultwardenApiError
from ..auth import get_client
from ._closed_models import (
    AdminUserMeta,
    AttachmentRef,
    AuthRequestRef,
    AutoEnrollStatus,
    BillingMeta,
    BillingWarnings,
    CipherRef,
    CollectionAccessRef,
    CollectionRef,
    DeviceMeta,
    DeviceVerificationSettings,
    DiagnosticsConfigInfo,
    DiagnosticsHttpInfo,
    EmergencyAccessRef,
    EquivalentDomainSettings,
    EventRef,
    FolderRef,
    GroupRef,
    HibpBreachStatus,
    IconStatus,
    KeyEnvelopeStatus,
    KnownDeviceStatus,
    MemberMeta,
    ObjectRef,
    OrganizationMeta,
    OrgExportStatus,
    PlanRef,
    PolicyMeta,
    ProfileMeta,
    RevisionDateInfo,
    SendRef,
    ServerConfigInfo,
    ServerHealth,
    ServerTime,
    SsoPrevalidateStatus,
    TwoFactorRef,
    VerifiedSsoDomainRef,
    VersionInfo,
    list_schema,
)
from ._reply_adapters import shape_reply

_ROUTE_BY_NAME = {route.name: route for route in ROUTES}
_MANIFEST_BY_METHOD = {entry["method"]: entry for entry in OPERATIONS}
_WRITE_MODES = frozenset({"conflict_write", "permanent_write"})


@dataclass(frozen=True)
class ClosedRouteTool:
    """One hand-registered route tool: its route, output model and shape."""

    route: str
    model: type[BaseModel]
    shape: str

    @property
    def domain(self) -> str:
        """The route's domain, kept as the served tool tag."""
        return _ROUTE_BY_NAME[self.route].domain

    @property
    def mode(self) -> str:
        """``clean_read`` / ``conflict_read`` / ``conflict_write`` / ``permanent_write``."""
        if self.route in PERMANENT_ROUTES:
            return "permanent_write"
        if self.route in CLEAN_READ_ROUTES:
            return "clean_read"
        if _ROUTE_BY_NAME[self.route].http_method == "GET":
            return "conflict_read"
        return "conflict_write"


#: Row: CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R008
#: The explicit route-to-output-model table over every hand-registered route.
#: The bound enumeration test asserts this table against the served surface.
CLOSED_ROUTE_TOOLS: tuple[ClosedRouteTool, ...] = (
    ClosedRouteTool("admin_delete_organization", ObjectRef, "object"),
    ClosedRouteTool("alive", ServerHealth, "object"),
    ClosedRouteTool("backup_db", ObjectRef, "object"),
    ClosedRouteTool("bulk_public_keys", ObjectRef, "object"),
    ClosedRouteTool("bulk_reinvite_members", ObjectRef, "object"),
    ClosedRouteTool("bulk_restore_members", ObjectRef, "object"),
    ClosedRouteTool("config", ServerConfigInfo, "object"),
    ClosedRouteTool("confirm_emergency_access", ObjectRef, "object"),
    ClosedRouteTool("deauth_user", ObjectRef, "object"),
    ClosedRouteTool("delete_account", ObjectRef, "object"),
    ClosedRouteTool("delete_cipher", ObjectRef, "object"),
    ClosedRouteTool("delete_cipher_admin", ObjectRef, "object"),
    ClosedRouteTool("delete_cipher_post", ObjectRef, "object"),
    ClosedRouteTool("delete_cipher_post_admin", ObjectRef, "object"),
    ClosedRouteTool("delete_cipher_selected", ObjectRef, "object"),
    ClosedRouteTool("delete_cipher_selected_admin", ObjectRef, "object"),
    ClosedRouteTool("delete_cipher_selected_post", ObjectRef, "object"),
    ClosedRouteTool("delete_cipher_selected_post_admin", ObjectRef, "object"),
    ClosedRouteTool("delete_user", ObjectRef, "object"),
    ClosedRouteTool("edit_member", ObjectRef, "object"),
    ClosedRouteTool("email", ObjectRef, "object"),
    ClosedRouteTool("generate_authenticator", ObjectRef, "object"),
    ClosedRouteTool("generate_webauthn_challenge", ObjectRef, "object"),
    ClosedRouteTool("generate_yubikey", ObjectRef, "object"),
    ClosedRouteTool("get_all_devices", DeviceMeta, "list"),
    ClosedRouteTool("get_api_webauthn", ObjectRef, "list"),
    ClosedRouteTool("get_attachment", AttachmentRef, "object"),
    ClosedRouteTool("get_auth_requests", AuthRequestRef, "list"),
    ClosedRouteTool("get_auth_requests_pending", AuthRequestRef, "list"),
    ClosedRouteTool("get_auto_enroll_status", AutoEnrollStatus, "object"),
    ClosedRouteTool("get_billing_metadata", ObjectRef, "list"),
    ClosedRouteTool("get_billing_warnings", BillingWarnings, "object"),
    ClosedRouteTool("get_cipher", CipherRef, "object"),
    ClosedRouteTool("get_cipher_admin", CipherRef, "object"),
    ClosedRouteTool("get_cipher_details", CipherRef, "object"),
    ClosedRouteTool("get_cipher_events", EventRef, "list"),
    ClosedRouteTool("get_ciphers", CipherRef, "list"),
    ClosedRouteTool("get_collection_users", CollectionAccessRef, "list"),
    ClosedRouteTool("get_contacts", EmergencyAccessRef, "list"),
    ClosedRouteTool("get_device", DeviceMeta, "object"),
    ClosedRouteTool(
        "get_device_verification_settings", DeviceVerificationSettings, "object"
    ),
    ClosedRouteTool("get_diagnostics_config", DiagnosticsConfigInfo, "object"),
    ClosedRouteTool("get_diagnostics_http", DiagnosticsHttpInfo, "object"),
    ClosedRouteTool("get_duo", ObjectRef, "object"),
    ClosedRouteTool("get_email", ObjectRef, "object"),
    ClosedRouteTool("get_emergency_access", EmergencyAccessRef, "object"),
    ClosedRouteTool("get_folder", FolderRef, "object"),
    ClosedRouteTool("get_folders", FolderRef, "list"),
    ClosedRouteTool("get_grantees", EmergencyAccessRef, "list"),
    ClosedRouteTool("get_group", GroupRef, "object"),
    ClosedRouteTool("get_group_details", GroupRef, "object"),
    ClosedRouteTool("get_group_members", ObjectRef, "list"),
    ClosedRouteTool("get_groups", GroupRef, "list"),
    ClosedRouteTool("get_groups_details", GroupRef, "list"),
    ClosedRouteTool("get_known_device", KnownDeviceStatus, "object"),
    ClosedRouteTool("get_members", MemberMeta, "list"),
    ClosedRouteTool("get_org_collection_detail", CollectionRef, "object"),
    ClosedRouteTool("get_org_collections", CollectionRef, "list"),
    ClosedRouteTool("get_org_collections_details", CollectionRef, "list"),
    ClosedRouteTool("get_org_details", CipherRef, "list"),
    ClosedRouteTool("get_org_domain_sso_verified", VerifiedSsoDomainRef, "list"),
    ClosedRouteTool("get_org_events", EventRef, "list"),
    ClosedRouteTool("get_org_export", OrgExportStatus, "object"),
    ClosedRouteTool("get_org_user_mini_details", MemberMeta, "list"),
    ClosedRouteTool("get_organization", OrganizationMeta, "object"),
    ClosedRouteTool("get_organization_keys", KeyEnvelopeStatus, "object"),
    ClosedRouteTool("get_organization_public_key", KeyEnvelopeStatus, "object"),
    ClosedRouteTool("get_plans", PlanRef, "list"),
    ClosedRouteTool("get_policy", PolicyMeta, "object"),
    ClosedRouteTool("get_public_keys", KeyEnvelopeStatus, "object"),
    ClosedRouteTool("get_recover", ObjectRef, "object"),
    ClosedRouteTool("get_self_host_billing_metadata", BillingMeta, "object"),
    ClosedRouteTool("get_sends", SendRef, "list"),
    ClosedRouteTool("get_settings_domains", EquivalentDomainSettings, "object"),
    ClosedRouteTool("get_tasks", ObjectRef, "list"),
    ClosedRouteTool("get_twofactor", TwoFactorRef, "list"),
    ClosedRouteTool("get_user", MemberMeta, "object"),
    ClosedRouteTool("get_user_by_mail_json", AdminUserMeta, "object"),
    ClosedRouteTool("get_user_collections", CollectionRef, "list"),
    ClosedRouteTool("get_user_events", EventRef, "list"),
    ClosedRouteTool("get_user_json", AdminUserMeta, "object"),
    ClosedRouteTool("get_users_json", AdminUserMeta, "list"),
    ClosedRouteTool("get_webauthn", ObjectRef, "object"),
    ClosedRouteTool("hibp_breach", HibpBreachStatus, "object"),
    ClosedRouteTool("icon_external", IconStatus, "object"),
    ClosedRouteTool("icon_internal", IconStatus, "object"),
    ClosedRouteTool("identity_register", ObjectRef, "object"),
    ClosedRouteTool("initiate_emergency_access", ObjectRef, "object"),
    ClosedRouteTool("leave_organization", ObjectRef, "object"),
    ClosedRouteTool("list_policies", PolicyMeta, "list"),
    ClosedRouteTool("list_policies_token", PolicyMeta, "list"),
    ClosedRouteTool("now", ServerTime, "object"),
    ClosedRouteTool("organizations_delete_organization", ObjectRef, "object"),
    ClosedRouteTool("policies_emergency_access", PolicyMeta, "list"),
    ClosedRouteTool("post_delete_account", ObjectRef, "object"),
    ClosedRouteTool("post_delete_organization", ObjectRef, "object"),
    ClosedRouteTool("post_delete_recover_token", ObjectRef, "object"),
    ClosedRouteTool("prevalidate", SsoPrevalidateStatus, "object"),
    ClosedRouteTool("profile", ProfileMeta, "object"),
    ClosedRouteTool("purge_org_vault", ObjectRef, "object"),
    ClosedRouteTool("purge_personal_vault", ObjectRef, "object"),
    ClosedRouteTool("register_finish", ObjectRef, "object"),
    ClosedRouteTool("register_verification_email", ObjectRef, "object"),
    ClosedRouteTool("reinvite_member", ObjectRef, "object"),
    ClosedRouteTool("reject_emergency_access", ObjectRef, "object"),
    ClosedRouteTool("restore_cipher_selected", ObjectRef, "object"),
    ClosedRouteTool("restore_cipher_selected_admin", ObjectRef, "object"),
    ClosedRouteTool("restore_member", ObjectRef, "object"),
    ClosedRouteTool("restore_member_vnext", ObjectRef, "object"),
    ClosedRouteTool("revision_date", RevisionDateInfo, "object"),
    ClosedRouteTool("takeover_emergency_access", ObjectRef, "object"),
    ClosedRouteTool("test_smtp", ObjectRef, "object"),
    ClosedRouteTool("verify_otp", ObjectRef, "object"),
    ClosedRouteTool("version", VersionInfo, "object"),
    ClosedRouteTool("view_emergency_access", ObjectRef, "object"),
)

_TABLE_ROUTES = frozenset(entry.route for entry in CLOSED_ROUTE_TOOLS)
if _TABLE_ROUTES != HAND_REGISTERED_ROUTES:
    raise RuntimeError(
        "the closed route table and the effect declarations disagree: "
        f"table-only={sorted(_TABLE_ROUTES - HAND_REGISTERED_ROUTES)} "
        f"declarations-only={sorted(HAND_REGISTERED_ROUTES - _TABLE_ROUTES)}"
    )


def _signature_for(entry: ClosedRouteTool) -> inspect.Signature:
    """Mirror the generated tool's input schema parameter for parameter."""
    parameters: list[inspect.Parameter] = []
    for declared in _MANIFEST_BY_METHOD[entry.route]["params"]:
        if declared.get("required"):
            parameters.append(
                inspect.Parameter(
                    declared["name"], inspect.Parameter.KEYWORD_ONLY, annotation=Any
                )
            )
        else:
            parameters.append(
                inspect.Parameter(
                    declared["name"],
                    inspect.Parameter.KEYWORD_ONLY,
                    default=None,
                    annotation=Any,
                )
            )
    if entry.mode == "permanent_write":
        parameters.append(
            inspect.Parameter(
                "permanent",
                inspect.Parameter.KEYWORD_ONLY,
                default=False,
                annotation=bool,
            )
        )
    if entry.mode != "clean_read":
        parameters.append(
            inspect.Parameter(
                "confirm",
                inspect.Parameter.KEYWORD_ONLY,
                default=False,
                annotation=bool,
            )
        )
        parameters.append(
            inspect.Parameter(
                "ctx",
                inspect.Parameter.KEYWORD_ONLY,
                default=None,
                annotation=Context | None,
            )
        )
    return inspect.Signature(parameters, return_annotation=dict)


def _describe(entry: ClosedRouteTool) -> str:
    """The served description; a permanent write says so and names the way out."""
    summary = (
        _ROUTE_BY_NAME[entry.route].summary or f"Invoke the {entry.route} operation."
    )
    if entry.mode != "permanent_write":
        return summary
    return (
        f"{summary}. PERMANENT: destroys {PERMANENT_ROUTES[entry.route]}; it "
        "bypasses the trash and cannot be undone. Needs permanent=true besides "
        "confirm. To remove items so that they can be restored, use "
        "vaultwarden_ciphers_move_to_trash."
    )


def _permanent_refusal(entry: ClosedRouteTool) -> dict[str, Any]:
    """The refusal of a permanent write that was not acknowledged as one."""
    return {
        "cancelled": True,
        "operation": f"vaultwarden_{entry.route}",
        "reason": (
            f"permanent=true is required: this destroys "
            f"{PERMANENT_ROUTES[entry.route]}, bypasses the trash and cannot be "
            "undone. Use vaultwarden_ciphers_move_to_trash for a removal that "
            "can be restored."
        ),
    }


def _bulk_ids(entry: ClosedRouteTool, json_body: Any) -> list[str]:
    """The item ids of a bulk permanent delete; refuses an empty or odd body."""
    ids = json_body.get("ids") if isinstance(json_body, dict) else None
    if (
        not isinstance(ids, list)
        or not ids
        or not all(isinstance(item, str) and item.strip() for item in ids)
    ):
        raise ValueError(
            f"{entry.route} needs json_body={{'ids': [...]}} with at least one item id"
        )
    return ids


def _operation_text(entry: ClosedRouteTool, arguments: dict[str, Any]) -> str:
    """What the person is asked to approve."""
    tool_name = f"vaultwarden_{entry.route}"
    if entry.mode != "permanent_write":
        return tool_name
    target = PERMANENT_ROUTES[entry.route]
    if entry.route in BULK_PERMANENT_ROUTES:
        target = f"{len(_bulk_ids(entry, arguments.get('json_body')))} vault item(s)"
    return (
        f"PERMANENTLY destroy {target}, past the trash and with no way to "
        f"restore ({tool_name})"
    )


async def _call(client: Any, entry: ClosedRouteTool, arguments: dict[str, Any]) -> Any:
    """Call the route; a breach lookup's 404 is its answer "no breach"."""
    try:
        return await run_blocking(getattr(client, entry.route), **arguments)
    except VaultwardenApiError as error:
        if entry.route == "hibp_breach" and error.status == 404:
            return []
        raise


def _build_tool(entry: ClosedRouteTool):
    """Build the served tool function for one closed route entry."""
    tool_name = f"vaultwarden_{entry.route}"
    mode = entry.mode

    async def tool(**kwargs: Any) -> Any:
        if mode != "clean_read":
            ctx = kwargs.pop("ctx", None)
            confirm = kwargs.pop("confirm", False)
            if mode == "permanent_write" and kwargs.pop("permanent", False) is not True:
                return _permanent_refusal(entry)
            refused = await guard_destructive(
                ctx, _operation_text(entry, kwargs), kwargs, confirm=confirm is True
            )
            if refused is not None:
                return refused
        client = get_client()
        raw = await _call(client, entry, kwargs)
        if mode in _WRITE_MODES:
            return raw
        return shape_reply(entry.route, entry.model, entry.shape, raw)

    tool.__name__ = tool_name
    tool.__qualname__ = tool_name
    tool.__doc__ = _describe(entry)
    tool.__signature__ = _signature_for(entry)
    annotations = {
        name: parameter.annotation
        for name, parameter in tool.__signature__.parameters.items()
    }
    annotations["return"] = Any
    tool.__annotations__ = annotations
    return tool


def register_closed_route_tools(mcp: FastMCP) -> None:
    """Register every hand-registered route tool (R008)."""
    for entry in CLOSED_ROUTE_TOOLS:
        mode = entry.mode
        gated = mode != "clean_read"
        tags = {entry.domain, OPERATION_TAG, GRANULAR_TAG}
        if gated:
            tags.add(GATED_TAG)
        if mode == "clean_read":
            annotations = {"readOnlyHint": True}
        else:
            # Row: CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R008
            # A value-bearing read and every write are served destructive:
            # readOnlyHint False + destructiveHint True, never both hints —
            # destructiveHint means nothing while readOnlyHint is true, so
            # the double hint would hide the gate behind a read-only lie.
            annotations = {"readOnlyHint": False, "destructiveHint": True}
        options: dict[str, Any] = {
            "name": f"vaultwarden_{entry.route}",
            "description": _describe(entry),
            "tags": tags,
            "annotations": annotations,
        }
        if mode not in _WRITE_MODES:
            options["output_schema"] = (
                list_schema(entry.model)
                if entry.shape == "list"
                else entry.model.model_json_schema()
            )
        mcp.tool(**options)(_build_tool(entry))

"""The vault-safety contract: nothing is lost, leaked or misreported.

Replies are written in the shapes the pinned server returns them.
"""

from __future__ import annotations

import base64
import hashlib
import secrets
from typing import Any
from unittest.mock import MagicMock

import pytest
from fastmcp import Client, FastMCP

import vaultwarden_mcp.mcp._closed_route_tools as route_tools
import vaultwarden_mcp.mcp.mcp_ciphers as cipher_tools
from vaultwarden_mcp.api._effects import BULK_PERMANENT_ROUTES, PERMANENT_ROUTES
from vaultwarden_mcp.api._operation_manifest import OPERATIONS_BY_NAME
from vaultwarden_mcp.api._routes import ROUTES
from vaultwarden_mcp.api.api_client_base import VaultwardenApiError
from vaultwarden_mcp.api.api_client_operations import VaultwardenApi
from vaultwarden_mcp.crypto.encstring import (
    CryptoError,
    SymmetricKey,
    decrypt_string,
    encrypt_bytes,
    encrypt_string,
)
from vaultwarden_mcp.crypto.native import NativeVaultCrypto
from vaultwarden_mcp.vault.dedupe import plan_deduplication
from vaultwarden_mcp.vault.editing import merge_changes

ORG = "7b1f6a52-0c3e-4f5d-9a86-2d4c8e1f0a3b"
_ROUTES = {route.name: route for route in ROUTES}


def _client() -> Any:
    client: Any = VaultwardenApi.__new__(VaultwardenApi)
    client.request = MagicMock(return_value={"status": 200})
    return client


@pytest.fixture
async def tools():
    mcp = FastMCP("test")
    route_tools.register_closed_route_tools(mcp)
    cipher_tools.register_ciphers_tools(mcp)
    return {tool.name: tool for tool in await mcp.list_tools()}


# -- queries ---------------------------------------------------------------------


# spec: CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R010
@pytest.mark.parametrize(
    "arguments",
    [
        {},
        {"organizationId": ""},
        {"organizationId": "not-a-uuid"},
        {"organizationId": f"{{{ORG}}}"},
        {"organizationId": f"{ORG}\n"},
        {"organizationId": [ORG]},
        {"params": {"organization": ORG}},
        {"params": {"OrganizationId": ORG}},
        {"organizationId": ORG, "params": {"organizationId": "other"}},
    ],
)
def test_org_purge_never_reaches_the_personal_purge(arguments):
    client = _client()
    with pytest.raises(ValueError):
        client.purge_org_vault(json_body={}, **arguments)
    with pytest.raises(ValueError):
        client.purge_personal_vault(json_body={}, params={"organizationId": ORG})
    client.request.assert_not_called()

    client.purge_org_vault(json_body={}, organizationId=ORG)
    assert client.request.call_args.kwargs["params"] == {"organizationId": ORG}
    client.purge_personal_vault(json_body={})
    assert client.request.call_args.kwargs["params"] is None


# spec: CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R010
@pytest.mark.parametrize(
    ("route", "path", "query"),
    [
        ("sync", {}, {"excludeDomains": True}),
        ("get_org_details", {}, {"organizationId": ORG}),
        ("post_org_import", {}, {"organizationId": ORG}),
        ("get_members", {"org_id": ORG}, {"includeCollections": True}),
        ("get_user", {"org_id": ORG, "member_id": "m"}, {"includeGroups": True}),
        ("get_org_events", {"org_id": ORG}, {"start": "a", "end": "b"}),
        ("get_cipher_events", {"cipher_id": "c"}, {"start": "a", "end": "b"}),
        (
            "get_user_events",
            {"org_id": ORG, "member_id": "m"},
            {"start": "a", "end": "b", "continuationToken": "c"},
        ),
    ],
)
def test_query_parameters_carry_the_names_the_server_reads(route, path, query):
    client = _client()
    getattr(client, route)(**path, **query)
    assert client.request.call_args.kwargs["params"] == query

    declared = {p["name"]: p["required"] for p in OPERATIONS_BY_NAME[route]["params"]}
    for name in query:
        assert declared[name] is (name in _ROUTES[route].required_query)
    for name in _ROUTES[route].required_query:
        client.request.reset_mock()
        partial = {k: v for k, v in query.items() if k != name}
        with pytest.raises(ValueError, match=name):
            getattr(client, route)(**path, **partial)
        client.request.assert_not_called()


# spec: CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R010
def test_route_methods_refuse_misread_arguments():
    client = _client()
    with pytest.raises(TypeError, match="data"):
        client.get_members(org_id=ORG, data="x")
    for value in ("", ".", ".."):
        with pytest.raises(ValueError, match="cipher_id"):
            client.delete_cipher(cipher_id=value)
    client.request.assert_not_called()


# -- permanent removal -------------------------------------------------------------


def _arguments(route: str) -> dict[str, Any]:
    arguments: dict[str, Any] = {name: ORG for name in _ROUTES[route].path_params}
    arguments |= {name: ORG for name in _ROUTES[route].required_query}
    if route in BULK_PERMANENT_ROUTES:
        arguments["json_body"] = {"ids": ["c1", "c2"]}
    return arguments


# spec: CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R011
@pytest.mark.parametrize("unattended", ["false", "true"])
@pytest.mark.parametrize("route", sorted(PERMANENT_ROUTES))
async def test_permanent_tools_refuse_a_plain_confirmation(
    tools, monkeypatch, route, unattended
):
    monkeypatch.setenv("SCION_ALLOW_DESTRUCTIVE", unattended)
    client = _client()
    monkeypatch.setattr(route_tools, "get_client", lambda: client)
    tool = tools[f"vaultwarden_{route}"]
    assert tool.annotations.destructive_hint is True
    assert "PERMANENT" in tool.description
    assert "cannot be undone" in tool.description
    assert "permanent" in tool.parameters["properties"]
    for acknowledgement in ({}, {"permanent": False}, {"permanent": "true"}):
        result = await tool.fn(
            **_arguments(route), **acknowledgement, confirm=True, ctx=None
        )
        assert result["cancelled"] is True
        assert "permanent=true" in result["reason"]
        assert "vaultwarden_ciphers_move_to_trash" in result["reason"]
    client.request.assert_not_called()


# spec: CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R011
@pytest.mark.parametrize("route", sorted(PERMANENT_ROUTES))
async def test_permanent_tools_run_with_both_acknowledgements(
    tools, monkeypatch, route
):
    monkeypatch.setenv("SCION_ALLOW_DESTRUCTIVE", "false")
    client = _client()
    monkeypatch.setattr(route_tools, "get_client", lambda: client)
    fn = tools[f"vaultwarden_{route}"].fn

    refused = await fn(**_arguments(route), permanent=True, confirm=False, ctx=None)
    assert refused["cancelled"] is True
    assert "PERMANENTLY" in refused["operation"]
    assert route in refused["operation"]
    if route in BULK_PERMANENT_ROUTES:
        assert "2 vault item(s)" in refused["operation"]
    client.request.assert_not_called()

    await fn(**_arguments(route), permanent=True, confirm=True, ctx=None)
    client.request.assert_called_once()
    assert client.request.call_args.args[0] == _ROUTES[route].http_method


# spec: CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R011
@pytest.mark.parametrize("route", sorted(BULK_PERMANENT_ROUTES))
@pytest.mark.parametrize("body", [None, {}, {"ids": []}, {"ids": [""]}, {"ids": "c1"}])
async def test_bulk_permanent_delete_needs_ids(tools, monkeypatch, route, body):
    client = _client()
    monkeypatch.setattr(route_tools, "get_client", lambda: client)
    with pytest.raises(ValueError, match="ids"):
        await tools[f"vaultwarden_{route}"].fn(
            json_body=body, permanent=True, confirm=True, ctx=None
        )
    client.request.assert_not_called()


# spec: CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R011
def test_every_past_trash_route_is_declared_permanent():
    """The server's own rule: on a cipher, only the PUT form is the trash."""
    past_trash = {
        route.name
        for route in ROUTES
        if (
            route.path.startswith("api/ciphers")
            and "attachment" not in route.path
            and (
                route.http_method == "DELETE"
                or (
                    route.http_method == "POST"
                    and route.path.endswith(("/delete", "/delete-admin", "/purge"))
                )
            )
        )
        or route.path in {"api/accounts", "api/accounts/delete"}
        and route.http_method in {"DELETE", "POST"}
        or route.path == "api/accounts/delete-recover-token"
        or route.path in {"admin/users/{user_id}/delete"}
        or route.path
        in {
            "api/organizations/{org_id}",
            "api/organizations/{org_id}/delete",
            "admin/organizations/{org_id}/delete",
        }
        and (route.http_method == "DELETE" or route.path.endswith("/delete"))
    }
    assert past_trash == set(PERMANENT_ROUTES)


# -- replies -----------------------------------------------------------------------

DATE = "2026-01-02T03:04:05.000000Z"


def _reply_cases() -> list[tuple[str, dict[str, Any], Any, dict[str, Any]]]:
    """(route, arguments, the server's reply, the served object)."""
    leak = f"leak-{secrets.token_hex(16)}"
    member = {
        "id": "m1",
        "userId": "u1",
        "name": leak,
        "email": leak,
        "status": 2,
        "type": 0,
        "accessAll": True,
        "twoFactorEnabled": False,
        "resetPasswordEnrolled": False,
    }
    member_out = {k: v for k, v in member.items() if k not in {"name", "email"}}
    account = {
        "_status": 0,
        "id": "u1",
        "name": leak,
        "email": leak,
        "key": leak,
        "privateKey": leak,
        "securityStamp": leak,
        "emailVerified": True,
        "premium": True,
        "twoFactorEnabled": True,
        "userEnabled": True,
        "createdAt": DATE,
    }
    admin_out = {
        "id": "u1",
        "status": 0,
        "emailVerified": True,
        "twoFactorEnabled": True,
        "userEnabled": True,
        "createdAt": DATE,
    }
    event = {
        "type": 1107,
        "date": DATE,
        "cipherId": "c1",
        "actingUserId": "u1",
        "deviceType": 9,
        "ipAddress": leak,
        "groupId": None,
    }
    event_out = {
        "type": 1107,
        "date": DATE,
        "cipherId": "c1",
        "actingUserId": "u1",
        "deviceType": 9,
    }
    events = {"data": [event], "object": "list", "continuationToken": "next-page"}
    events_out = {"data": [event_out], "continuationToken": "next-page"}
    span = {"start": "a", "end": "b"}
    org = {"org_id": ORG}
    policy = {"id": "p1", "organizationId": ORG, "type": 1, "enabled": True}

    def listed(*entries: Any) -> dict[str, Any]:
        return {"data": list(entries), "object": "list", "continuationToken": None}

    return [
        ("alive", {}, DATE, {"alive": True, "date": DATE}),
        ("now", {}, DATE, {"date": DATE, "epochMs": 1767323045000}),
        ("version", {}, "1.37.3", {"server": "Vaultwarden", "version": "1.37.3"}),
        (
            "revision_date",
            {},
            1767323045000,
            {
                "revisionDateMs": 1767323045000,
                "revisionDate": "2026-01-02T03:04:05.000+00:00",
            },
        ),
        ("get_known_device", {}, False, {"known": False}),
        (
            "get_auto_enroll_status",
            {"identifier": "x"},
            {"id": ORG, "identifier": ORG, "resetPasswordEnabled": True},
            {"id": ORG, "resetPasswordEnabled": True},
        ),
        ("get_members", org, listed(member), {"data": [member_out]}),
        ("get_user", {**org, "member_id": "m1"}, member, member_out),
        ("get_users_json", {}, [account], {"data": [admin_out]}),
        ("get_user_json", {"user_id": "u1"}, account, admin_out),
        (
            "profile",
            {},
            account,
            {
                "id": "u1",
                "status": 0,
                "emailVerified": True,
                "premium": True,
                "twoFactorEnabled": True,
            },
        ),
        ("get_org_events", {**org, **span}, events, events_out),
        ("get_cipher_events", {"cipher_id": "c1", **span}, events, events_out),
        (
            "get_group_members",
            {**org, "group_id": "g1"},
            ["m1", "m2"],
            {"data": [{"id": "m1"}, {"id": "m2"}]},
        ),
        (
            "get_twofactor",
            {},
            listed({"enabled": True, "type": 0, "object": "twoFactorProvider"}),
            {"data": [{"type": 0, "enabled": True}]},
        ),
        (
            "get_org_export",
            org,
            {"collections": [{"name": leak}], "ciphers": [{"name": leak}, {}]},
            {"collectionCount": 1, "cipherCount": 2},
        ),
        (
            "get_settings_domains",
            {},
            {
                "equivalentDomains": [[leak, leak]],
                "globalEquivalentDomains": [
                    {"type": 2, "domains": ["a"], "excluded": False}
                ],
            },
            {
                "ownDomainSets": 1,
                "globalEquivalentDomains": [{"type": 2, "excluded": False}],
            },
        ),
        (
            "get_billing_warnings",
            org,
            {"freeTrial": None, "taxId": {"type": "x"}},
            {"count": 1},
        ),
        ("list_policies", org, listed({**policy, "data": leak}), {"data": [policy]}),
        (
            "get_sends",
            {},
            listed(
                {
                    "id": "s1",
                    "accessId": leak,
                    "key": leak,
                    "name": leak,
                    "type": 0,
                    "accessCount": 3,
                    "disabled": False,
                }
            ),
            {"data": [{"id": "s1", "type": 0, "accessCount": 3, "disabled": False}]},
        ),
        (
            "get_auth_requests",
            {},
            listed(
                {
                    "id": "a1",
                    "publicKey": leak,
                    "requestIpAddress": leak,
                    "requestDeviceType": "Firefox",
                    "requestApproved": None,
                }
            ),
            {"data": [{"id": "a1", "requestDeviceType": "Firefox"}]},
        ),
        ("prevalidate", {}, {"token": leak}, {"verified": True}),
        (
            "hibp_breach",
            {},
            [{"name": "A", "title": "A", "pwnCount": 7, "logoPath": "x"}],
            {
                "checked": True,
                "found": True,
                "breaches": [{"name": "A", "title": "A", "pwnCount": 7}],
            },
        ),
        (
            "hibp_breach",
            {},
            [{"name": "HaveIBeenPwned", "title": "Manual HIBP Check", "pwnCount": 0}],
            {"checked": False},
        ),
        (
            "hibp_breach",
            {},
            VaultwardenApiError(404, "not found"),
            {"checked": True, "found": False, "breaches": []},
        ),
        (
            "icon_internal",
            {"domain": "x"},
            {"status": 200, "text": leak},
            {"status": 200},
        ),
    ]


# spec: CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R012
async def test_closed_reads_serve_the_facts_of_the_real_reply(tools, monkeypatch):
    for route, arguments, reply, expected in _reply_cases():
        client = MagicMock()
        method = getattr(client, route)
        if isinstance(reply, Exception):
            method.side_effect = reply
        else:
            method.return_value = reply
        monkeypatch.setattr(route_tools, "get_client", lambda c=client: c)
        gate = {} if route in route_tools.CLEAN_READ_ROUTES else {"confirm": True}
        served = await tools[f"vaultwarden_{route}"].fn(**arguments, **gate)
        assert served == expected, route
        assert "leak-" not in str(served), route

    client.get_user_json.side_effect = VaultwardenApiError(404, "not found")
    with pytest.raises(VaultwardenApiError):
        await tools["vaultwarden_get_user_json"].fn(user_id="u1", confirm=True)


def _sample(kind: str | None) -> Any:
    return {"object": {}, "array": [ORG]}.get(kind or "", ORG)


# spec: CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R012
async def test_a_refused_read_passes_client_validation(monkeypatch):
    monkeypatch.setenv("SCION_ALLOW_DESTRUCTIVE", "false")
    mcp = FastMCP("test")
    route_tools.register_closed_route_tools(mcp)
    cipher_tools.register_ciphers_tools(mcp)
    served = {tool.name: tool for tool in await mcp.list_tools()}
    gated = [
        name
        for name, tool in served.items()
        if (tool.output_schema or {}).get("properties")
        and tool.annotations.destructive_hint
    ]
    assert len(gated) > 60
    async with Client(mcp) as session:
        for name in sorted(gated):
            schema = served[name].parameters
            arguments: dict[str, Any] = {
                field: _sample(schema["properties"][field].get("type"))
                for field in schema.get("required", [])
            }
            result = await session.call_tool(name, arguments)
            assert result.structured_content["cancelled"] is True, name


# -- edits ---------------------------------------------------------------------------


# spec: CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R013
async def test_edit_tool_keeps_unnamed_fields(tools, monkeypatch):
    old, new = secrets.token_hex(8), secrets.token_hex(8)
    stored = {
        "id": "i1",
        "type": 1,
        "name": "Mail",
        "notes": "kept",
        "folderId": "f1",
        "favorite": True,
        "login": {
            "username": "alice",
            "password": old,
            "totp": "seed",
            "uris": [{"uri": "https://example.com", "match": None}],
        },
    }
    crypto = MagicMock()
    crypto.get_item.return_value = stored
    crypto.edit_item.return_value = {"id": "i1", "type": 1}
    monkeypatch.setattr(cipher_tools, "get_vault_crypto", lambda: crypto)
    result = await tools["vaultwarden_ciphers_edit_item"].fn(
        item_id="i1", item={"login": {"password": new}}, confirm=True, ctx=None
    )
    assert result == {"item": {"id": "i1", "type": 1}}
    item_id, written = crypto.edit_item.call_args.args
    assert item_id == "i1"
    for name in ("id", "type", "name", "notes", "folderId", "favorite"):
        assert written[name] == stored[name]
    assert written["login"]["username"] == "alice"
    assert written["login"]["totp"] == "seed"
    assert written["login"]["uris"] == stored["login"]["uris"]
    assert written["login"]["password"] == new
    assert [entry["password"] for entry in written["passwordHistory"]] == [old]


# spec: CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R013
def test_merge_rules():
    current = {
        "id": "i1",
        "type": 1,
        "organizationId": None,
        "notes": "n",
        "fields": [{"name": "a"}, {"name": "b"}],
        "login": {"username": "alice", "password": "p"},
    }
    merged = merge_changes(current, {"notes": None, "fields": [{"name": "c"}]})
    assert merged["notes"] is None
    assert merged["fields"] == [{"name": "c"}]
    assert merged["login"] == current["login"]
    assert "passwordHistory" not in merged
    assert current["notes"] == "n"
    for changes in ({}, {"id": "i2"}, {"type": 2}, {"organizationId": ORG}):
        with pytest.raises(ValueError):
            merge_changes(current, changes)


class _KeyedItemApi:
    """An account with one item that has its own key."""

    def __init__(self) -> None:
        self.item_key = SymmetricKey.generate()
        self.user_key = SymmetricKey.generate()
        self.body: dict[str, Any] = {}
        self.cipher = {
            "id": "keyed",
            "type": 1,
            "organizationId": None,
            "archivedDate": DATE,
            "revisionDate": DATE,
            "key": str(encrypt_bytes(self.item_key.to_bytes(), self.user_key)),
            "name": encrypt_string("Mail", self.item_key),
            "login": {
                "username": encrypt_string("alice", self.item_key),
                "uris": [{"uri": encrypt_string("https://a.example", self.item_key)}],
                "fido2Credentials": [
                    {"credentialId": encrypt_string("cred", self.item_key)}
                ],
            },
        }

    def request(self, method: str, path: str, **kwargs: Any) -> Any:
        if method == "PUT":
            self.body = kwargs["json_body"]
            return {**self.cipher, **self.body}
        return self.cipher


# spec: CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R013
def test_native_edit_keeps_the_item_key_and_archive_date():
    api = _KeyedItemApi()
    crypto = NativeVaultCrypto(api, master_password=secrets.token_hex(8))
    crypto._user_key = api.user_key
    merged = merge_changes(crypto.get_item("keyed"), {"name": "Post"})
    edited = crypto.edit_item("keyed", merged)

    assert api.body["key"] == api.cipher["key"]
    assert api.body["archivedDate"] == DATE
    assert (
        api.body["login"]["fido2Credentials"]
        == (api.cipher["login"]["fido2Credentials"])
    )
    assert decrypt_string(api.body["name"], api.item_key) == "Post"
    uri = api.body["login"]["uris"][0]
    assert decrypt_string(uri["uri"], api.item_key) == "https://a.example"
    checksum = base64.b64encode(hashlib.sha256(b"https://a.example").digest()).decode()
    assert decrypt_string(uri["uriChecksum"], api.item_key) == checksum
    assert edited["name"] == "Post"
    with pytest.raises(CryptoError, match="move"):
        crypto.edit_item("keyed", {**merged, "organizationId": ORG})


# -- deduplication ---------------------------------------------------------------------


# spec: CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R014
@pytest.mark.parametrize("extra", ["passkey", "attachment"])
def test_dedupe_keeps_copies_that_differ_in_passkeys_or_attachments(extra):
    def item(item_id: str) -> dict[str, Any]:
        return {
            "id": item_id,
            "type": 1,
            "name": "Mail",
            "revisionDate": f"2026-01-0{item_id}T00:00:00Z",
            "login": {"username": "alice", "password": "p", "uris": []},
        }

    older, newer = item("1"), item("2")
    assert plan_deduplication([older, newer]).drop_ids == ["1"]
    if extra == "passkey":
        older["login"]["fido2Credentials"] = [{"credentialId": "only"}]
    else:
        older["attachments"] = [{"id": "only"}]
    assert plan_deduplication([older, newer]).drop_ids == []

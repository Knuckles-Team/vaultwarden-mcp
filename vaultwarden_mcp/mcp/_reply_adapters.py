"""Shape the upstream replies that a plain field pick would misread.

Row: CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R012

The closed models are filled by picking named fields from a JSON object. Some
endpoints answer with a bare string, number or boolean, name a field
differently, or answer with content of which only a count is safe to serve.
Each adapter here turns one such reply into the object its model picks from.
An unexpected reply yields an empty object, never a guess.
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any

from pydantic import BaseModel

from ._closed_models import project_list, project_object

#: The only entry the server returns when no breach-lookup key is configured.
_HIBP_PLACEHOLDER_TITLE = "Manual HIBP Check"


def _date(raw: Any) -> dict[str, Any]:
    return {"date": raw} if isinstance(raw, str) and raw else {}


def _now(raw: Any) -> dict[str, Any]:
    shaped = _date(raw)
    try:
        moment = datetime.fromisoformat(raw) if shaped else None
    except ValueError:
        moment = None
    if moment is not None and moment.tzinfo is not None:
        shaped["epochMs"] = int(moment.timestamp() * 1000)
    return shaped


def _alive(raw: Any) -> dict[str, Any]:
    return {"alive": True, **_date(raw)} if _date(raw) else {}


def _version(raw: Any) -> dict[str, Any]:
    if isinstance(raw, str) and raw:
        return {"server": "Vaultwarden", "version": raw}
    return {}


def _revision_date(raw: Any) -> dict[str, Any]:
    if isinstance(raw, int) and not isinstance(raw, bool):
        moment = datetime.fromtimestamp(raw / 1000, UTC)
        return {
            "revisionDateMs": raw,
            "revisionDate": moment.isoformat(timespec="milliseconds"),
        }
    return {}


def _known_device(raw: Any) -> dict[str, Any]:
    return {"known": raw} if isinstance(raw, bool) else {}


def _account(raw: Any) -> Any:
    """An account carries its status code as ``_status``."""
    if isinstance(raw, dict) and "_status" in raw:
        return {**raw, "status": raw["_status"]}
    return raw


def _accounts(raw: Any) -> Any:
    return [_account(entry) for entry in raw] if isinstance(raw, list) else raw


def _bare_ids(raw: Any) -> Any:
    """A group's member list is a bare list of membership ids."""
    if not isinstance(raw, list):
        return raw
    return [{"id": entry} for entry in raw if isinstance(entry, str)]


def _billing_warnings(raw: Any) -> dict[str, Any]:
    """Each key names one warning; ``null`` means the warning is absent."""
    if not isinstance(raw, dict):
        return {}
    return {"count": sum(value is not None for value in raw.values())}


def _org_export(raw: Any) -> dict[str, Any]:
    if not isinstance(raw, dict):
        return {}
    counts = {
        "collectionCount": raw.get("collections"),
        "cipherCount": raw.get("ciphers"),
    }
    return {name: len(v) for name, v in counts.items() if isinstance(v, list)}


def _domains(raw: Any) -> dict[str, Any]:
    if not isinstance(raw, dict):
        return {}
    own = raw.get("equivalentDomains")
    built_in = raw.get("globalEquivalentDomains")
    shaped: dict[str, Any] = {}
    if isinstance(own, list):
        shaped["ownDomainSets"] = len(own)
    if isinstance(built_in, list):
        shaped["globalEquivalentDomains"] = built_in
    return shaped


def _hibp(raw: Any) -> dict[str, Any]:
    if not isinstance(raw, list):
        return {}
    entries = [entry for entry in raw if isinstance(entry, dict)]
    if any(entry.get("title") == _HIBP_PLACEHOLDER_TITLE for entry in entries):
        return {"checked": False}
    return {"checked": True, "found": bool(entries), "breaches": entries}


def _prevalidate(raw: Any) -> dict[str, Any]:
    """Acceptance is shown by a signed token, which is never served."""
    return {"verified": isinstance(raw, dict) and bool(raw.get("token"))}


REPLY_ADAPTERS: dict[str, Callable[[Any], Any]] = {
    "alive": _alive,
    "get_billing_warnings": _billing_warnings,
    "get_group_members": _bare_ids,
    "get_known_device": _known_device,
    "get_org_export": _org_export,
    "get_settings_domains": _domains,
    "get_user_by_mail_json": _account,
    "get_user_json": _account,
    "get_users_json": _accounts,
    "hibp_breach": _hibp,
    "now": _now,
    "prevalidate": _prevalidate,
    "profile": _account,
    "revision_date": _revision_date,
    "version": _version,
}


def shape_reply(
    route: str, model: type[BaseModel], shape: str, raw: Any
) -> dict[str, Any]:
    """Project one upstream reply through its adapter and closed model."""
    adapter = REPLY_ADAPTERS.get(route)
    adapted = adapter(raw) if adapter is not None else raw
    if shape == "list":
        return project_list(model, adapted)
    return project_object(model, adapted)

"""Merge requested changes onto a stored vault item.

Row: CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R013

The server and both crypto backends REPLACE an item on edit: a field that is
not sent is erased. An edit that names only the changed fields must therefore
be merged onto the stored item before it is written.
"""

from __future__ import annotations

import copy
from typing import Any

from ..crypto.base import VaultRecord
from .rotation import record_password_change

#: The nested sections merged field by field instead of being replaced.
_SECTIONS = ("login", "card", "identity", "sshKey", "secureNote")
#: What an edit cannot change: other operations own these moves.
_FIXED_FIELDS = ("id", "type", "organizationId")


def merge_changes(current: VaultRecord, changes: dict[str, Any]) -> VaultRecord:
    """The stored item with ``changes`` applied; everything else is kept.

    A nested section is merged one level deep, a list is replaced as a whole
    and an explicit ``None`` clears a field. A changed login password puts
    the outgoing one in the item's history, unless the caller sent a history.
    """
    if not changes:
        raise ValueError("name at least one field to change")
    for name in _FIXED_FIELDS:
        if name in changes and changes[name] != current.get(name):
            raise ValueError(f"an edit cannot change {name!r}")
    merged = copy.deepcopy(current)
    for name, value in changes.items():
        stored = merged.get(name)
        if name in _SECTIONS and isinstance(value, dict) and isinstance(stored, dict):
            merged[name] = {**stored, **copy.deepcopy(value)}
        else:
            merged[name] = copy.deepcopy(value)
    outgoing = (current.get("login") or {}).get("password")
    incoming = (merged.get("login") or {}).get("password")
    if outgoing and incoming != outgoing and "passwordHistory" not in changes:
        record_password_change(merged, outgoing)
    return merged

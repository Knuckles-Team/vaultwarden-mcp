"""Cipher (vault item) MCP tools: decrypted item reads and writes, one tool per operation."""

from typing import Any

from fastmcp import Context, FastMCP
from fastmcp.dependencies import Depends
from pydantic import Field
from scion_sdk.mcp.concurrency import run_blocking
from scion_sdk.mcp.destructive import destructive_operation, guard_destructive

from ..auth import get_client, get_vault_crypto
from ..vault.editing import merge_changes
from ._closed_models import CipherItem, CipherItemList, project_object

# Row: CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R008
# Every cipher tool below is value-bearing (it touches decrypted vault items):
# each is served destructive (readOnlyHint False, destructiveHint True —
# never both hints, because destructiveHint means nothing while readOnlyHint
# is true), gated behind an explicit confirmation, and the read-shaped ones
# project their response through a closed named model whose fixed fields
# never carry vault content. Each served tool function carries the explicit
# destructive_operation declaration — a hand-written connector's declaration
# point, read from the served tool component.


def register_ciphers_tools(mcp: FastMCP):
    """Register the decrypted cipher (vault item) tools."""

    @mcp.tool(
        tags={"ciphers", "gated"},
        annotations={"readOnlyHint": False, "destructiveHint": True},
        output_schema=CipherItemList.model_json_schema(),
    )
    @destructive_operation
    async def vaultwarden_ciphers_list_items(
        include_trash: bool = Field(
            default=False, description="Include items that are in the trash."
        ),
        confirm: bool = Field(
            default=False, description="Must be true; set only after the person agrees."
        ),
        ctx: Context | None = Field(default=None, description="MCP context"),
    ) -> dict:
        """List vault items as closed references — ids, type codes and dates only.

        The decrypted contents stay in the crypto backend; the served output
        names each item and nothing else. The caller explicitly confirms a
        value-bearing read, so never log, echo or surface the result anywhere
        else.

        CONCEPT:VW-ECO.mcp.cipher-operations
        """
        refused = await guard_destructive(
            ctx,
            "vaultwarden_ciphers_list_items",
            {"include_trash": include_trash},
            confirm=confirm is True,
        )
        if refused is not None:
            return refused
        crypto = get_vault_crypto()
        items = await run_blocking(crypto.list_items, include_trash=include_trash)
        return project_object(CipherItemList, {"items": items})

    @mcp.tool(
        tags={"ciphers", "gated"},
        annotations={"readOnlyHint": False, "destructiveHint": True},
        output_schema=CipherItem.model_json_schema(),
    )
    @destructive_operation
    async def vaultwarden_ciphers_get_item(
        item_id: str = Field(description="Id of the vault item."),
        confirm: bool = Field(
            default=False, description="Must be true; set only after the person agrees."
        ),
        ctx: Context | None = Field(default=None, description="MCP context"),
    ) -> dict:
        """Read one vault item as a closed reference — id, type and dates only.

        The decrypted contents stay in the crypto backend; the served output
        names the item and nothing else.

        CONCEPT:VW-ECO.mcp.cipher-operations
        """
        refused = await guard_destructive(
            ctx,
            "vaultwarden_ciphers_get_item",
            {"item_id": item_id},
            confirm=confirm is True,
        )
        if refused is not None:
            return refused
        crypto = get_vault_crypto()
        item = await run_blocking(crypto.get_item, item_id)
        return project_object(CipherItem, {"item": item})

    @mcp.tool(
        tags={"ciphers", "gated"},
        annotations={"readOnlyHint": False, "destructiveHint": True},
        output_schema=CipherItem.model_json_schema(),
    )
    @destructive_operation
    async def vaultwarden_ciphers_create_item(
        item: dict[str, Any] = Field(
            description="The vault item: type, name and the type-specific fields."
        ),
        confirm: bool = Field(
            default=False, description="Must be true; set only after the person agrees."
        ),
        ctx: Context | None = Field(default=None, description="MCP context"),
    ) -> dict:
        """Create a vault item from plaintext fields; the server stores it encrypted.

        The served output is the closed reference of the new item, never its
        contents.

        CONCEPT:VW-ECO.mcp.cipher-operations
        """
        refused = await guard_destructive(
            ctx,
            "vaultwarden_ciphers_create_item",
            {"item": item},
            confirm=confirm is True,
        )
        if refused is not None:
            return refused
        crypto = get_vault_crypto()
        created = await run_blocking(crypto.create_item, item)
        return project_object(CipherItem, {"item": created})

    @mcp.tool(
        tags={"ciphers", "gated"},
        annotations={"readOnlyHint": False, "destructiveHint": True},
        output_schema=CipherItem.model_json_schema(),
    )
    @destructive_operation
    async def vaultwarden_ciphers_edit_item(
        item_id: str = Field(description="Id of the vault item to change."),
        item: dict[str, Any] = Field(
            description=(
                "The fields to change. A field that is not named keeps its value; "
                "null clears it; a list replaces the stored list."
            )
        ),
        confirm: bool = Field(
            default=False, description="Must be true; set only after the person agrees."
        ),
        ctx: Context | None = Field(default=None, description="MCP context"),
    ) -> dict:
        """Change fields of a vault item; the previous password goes to its history.

        The changes are merged onto the stored item, because an edit replaces
        the whole item on the server.

        The served output is the closed reference of the edited item, never
        its contents.

        CONCEPT:VW-ECO.mcp.cipher-operations
        """
        refused = await guard_destructive(
            ctx,
            "vaultwarden_ciphers_edit_item",
            {"item_id": item_id, "item": item},
            confirm=confirm is True,
        )
        if refused is not None:
            return refused
        crypto = get_vault_crypto()

        def _edit() -> dict[str, Any]:
            merged = merge_changes(crypto.get_item(item_id), item)
            return crypto.edit_item(item_id, merged)

        edited = await run_blocking(_edit)
        return project_object(CipherItem, {"item": edited})

    @mcp.tool(
        tags={"ciphers", "gated"},
        annotations={"readOnlyHint": False, "destructiveHint": True},
    )
    @destructive_operation
    async def vaultwarden_ciphers_move_to_trash(
        ids: list[str] = Field(min_length=1, description="Ids of the items to trash."),
        confirm: bool = Field(
            default=False, description="Must be true; set only after the person agrees."
        ),
        client=Depends(get_client),
        ctx: Context | None = Field(default=None, description="MCP context"),
    ) -> dict:
        """Move items to the trash. Recoverable until the trash is purged.

        CONCEPT:VW-ECO.mcp.cipher-operations
        """
        refused = await guard_destructive(
            ctx,
            "vaultwarden_ciphers_move_to_trash",
            {"ids": ids},
            confirm=confirm is True,
        )
        if refused is not None:
            return refused
        result = await run_blocking(client.soft_delete_ciphers, ids)
        return {"trashed": len(ids), "result": result}

"""Folder MCP tools: decrypted folder reads and writes, one tool per operation."""

from fastmcp import Context, FastMCP
from pydantic import Field
from scion_sdk.mcp.concurrency import run_blocking
from scion_sdk.mcp.destructive import destructive_operation, guard_destructive

from ..auth import get_vault_crypto
from ._closed_models import FolderList, project_object

# Row: CONN-VAULTWARDEN-MCP-CONNECTOR-CONTENT-R008
# Folder names and ids are structural container metadata (the lane's read
# exceptions): the listing serves the closed FolderList model, and the write
# is destructive and confirmed.


def register_folders_tools(mcp: FastMCP):
    """Register the personal-vault folder tools."""

    @mcp.tool(
        tags={"folders", "read-only"},
        annotations={"readOnlyHint": True},
        output_schema=FolderList.model_json_schema(),
    )
    async def vaultwarden_folders_list_folders(
        ctx: Context | None = Field(default=None, description="MCP context"),
    ) -> dict:
        """List personal-vault folders with their decrypted names.

        CONCEPT:VW-ECO.mcp.folder-operations
        """
        crypto = get_vault_crypto()
        folders = await run_blocking(crypto.list_folders)
        return project_object(FolderList, {"count": len(folders), "folders": folders})

    @mcp.tool(
        tags={"folders", "gated"},
        annotations={"readOnlyHint": False, "destructiveHint": True},
    )
    @destructive_operation
    async def vaultwarden_folders_create_folder(
        name: str = Field(description="Name of the new folder."),
        confirm: bool = Field(
            default=False, description="Must be true; set only after the person agrees."
        ),
        ctx: Context | None = Field(default=None, description="MCP context"),
    ) -> dict:
        """Create a personal-vault folder; the name is stored encrypted.

        CONCEPT:VW-ECO.mcp.folder-operations
        """
        refused = await guard_destructive(
            ctx,
            "vaultwarden_folders_create_folder",
            {"name": name},
            confirm=confirm is True,
        )
        if refused is not None:
            return refused
        crypto = get_vault_crypto()
        return {"folder": await run_blocking(crypto.create_folder, name)}

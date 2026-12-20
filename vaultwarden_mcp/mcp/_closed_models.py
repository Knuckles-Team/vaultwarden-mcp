"""Closed named output models for the served route tools (R008).

Every hand-registered route tool serves a named pydantic model with FIXED
fields, built by picking an ALLOWLIST of fields from the upstream response —
never by stripping a denylist — so a new upstream field cannot leak. The
field names mirror the upstream JSON keys; every field is optional so a
partial response validates, and ``project_object`` / ``project_list`` drop
everything the allowlist does not name.

No field is named secret, token, password, key or credential, and no field
holds vault content (item names, notes, usernames, URIs, TOTP seeds, custom
fields, attachment bytes or download URLs, key material). Where the upstream
response is credential-capable, the served projection carries the object's
identifier only (``ObjectRef``); the full payload stays on the programmatic
API behind the same confirmation gate.
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel


class ObjectRef(BaseModel):
    """One upstream object reduced to its identifier — the closed default.

    Used by every value-bearing route whose full response is
    credential-capable: the served output names the object and nothing else.
    """

    id: str | None = None


class CipherRef(BaseModel):
    """One cipher reduced to identifiers, type code and lifecycle dates.

    The upstream cipher carries name, notes, login fields and custom fields;
    none of them is vault-content-free, so none is in the allowlist.
    """

    id: str | None = None
    type: int | None = None
    folderId: str | None = None
    organizationId: str | None = None
    collectionIds: list[str] | None = None
    revisionDate: str | None = None


class AttachmentRef(BaseModel):
    """One attachment reduced to identifiers and size metadata.

    The attachment's download URL is credential-capable (it grants the bytes)
    and the bytes themselves are vault content; neither is served.
    """

    id: str | None = None
    size: int | None = None
    sizeName: str | None = None
    dateCreated: str | None = None


class FolderRef(BaseModel):
    """One folder: id, decrypted name and revision date — the read exception.

    Folder names and ids are structural container metadata (the lane's read
    exceptions), not vault item content.
    """

    id: str | None = None
    name: str | None = None
    revisionDate: str | None = None


class CollectionRef(BaseModel):
    """One collection: id, org id, name and revision date — the read exception.

    Collection names and ids are structural container metadata, not vault
    item content.
    """

    id: str | None = None
    organizationId: str | None = None
    name: str | None = None
    revisionDate: str | None = None


class VersionInfo(BaseModel):
    """The server version string (read exception)."""

    version: str | None = None


class ServerHealth(BaseModel):
    """The liveness status code (read exception)."""

    status: int | None = None


class ServerTime(BaseModel):
    """The server clock reading (read exception)."""

    date: str | None = None


class RevisionDateInfo(BaseModel):
    """The vault revision timestamp (read exception)."""

    lastusedate: str | None = None


# -- envelopes for the hand-written crypto-backend tools -------------------------


class CipherItemList(BaseModel):
    """``{"items": [...]}`` — the projected vault item listing."""

    items: list[CipherRef] = []


class CipherItem(BaseModel):
    """``{"item": {...}}`` — one projected vault item."""

    item: CipherRef


class FolderList(BaseModel):
    """``{"folders": [...]}`` — the projected folder listing."""

    folders: list[FolderRef] = []


class ApplyDeduplicationResult(BaseModel):
    """The confirm refusal or the apply receipt — both closed, both optional.

    ``model_dump(exclude_none=True)`` serves exactly the refusal keys or
    exactly the receipt keys, never a mix.
    """

    confirm_required: bool | None = None
    message: str | None = None
    trashed: int | None = None
    duplicate_groups: int | None = None


class BackfeedRefusal(BaseModel):
    """The only output ``vaultwarden_metadata_backfeed`` can declare.

    The tool fails closed: it refuses every backfeed. The refusal is its
    contract, so the refusal shape is the closed output model.
    """

    refused: bool = False
    reason: str = ""


# -- the certified metadata-only snapshot ----------------------------------------


class MetadataEntity(BaseModel):
    """One certified metadata entity — exactly the ``_ENTITY_FIELDS`` allowlist."""

    id: str
    node_type: str
    externalToolId: str | None = None
    vaultwardenItemType: int | None = None
    vaultwardenRevisionDate: str | None = None
    vaultwardenCreationDate: str | None = None
    vaultwardenDeletedDate: str | None = None
    vaultwardenAttachmentCount: int | None = None
    vaultwardenReprompt: bool | None = None
    vaultwardenHasPasskey: bool | None = None
    vaultwardenWebVaultVersion: str | None = None
    vaultwardenServerVersion: str | None = None


class MetadataRelationship(BaseModel):
    """One locally resolved relationship edge."""

    source: str
    relationship: str
    target: str


class MetadataReconcile(BaseModel):
    """The reconcile block of the snapshot."""

    authoritative: bool = False
    live_ids: list[str] = []


class MetadataBackfeed(BaseModel):
    """The backfeed block of the snapshot."""

    supported: bool = False
    mode: str = "read_only"


class MetadataSnapshotModel(BaseModel):
    """The certified metadata-only source projection (read exception).

    ``kg_ingest.build_metadata_snapshot`` builds it from identifiers, type
    codes, lifecycle dates, counts and relationships only, and validates
    every entity against the ``_ENTITY_FIELDS`` allowlist before serving.
    """

    contract: str
    mode: str
    entities: list[MetadataEntity] = []
    relationships: list[MetadataRelationship] = []
    checkpoint: str | None = None
    content_hash: str | None = None
    reconcile: MetadataReconcile = MetadataReconcile()
    backfeed: MetadataBackfeed = MetadataBackfeed()


# -- the deduplication plan (ids and counts only) ----------------------------------


class DedupeGroup(BaseModel):
    """One duplicate group: the copy to keep and the copies to trash."""

    keep: str
    drop: list[str] = []


class DedupePlanSummary(BaseModel):
    """The deduplication plan: item ids and counts, never item contents."""

    scanned: int = 0
    loose: bool = False
    duplicate_groups: int = 0
    extra_copies: int = 0
    groups: list[DedupeGroup] = []


# -- per-family models for the hand-registered GET route tools ----------------------
#
# Every field is optional and every model is an allowlist: the projection
# picks only these fields from the upstream payload, so a partial or alien
# response validates as the empty model (fail closed). Fields are identifiers,
# type codes, lifecycle timestamps, counts and status flags only — never
# names, emails, usernames, URLs or free text of vault content, and never a
# field named secret, token, password, key or credential.


class ServerConfigInfo(BaseModel):
    """The server version from ``/api/config`` — the rest of the config is dropped."""

    version: str | None = None


class AutoEnrollStatus(BaseModel):
    """Whether the organization auto-enrolls new members."""

    enabled: bool | None = None


class BillingMeta(BaseModel):
    """Organization billing identifiers and the billing period end."""

    organizationId: str | None = None
    expirationDate: str | None = None


class BillingWarnings(BaseModel):
    """How many billing warning banners the organization has."""

    count: int | None = None


class DeviceMeta(BaseModel):
    """One device: identifier, device-type code and creation date."""

    id: str | None = None
    type: int | None = None
    creationDate: str | None = None


class DeviceVerificationSettings(BaseModel):
    """Whether new-device email verification is on."""

    enabled: bool | None = None


class DiagnosticsConfigInfo(BaseModel):
    """The sanitized diagnostics config: version only."""

    version: str | None = None


class DiagnosticsHttpInfo(BaseModel):
    """The diagnostics HTTP echo: the status code it answered with."""

    status: int | None = None


class EmergencyAccessRef(BaseModel):
    """One emergency-access grant reduced to id and status code."""

    id: str | None = None
    status: int | None = None


class GroupRef(BaseModel):
    """One organization group: id, name and whether it has full access."""

    id: str | None = None
    name: str | None = None
    accessAll: bool | None = None


class KnownDeviceStatus(BaseModel):
    """Whether the asked device identifier is known."""

    known: bool | None = None


class OrgExportStatus(BaseModel):
    """The organization export's status."""

    status: str | None = None


class OrganizationMeta(BaseModel):
    """Organization status flags and creation date — never its name or billing data."""

    id: str | None = None
    enabled: bool | None = None
    useDirectory: bool | None = None
    usersGetPolicies: bool | None = None
    usersEncrypt: bool | None = None
    usersServeNist: bool | None = None
    creationDate: str | None = None


class KeyEnvelopeStatus(BaseModel):
    """The closed statement of the key-material endpoints.

    Their responses are key material (organization keys, public RSA keys);
    nothing of it is safe to serve, so the projection yields exactly this
    one fixed field and drops the whole payload.
    """

    withheld: bool = True


class PolicyMeta(BaseModel):
    """One policy: id, policy-type code and whether it is enabled."""

    id: str | None = None
    type: int | None = None
    enabled: bool | None = None


class MemberMeta(BaseModel):
    """One organization member: id, status code and email-verification flag."""

    id: str | None = None
    status: int | None = None
    emailVerified: bool | None = None


class HibpBreachStatus(BaseModel):
    """Whether the Have I Been Pwned lookup found a breach."""

    found: bool | None = None


class IconStatus(BaseModel):
    """Whether the favicon was served from the local cache."""

    cached: bool | None = None


class SsoPrevalidateStatus(BaseModel):
    """Whether the SSO organization identifier pre-validates."""

    verified: bool | None = None


class ProfileMeta(BaseModel):
    """Own profile reduced to id and account status flags — never name or email."""

    id: str | None = None
    emailVerified: bool | None = None
    premiumStatus: int | None = None


# -- projection --------------------------------------------------------------------


def project_object(model: type[BaseModel], raw: Any) -> dict[str, Any]:
    """Build one closed model from an upstream payload by allowlist.

    Only the fields the model names are picked from ``raw``; every other
    upstream field is dropped, so a new upstream field cannot leak. A
    non-object upstream payload validates as the empty model (fail closed).
    """
    if not isinstance(raw, dict):
        raw = {}
    picked = {name: raw[name] for name in model.model_fields if name in raw}
    return model.model_validate(picked).model_dump(exclude_none=True)


def project_list(model: type[BaseModel], raw: Any) -> dict[str, Any]:
    """Serve a list response as the closed ``{"data": [...]}`` envelope.

    Upstream lists arrive either bare or wrapped in Bitwarden's ListResponse
    ``{"data": [...]}``; both are projected element by element through the
    same allowlist.
    """
    if isinstance(raw, dict) and isinstance(raw.get("data"), list):
        elements: list[Any] = raw["data"]
    elif isinstance(raw, list):
        elements = raw
    else:
        elements = []
    return {"data": [project_object(model, element) for element in elements]}


def list_schema(model: type[BaseModel]) -> dict[str, Any]:
    """The declared output schema of the ``{"data": [...]}`` envelope."""
    return {
        "type": "object",
        "properties": {
            "data": {"type": "array", "items": model.model_json_schema()},
        },
        "required": ["data"],
        "title": f"{model.__name__}DataList",
    }

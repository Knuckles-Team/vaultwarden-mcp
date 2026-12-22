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
    """One attachment reduced to its identifier and size.

    The attachment's download URL is credential-capable (it grants the bytes)
    and its file name is vault content; neither is served.
    """

    id: str | None = None
    size: int | None = None
    sizeName: str | None = None


class FolderRef(BaseModel):
    """One folder: id, name and revision date — the read exception.

    Folder names and ids are structural container metadata, not vault item
    content. The route tools serve the name as the server returns it, which
    is the encrypted string; ``vaultwarden_folders_list_folders`` serves the
    decrypted name.
    """

    id: str | None = None
    name: str | None = None
    revisionDate: str | None = None


class CollectionRef(BaseModel):
    """One collection: ids, encrypted name and the caller's access flags."""

    id: str | None = None
    organizationId: str | None = None
    name: str | None = None
    readOnly: bool | None = None
    hidePasswords: bool | None = None
    manage: bool | None = None


class VersionInfo(BaseModel):
    """The server's name and version string (read exception)."""

    server: str | None = None
    version: str | None = None


class ServerHealth(BaseModel):
    """The liveness reply: the server answers with its clock reading."""

    alive: bool | None = None
    date: str | None = None


class ServerTime(BaseModel):
    """The server clock reading, as text and as epoch milliseconds."""

    date: str | None = None
    epochMs: int | None = None


class RevisionDateInfo(BaseModel):
    """The account revision timestamp, as epoch milliseconds and as text."""

    revisionDateMs: int | None = None
    revisionDate: str | None = None


# -- envelopes for the hand-written crypto-backend tools -------------------------


class CipherItemList(BaseModel):
    """``{"items": [...]}`` — the projected vault item listing."""

    items: list[CipherRef] = []


class CipherItem(BaseModel):
    """``{"item": {...}}`` — one projected vault item.

    ``item`` is optional because a refused call returns the refusal instead.
    """

    item: CipherRef | None = None


class FolderList(BaseModel):
    """The projected folder listing and how many folders it holds."""

    count: int = 0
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
    """The advertised version from ``/api/config`` — the rest is dropped."""

    version: str | None = None
    gitHash: str | None = None


class AutoEnrollStatus(BaseModel):
    """Whether the organization auto-enrolls members in account recovery."""

    id: str | None = None
    resetPasswordEnabled: bool | None = None


class BillingMeta(BaseModel):
    """The self-hosted billing facts the server reports."""

    organizationOccupiedSeats: int | None = None
    isOnSecretsManagerStandalone: bool | None = None


class BillingWarnings(BaseModel):
    """How many billing warning banners the organization has."""

    count: int | None = None


class DeviceMeta(BaseModel):
    """One device: identifier, device-type code, creation date and trust flag."""

    id: str | None = None
    type: int | None = None
    creationDate: str | None = None
    isTrusted: bool | None = None


class DeviceVerificationSettings(BaseModel):
    """Whether new-device email verification is offered and on."""

    isDeviceVerificationSectionEnabled: bool | None = None
    unknownDeviceVerificationEnabled: bool | None = None


class DiagnosticsConfigInfo(BaseModel):
    """The feature switches of the diagnostics config — booleans only.

    The full reply also holds host names, addresses and masked credentials;
    none of them is in the allowlist.
    """

    web_vault_enabled: bool | None = None
    sends_allowed: bool | None = None
    signups_allowed: bool | None = None
    invitations_allowed: bool | None = None
    emergency_access_allowed: bool | None = None
    org_events_enabled: bool | None = None
    org_groups_enabled: bool | None = None
    sso_enabled: bool | None = None


class DiagnosticsHttpInfo(BaseModel):
    """The diagnostics HTTP echo: the status code it answered with.

    The endpoint answers with the error code it was asked for, so a call with
    an error code raises that error instead of returning this model.
    """

    status: int | None = None


class EmergencyAccessRef(BaseModel):
    """One emergency-access grant: ids, status and type codes, wait time."""

    id: str | None = None
    status: int | None = None
    type: int | None = None
    waitTimeDays: int | None = None
    grantorId: str | None = None
    granteeId: str | None = None


class GroupRef(BaseModel):
    """One organization group: ids, name and whether it has full access."""

    id: str | None = None
    organizationId: str | None = None
    name: str | None = None
    accessAll: bool | None = None


class KnownDeviceStatus(BaseModel):
    """Whether the asked device identifier is known."""

    known: bool | None = None


class OrgExportStatus(BaseModel):
    """How much the organization export holds — never the exported content."""

    collectionCount: int | None = None
    cipherCount: int | None = None


class OrganizationMeta(BaseModel):
    """Organization feature flags — never its name or billing address."""

    id: str | None = None
    planType: int | None = None
    selfHost: bool | None = None
    use2fa: bool | None = None
    useEvents: bool | None = None
    useGroups: bool | None = None
    usePolicies: bool | None = None
    useSso: bool | None = None
    useResetPassword: bool | None = None
    hasPublicAndPrivateKeys: bool | None = None


class KeyEnvelopeStatus(BaseModel):
    """The closed statement of the key-material endpoints.

    Their responses are key material (organization keys, public RSA keys);
    nothing of it is safe to serve, so the projection yields exactly this
    one fixed field and drops the whole payload.
    """

    withheld: bool = True


class PolicyMeta(BaseModel):
    """One policy: ids, policy-type code and whether it is enabled."""

    id: str | None = None
    organizationId: str | None = None
    type: int | None = None
    enabled: bool | None = None


class MemberMeta(BaseModel):
    """One organization member: ids, status and role codes, access flags."""

    id: str | None = None
    userId: str | None = None
    status: int | None = None
    type: int | None = None
    accessAll: bool | None = None
    twoFactorEnabled: bool | None = None
    resetPasswordEnrolled: bool | None = None


class AdminUserMeta(BaseModel):
    """One instance account as the admin API sees it — never name or email."""

    id: str | None = None
    status: int | None = None
    userEnabled: bool | None = None
    emailVerified: bool | None = None
    twoFactorEnabled: bool | None = None
    createdAt: str | None = None
    lastActive: str | None = None


class CollectionAccessRef(BaseModel):
    """One member's access to a collection: the member id and access flags."""

    id: str | None = None
    readOnly: bool | None = None
    hidePasswords: bool | None = None
    manage: bool | None = None


class EventRef(BaseModel):
    """One audit event: type code, time and the ids it names — never the IP."""

    type: int | None = None
    date: str | None = None
    actingUserId: str | None = None
    userId: str | None = None
    organizationId: str | None = None
    organizationUserId: str | None = None
    cipherId: str | None = None
    collectionId: str | None = None
    groupId: str | None = None
    policyId: str | None = None
    deviceType: int | None = None


class AuthRequestRef(BaseModel):
    """One login-with-device request: who asks from what, never its keys."""

    id: str | None = None
    requestDeviceType: str | None = None
    creationDate: str | None = None
    responseDate: str | None = None
    requestApproved: bool | None = None


class SendRef(BaseModel):
    """One Send: ids, limits and dates — never its access id, name or content."""

    id: str | None = None
    type: int | None = None
    authType: int | None = None
    accessCount: int | None = None
    maxAccessCount: int | None = None
    disabled: bool | None = None
    hideEmail: bool | None = None
    revisionDate: str | None = None
    expirationDate: str | None = None
    deletionDate: str | None = None


class TwoFactorRef(BaseModel):
    """One two-factor provider: its type code and whether it is on."""

    type: int | None = None
    enabled: bool | None = None


class PlanRef(BaseModel):
    """One plan the server offers."""

    type: int | None = None
    product: int | None = None
    name: str | None = None
    maxUsers: int | None = None


class VerifiedSsoDomainRef(BaseModel):
    """One domain with verified SSO."""

    organizationIdentifier: str | None = None
    domainName: str | None = None


class GlobalDomainRef(BaseModel):
    """One built-in equivalent-domain set: its type code and exclusion flag."""

    type: int | None = None
    excluded: bool | None = None


class EquivalentDomainSettings(BaseModel):
    """The equivalent-domain settings.

    The person's own domain lists show which sites they use, so only their
    count is served.
    """

    ownDomainSets: int | None = None
    globalEquivalentDomains: list[GlobalDomainRef] | None = None


class HibpBreachRef(BaseModel):
    """One breach the lookup reported."""

    name: str | None = None
    title: str | None = None
    domain: str | None = None
    breachDate: str | None = None
    pwnCount: int | None = None


class HibpBreachStatus(BaseModel):
    """The breach lookup's answer.

    ``checked`` is false when the server has no lookup key: it then answers
    with a placeholder entry, which is not a breach, and ``found`` is absent.
    """

    checked: bool | None = None
    found: bool | None = None
    breaches: list[HibpBreachRef] | None = None


class IconStatus(BaseModel):
    """The status code of the favicon fetch; the image itself is not served."""

    status: int | None = None


class SsoPrevalidateStatus(BaseModel):
    """Whether the server accepted the SSO pre-validation."""

    verified: bool | None = None


class ProfileMeta(BaseModel):
    """Own profile reduced to id and account status flags — never name or email."""

    id: str | None = None
    status: int | None = None
    emailVerified: bool | None = None
    premium: bool | None = None
    twoFactorEnabled: bool | None = None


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
    same allowlist. ``continuationToken`` is the paging cursor of the audit
    event lists; it is served when the reply carries one, because the next
    page cannot be asked for without it.
    """
    cursor = raw.get("continuationToken") if isinstance(raw, dict) else None
    if isinstance(raw, dict) and isinstance(raw.get("data"), list):
        elements: list[Any] = raw["data"]
    elif isinstance(raw, list):
        elements = raw
    else:
        elements = []
    page: dict[str, Any] = {
        "data": [project_object(model, element) for element in elements]
    }
    if isinstance(cursor, str) and cursor:
        page["continuationToken"] = cursor
    return page


def list_schema(model: type[BaseModel]) -> dict[str, Any]:
    """The declared output schema of the ``{"data": [...]}`` envelope.

    No field is ``required``: a gated tool returns its refusal through the
    same schema, and a client rejects a refusal that misses a required field.
    """
    return {
        "type": "object",
        "properties": {
            "data": {"type": "array", "items": model.model_json_schema()},
            "continuationToken": {"type": "string"},
        },
        "title": f"{model.__name__}DataList",
    }

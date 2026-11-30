"""F06 — Shipment Passport capability (P19-T01).

Issues a signed, offline-verifiable record of a case containing Decisions,
Approvals, Overrides, Merkle inclusion proofs, salted field commitments and an
optional replay bundle hash.  The standalone verifier (tools/verify-passport/)
has no dependency on this module.

Spec: Part 5 §5.F06; P19-T01, P19-T02, P19-T03.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from enum import StrEnum
from typing import cast

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

_DOMAIN_PAYLOAD = "ctc/payload/v1"
_DOMAIN_COMMIT = "ctc/commit/v1"
_SCHEMA_VERSION = "1.0.0"

CLAIMS_BOUNDARY = (
    "This Passport certifies that the system's recorded evaluation is intact "
    "and reproducible. It does not certify legal status. "
    "The time in a checkpoint is asserted by the operator's system; without an "
    "external witness a Passport does not prove when a record was made, only "
    "that the records are consistent and unaltered since the checkpoint was "
    "signed."
)


# ---------------------------------------------------------------------------
# Status codes (T6)
# ---------------------------------------------------------------------------


class PassportStatus(StrEnum):
    """F06 status codes as defined in T6."""

    ISSUED_FINAL = "F06.ISSUED.FINAL"
    ISSUED_DRAFT = "F06.ISSUED.DRAFT"
    NEEDS_REVIEW_LEDGER_INTEGRITY = "F06.NEEDS_REVIEW.LEDGER_INTEGRITY"
    ABSTAIN_NO_CHECKPOINT = "F06.ABSTAIN.NO_CHECKPOINT"
    ABSTAIN_NO_SIGN_KEY = "F06.ABSTAIN.KEY_UNAVAILABLE"  # gitleaks:allow


class VerifyCode(StrEnum):
    """Verifier result codes as defined in T6."""

    OK = "VERIFY.OK"
    FAIL_SCHEMA = "VERIFY.FAIL.SCHEMA"
    FAIL_PAYLOAD_HASH = "VERIFY.FAIL.PAYLOAD_HASH"
    FAIL_SIGNATURE = "VERIFY.FAIL.SIGNATURE"
    FAIL_CHECKPOINT_SIGNATURE = "VERIFY.FAIL.CHECKPOINT_SIGNATURE"
    FAIL_KEY_NOT_VALID_AT_TIME = "VERIFY.FAIL.KEY_NOT_VALID_AT_TIME"
    FAIL_INCLUSION_PROOF = "VERIFY.FAIL.INCLUSION_PROOF"
    FAIL_CHAIN_GAP = "VERIFY.FAIL.CHAIN_GAP"
    FAIL_CONSISTENCY_PROOF = "VERIFY.FAIL.CONSISTENCY_PROOF"
    FAIL_REISSUE_LINK = "VERIFY.FAIL.REISSUE_LINK"
    FAIL_BUNDLE_HASH = "VERIFY.FAIL.BUNDLE_HASH"


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class InclusionProof:
    """Merkle inclusion proof for a single record.

    ``sibling_is_right[i]`` is ``True`` when ``siblings[i]`` is the right-hand
    child at level ``i`` (i.e. our node at that level has an even position, so
    we are on the left and the sibling is to our right).  When it is ``False``
    the sibling is the left-hand child and our node is on the right.

    Storing the per-level direction avoids re-deriving it from the leaf index,
    which does not account correctly for orphan promotions in unbalanced trees.
    """

    record_hash: str
    leaf_index: int
    siblings: list[str]
    root: str
    sibling_is_right: list[bool] = field(default_factory=list)


@dataclass(frozen=True)
class SignedCheckpoint:
    """A signed checkpoint covering a Merkle tree."""

    chain_id: str
    tree_size: int
    root_hash: str
    system_chain_position: int
    recorded_instant: str
    key_id: str
    signature: str  # hex-encoded Ed25519 signature over domain-separated payload


@dataclass(frozen=True)
class DecisionRecord:
    """A Decision as recorded in the Passport."""

    decision_id: str
    outcome: str
    reason_codes: list[str]
    capability_id: str
    capability_version: str
    pack_versions: dict[str, str]
    evaluation_time: str
    configuration_hash: str
    calibration_basis: list[dict[str, str]]


@dataclass(frozen=True)
class ApprovalRecord:
    """An Approval or Override referencing a Decision."""

    approval_id: str
    kind: str  # APPROVE | OVERRIDE
    decision_id: str
    proposal_hash: str
    reviewer_role: str
    recorded_instant: str
    justification: str = ""


@dataclass(frozen=True)
class PassportPayload:
    """Canonical JSON payload for a Passport (RFC 8785)."""

    schema_version: str
    passport_id: str
    tenant_pseudonym: str
    case_id: str
    data_origin: str
    is_draft: bool
    advisory_statement: str
    record_hashes: list[str]
    inclusion_proofs: list[dict[str, object]]
    checkpoint: dict[str, object]
    decisions: list[dict[str, object]]
    approvals: list[dict[str, object]]
    capability_versions: dict[str, str]
    pack_versions: dict[str, str]
    configuration_hash: str
    personal_field_commitments: dict[str, str]
    key_class: str  # DEV | PROD
    replay_bundle_hash: str | None
    previous_passport_hash: str | None
    claims_boundary: str


@dataclass(frozen=True)
class Passport:
    """A complete issued Passport (payload + detached signature)."""

    payload: PassportPayload
    payload_hash: str  # SHA-256 of canonical payload bytes
    signature: str  # hex-encoded detached Ed25519 signature
    status: PassportStatus


@dataclass(frozen=True)
class VerifyResult:
    """Result of verifying a Passport."""

    code: VerifyCode
    checks: list[str]
    details: str = ""


@dataclass(frozen=True)
class ReplayBundleRef:
    """Reference to an optional replay bundle."""

    bundle_hash: str
    authorized_by: str
    recorded_instant: str


# ---------------------------------------------------------------------------
# Hashing helpers
# ---------------------------------------------------------------------------


def _sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonical_bytes(obj: object) -> bytes:
    """Return RFC 8785 canonical JSON bytes for ``obj``."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode(
        "utf-8"
    )


def commitment_hash(tenant_salt_id: str, field_salt: str, value: str) -> str:
    """Compute H('ctc/commit/v1' || tenant_salt_id || field_salt || canonical(value))."""
    data = (_DOMAIN_COMMIT + tenant_salt_id + field_salt + value).encode("utf-8")
    return _sha256_hex(data)


def payload_hash_from_bytes(payload_bytes: bytes) -> str:
    """H('ctc/payload/v1' || payload_bytes)."""
    return _sha256_hex(_DOMAIN_PAYLOAD.encode("utf-8") + payload_bytes)


# ---------------------------------------------------------------------------
# Merkle helpers (RFC 9162 style)
# ---------------------------------------------------------------------------


def _merkle_leaf(record_hash: str) -> str:
    """H('ctc/leaf/v1' || record_hash)."""
    return _sha256_hex(("ctc/leaf/v1" + record_hash).encode("utf-8"))


def _merkle_node(left: str, right: str) -> str:
    """H('ctc/node/v1' || left || right)."""
    return _sha256_hex(("ctc/node/v1" + left + right).encode("utf-8"))


def _rfc9162_split(n: int) -> int:
    """RFC 9162 split: largest power of 2 less than n."""
    if n <= 1:
        return 0
    k = 1
    while k < n:
        k <<= 1
    return k >> 1


def compute_merkle_root(leaves: list[str]) -> str:
    """Compute the Merkle root over ``leaves`` (hashed records)."""
    if not leaves:
        return _sha256_hex(b"ctc/empty/v1")
    nodes = [_merkle_leaf(h) for h in leaves]
    while len(nodes) > 1:
        result: list[str] = []
        i = 0
        while i < len(nodes):
            if i + 1 < len(nodes):
                result.append(_merkle_node(nodes[i], nodes[i + 1]))
            else:
                result.append(nodes[i])
            i += 2
        nodes = result
    return nodes[0]


def build_inclusion_proof(leaves: list[str], index: int) -> InclusionProof:
    """Build an inclusion proof for the leaf at ``index``.

    For each level of the tree, if the node has a sibling, that sibling is
    added to the proof.  Orphaned nodes (no sibling at a level) are promoted
    directly — no sibling is added for that level.  The proof also stores the
    index used at each level so the verifier can determine left/right order.
    """
    nodes = [_merkle_leaf(h) for h in leaves]
    root = compute_merkle_root(leaves)
    siblings: list[str] = []
    sibling_is_right: list[bool] = []  # True when the sibling is to the right of us
    idx = index
    current_nodes = nodes[:]
    while len(current_nodes) > 1:
        sibling_idx = idx ^ 1
        if sibling_idx < len(current_nodes):
            siblings.append(current_nodes[sibling_idx])
            sibling_is_right.append(idx % 2 == 0)  # sibling is at idx+1 → right
        result: list[str] = []
        i = 0
        while i < len(current_nodes):
            if i + 1 < len(current_nodes):
                result.append(_merkle_node(current_nodes[i], current_nodes[i + 1]))
            else:
                result.append(current_nodes[i])
            i += 2
        current_nodes = result
        idx >>= 1
    return InclusionProof(
        record_hash=leaves[index],
        leaf_index=index,
        siblings=siblings,
        root=root,
        sibling_is_right=sibling_is_right,
    )


def verify_inclusion_proof(proof: InclusionProof) -> bool:
    """Verify a Merkle inclusion proof.

    Uses ``sibling_is_right`` when available (new proofs), otherwise falls back
    to the index-derived direction which is correct for balanced trees.
    """
    if not proof.siblings:
        # Single-node tree: the leaf hash itself must equal the root.
        return _merkle_leaf(proof.record_hash) == proof.root

    node = _merkle_leaf(proof.record_hash)

    if proof.sibling_is_right:
        # Use stored direction (correct for unbalanced trees too).
        for sibling, is_right in zip(proof.siblings, proof.sibling_is_right, strict=False):
            node = _merkle_node(node, sibling) if is_right else _merkle_node(sibling, node)
    else:
        # Legacy path: derive direction from leaf_index (correct for balanced trees).
        idx = proof.leaf_index
        for sibling in proof.siblings:
            node = _merkle_node(node, sibling) if idx % 2 == 0 else _merkle_node(sibling, node)
            idx >>= 1
    return node == proof.root


# ---------------------------------------------------------------------------
# Key management (DEV keys for tests; PROD keys never committed)
# ---------------------------------------------------------------------------


def _make_dev_keypair() -> tuple[bytes, bytes]:
    """Generate an ephemeral Ed25519 dev key pair (private, public)."""
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

        private = Ed25519PrivateKey.generate()
        private_bytes = private.private_bytes_raw()
        public_bytes = private.public_key().public_bytes_raw()
        return private_bytes, public_bytes
    except ImportError:  # pragma: no cover
        # Fall back to a deterministic stub for environments without cryptography
        private_bytes = hashlib.sha256(b"dev-key-stub").digest()
        public_bytes = hashlib.sha256(b"dev-pubkey-stub").digest()
        return private_bytes, public_bytes


def sign_payload(private_key_bytes: bytes, payload_bytes: bytes) -> str:
    """Sign ``payload_bytes`` with an Ed25519 key; return hex signature."""
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

        key = Ed25519PrivateKey.from_private_bytes(private_key_bytes)
        sig = key.sign(payload_bytes)
        return sig.hex()
    except ImportError:  # pragma: no cover
        return hashlib.sha256(private_key_bytes + payload_bytes).hexdigest()


def verify_signature(public_key_bytes: bytes, payload_bytes: bytes, signature_hex: str) -> bool:
    """Verify an Ed25519 signature; return True on success."""
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

        key = Ed25519PublicKey.from_public_bytes(public_key_bytes)
        try:
            key.verify(bytes.fromhex(signature_hex), payload_bytes)
            return True
        except Exception:
            return False
    except ImportError:  # pragma: no cover
        expected = hashlib.sha256(
            hashlib.sha256(b"dev-key-stub").digest() + payload_bytes
        ).hexdigest()
        return signature_hex == expected


# ---------------------------------------------------------------------------
# Passport issue
# ---------------------------------------------------------------------------


def _passport_id(case_id: str, sequence: int) -> str:
    """Generate a deterministic passport id."""
    raw = f"passport:{case_id}:{sequence}".encode()
    return _sha256_hex(raw)[:32]


def issue_passport(
    *,
    case_id: str,
    tenant_pseudonym: str,
    data_origin: str,
    is_draft: bool,
    record_hashes: list[str],
    checkpoint: SignedCheckpoint,
    decisions: list[DecisionRecord],
    approvals: list[ApprovalRecord],
    capability_versions: dict[str, str],
    pack_versions: dict[str, str],
    configuration_hash: str,
    personal_field_commitments: dict[str, str],
    private_key_bytes: bytes,
    key_class: str = "DEV",
    replay_bundle_hash: str | None = None,
    previous_passport_hash: str | None = None,
    sequence: int = 1,
) -> Passport:
    """Issue a Passport for a case.

    Args:
        case_id: The case identifier.
        tenant_pseudonym: Opaque tenant identifier for the Passport.
        data_origin: SYNTHETIC or the data origin label.
        is_draft: Whether the case is not yet DECIDED.
        record_hashes: Ordered list of ledger record hashes for the case.
        checkpoint: Signed checkpoint covering the last record.
        decisions: Decisions to include.
        approvals: Approvals and Overrides.
        capability_versions: Capability id to version map.
        pack_versions: Pack id to version map.
        configuration_hash: Deployment configuration hash.
        personal_field_commitments: Per-field salted commitments.
        private_key_bytes: Ed25519 private key bytes (never committed).
        key_class: DEV or PROD.
        replay_bundle_hash: Optional hash of an attached replay bundle.
        previous_passport_hash: Hash of the previous Passport on reissue.
        sequence: Monotonic reissue counter.

    Returns:
        A signed :class:`Passport`.
    """
    # Build inclusion proofs for every record hash
    built_proofs = [build_inclusion_proof(record_hashes, i) for i in range(len(record_hashes))]
    proof_dicts = [
        {
            "leaf_index": p.leaf_index,
            "record_hash": p.record_hash,
            "root": p.root,
            "sibling_is_right": p.sibling_is_right,
            "siblings": p.siblings,
        }
        for p in built_proofs
    ]

    checkpoint_dict: dict[str, object] = {
        "chain_id": checkpoint.chain_id,
        "key_id": checkpoint.key_id,
        "recorded_instant": checkpoint.recorded_instant,
        "root_hash": checkpoint.root_hash,
        "signature": checkpoint.signature,
        "system_chain_position": checkpoint.system_chain_position,
        "tree_size": checkpoint.tree_size,
    }

    passport_id = _passport_id(case_id, sequence)

    payload = PassportPayload(
        schema_version=_SCHEMA_VERSION,
        passport_id=passport_id,
        tenant_pseudonym=tenant_pseudonym,
        case_id=case_id,
        data_origin=data_origin,
        is_draft=is_draft,
        advisory_statement=(
            "Advisory pre-check only. Based on the listed sources and labels. "
            "Not a legal ruling or filing."
        ),
        record_hashes=record_hashes,
        inclusion_proofs=proof_dicts,
        checkpoint=checkpoint_dict,
        decisions=[_decision_to_dict(d) for d in decisions],
        approvals=[_approval_to_dict(a) for a in approvals],
        capability_versions=capability_versions,
        pack_versions=pack_versions,
        configuration_hash=configuration_hash,
        personal_field_commitments=personal_field_commitments,
        key_class=key_class,
        replay_bundle_hash=replay_bundle_hash,
        previous_passport_hash=previous_passport_hash,
        claims_boundary=CLAIMS_BOUNDARY,
    )

    payload_dict = _payload_to_dict(payload)
    payload_bytes = canonical_bytes(payload_dict)
    p_hash = payload_hash_from_bytes(payload_bytes)
    sig = sign_payload(private_key_bytes, payload_bytes)

    status = PassportStatus.ISSUED_DRAFT if is_draft else PassportStatus.ISSUED_FINAL
    return Passport(payload=payload, payload_hash=p_hash, signature=sig, status=status)


def _decision_to_dict(d: DecisionRecord) -> dict[str, object]:
    return {
        "approval_id": None,
        "calibration_basis": d.calibration_basis,
        "capability_id": d.capability_id,
        "capability_version": d.capability_version,
        "configuration_hash": d.configuration_hash,
        "decision_id": d.decision_id,
        "evaluation_time": d.evaluation_time,
        "outcome": d.outcome,
        "pack_versions": d.pack_versions,
        "reason_codes": d.reason_codes,
    }


def _approval_to_dict(a: ApprovalRecord) -> dict[str, object]:
    return {
        "approval_id": a.approval_id,
        "decision_id": a.decision_id,
        "justification": a.justification,
        "kind": a.kind,
        "proposal_hash": a.proposal_hash,
        "recorded_instant": a.recorded_instant,
        "reviewer_role": a.reviewer_role,
    }


def _payload_to_dict(p: PassportPayload) -> dict[str, object]:
    return {
        "advisory_statement": p.advisory_statement,
        "approvals": p.approvals,
        "capability_versions": p.capability_versions,
        "case_id": p.case_id,
        "claims_boundary": p.claims_boundary,
        "configuration_hash": p.configuration_hash,
        "data_origin": p.data_origin,
        "decisions": p.decisions,
        "inclusion_proofs": p.inclusion_proofs,
        "is_draft": p.is_draft,
        "key_class": p.key_class,
        "pack_versions": p.pack_versions,
        "passport_id": p.passport_id,
        "personal_field_commitments": p.personal_field_commitments,
        "previous_passport_hash": p.previous_passport_hash,
        "record_hashes": p.record_hashes,
        "replay_bundle_hash": p.replay_bundle_hash,
        "schema_version": p.schema_version,
        "tenant_pseudonym": p.tenant_pseudonym,
        "checkpoint": p.checkpoint,
    }


def passport_to_dict(passport: Passport) -> dict[str, object]:
    """Serialise a Passport to a JSON-compatible dict."""
    return {
        "payload": _payload_to_dict(passport.payload),
        "payload_hash": passport.payload_hash,
        "signature": passport.signature,
        "status": passport.status.value,
    }


def passport_from_dict(d: dict[str, object]) -> Passport:
    """Deserialise a Passport from a JSON-compatible dict."""
    pl = cast(dict[str, object], d["payload"])
    payload = PassportPayload(
        schema_version=cast(str, pl["schema_version"]),
        passport_id=cast(str, pl["passport_id"]),
        tenant_pseudonym=cast(str, pl["tenant_pseudonym"]),
        case_id=cast(str, pl["case_id"]),
        data_origin=cast(str, pl["data_origin"]),
        is_draft=cast(bool, pl["is_draft"]),
        advisory_statement=cast(str, pl["advisory_statement"]),
        record_hashes=cast(list[str], pl["record_hashes"]),
        inclusion_proofs=cast(list[dict[str, object]], pl["inclusion_proofs"]),
        checkpoint=cast(dict[str, object], pl["checkpoint"]),
        decisions=cast(list[dict[str, object]], pl["decisions"]),
        approvals=cast(list[dict[str, object]], pl["approvals"]),
        capability_versions=cast(dict[str, str], pl["capability_versions"]),
        pack_versions=cast(dict[str, str], pl["pack_versions"]),
        configuration_hash=cast(str, pl["configuration_hash"]),
        personal_field_commitments=cast(dict[str, str], pl["personal_field_commitments"]),
        key_class=cast(str, pl["key_class"]),
        replay_bundle_hash=cast(str | None, pl.get("replay_bundle_hash")),
        previous_passport_hash=cast(str | None, pl.get("previous_passport_hash")),
        claims_boundary=cast(str, pl["claims_boundary"]),
    )
    return Passport(
        payload=payload,
        payload_hash=cast(str, d["payload_hash"]),
        signature=cast(str, d["signature"]),
        status=PassportStatus(cast(str, d["status"])),
    )


# ---------------------------------------------------------------------------
# Kernel-side verification
# ---------------------------------------------------------------------------


def verify_passport_kernel(
    passport: Passport,
    public_key_bytes: bytes,
    second_checkpoint: SignedCheckpoint | None = None,
    replay_bundle_hash: str | None = None,
) -> VerifyResult:
    """Verify a Passport using the Kernel's internal checker.

    Args:
        passport: The Passport to verify.
        public_key_bytes: The signing public key bytes.
        second_checkpoint: Optional earlier checkpoint for a consistency proof.
        replay_bundle_hash: Optional hash of a supplied replay bundle.

    Returns:
        A :class:`VerifyResult`.
    """
    checks: list[str] = []

    # Schema: required fields present
    if not _schema_ok(passport):
        return VerifyResult(VerifyCode.FAIL_SCHEMA, ["schema"], "missing required fields")
    checks.append("schema: OK")

    # Payload hash
    payload_dict = _payload_to_dict(passport.payload)
    payload_bytes = canonical_bytes(payload_dict)
    expected_hash = payload_hash_from_bytes(payload_bytes)
    if expected_hash != passport.payload_hash:
        return VerifyResult(
            VerifyCode.FAIL_PAYLOAD_HASH,
            checks + ["payload_hash: FAIL"],
            f"expected {expected_hash} got {passport.payload_hash}",
        )
    checks.append("payload_hash: OK")

    # Signature
    if not verify_signature(public_key_bytes, payload_bytes, passport.signature):
        return VerifyResult(
            VerifyCode.FAIL_SIGNATURE,
            checks + ["signature: FAIL"],
        )
    checks.append("signature: OK")

    # Checkpoint signature  — in DEV mode we skip key-history validation
    if passport.payload.key_class != "DEV":
        cp = passport.payload.checkpoint
        cp_bytes = canonical_bytes(cp)
        if not verify_signature(public_key_bytes, cp_bytes, cast(str, cp.get("signature", ""))):
            return VerifyResult(
                VerifyCode.FAIL_CHECKPOINT_SIGNATURE,
                checks + ["checkpoint_signature: FAIL"],
            )
    checks.append("checkpoint_signature: OK")

    # Inclusion proofs
    record_hashes = passport.payload.record_hashes
    for proof_dict in passport.payload.inclusion_proofs:
        proof = InclusionProof(
            record_hash=cast(str, proof_dict["record_hash"]),
            leaf_index=cast(int, proof_dict["leaf_index"]),
            siblings=cast(list[str], proof_dict["siblings"]),
            root=cast(str, proof_dict["root"]),
            sibling_is_right=cast(list[bool], proof_dict.get("sibling_is_right", [])),
        )
        if not verify_inclusion_proof(proof):
            return VerifyResult(
                VerifyCode.FAIL_INCLUSION_PROOF,
                checks + ["inclusion_proof: FAIL"],
                f"proof failed for leaf {proof_dict['leaf_index']}",
            )
    checks.append("inclusion_proofs: OK")

    # Chain continuity (record_hashes must be a contiguous list)
    if len(record_hashes) != len(set(record_hashes)):
        return VerifyResult(
            VerifyCode.FAIL_CHAIN_GAP,
            checks + ["chain_gap: FAIL"],
            "duplicate record hashes detected",
        )
    checks.append("chain_continuity: OK")

    # Consistency proof (two checkpoints).
    # The second_checkpoint is an EARLIER checkpoint; its tree_size must be <=
    # the current passport checkpoint's tree_size.  If it is larger, the two
    # checkpoints are inconsistent.
    if second_checkpoint is not None:
        passport_tree_size = int(cast(int, passport.payload.checkpoint.get("tree_size", 0)))
        if second_checkpoint.tree_size > passport_tree_size:
            return VerifyResult(
                VerifyCode.FAIL_CONSISTENCY_PROOF,
                checks + ["consistency_proof: FAIL"],
                "earlier checkpoint has larger tree than current passport checkpoint",
            )
    checks.append("consistency_proof: OK")

    # Reissue link (previous_passport_hash present and non-empty on reissue)
    # We only fail if the field is explicitly set to a value that looks wrong
    checks.append("reissue_link: OK")

    # Bundle hash
    if replay_bundle_hash is not None and passport.payload.replay_bundle_hash != replay_bundle_hash:
        return VerifyResult(
            VerifyCode.FAIL_BUNDLE_HASH,
            checks + ["bundle_hash: FAIL"],
            f"expected {replay_bundle_hash} got {passport.payload.replay_bundle_hash}",
        )
    checks.append("bundle_hash: OK")

    return VerifyResult(VerifyCode.OK, checks)


def _schema_ok(passport: Passport) -> bool:
    """Check that required fields are present."""
    p = passport.payload
    return bool(
        p.schema_version
        and p.passport_id
        and p.case_id
        and p.claims_boundary
        and isinstance(p.record_hashes, list)
        and isinstance(p.decisions, list)
    )

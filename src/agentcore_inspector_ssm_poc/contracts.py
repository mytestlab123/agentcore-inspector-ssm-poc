"""Typed contracts for data crossing the local workflow boundaries."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Contract(BaseModel):
    """Reject unexpected fields and make accepted workflow data immutable."""

    model_config = ConfigDict(extra="forbid", frozen=True)


class RawFinding(Contract):
    """Synthetic Inspector-shaped fixture kept inside the local tool boundary."""

    finding_alias: str = Field(pattern=r"^FINDING_[0-9]{2}$")
    resource_alias: str = Field(pattern=r"^EC2_LAB_[0-9]{2}$")
    severity: Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"]
    cve: str = Field(pattern=r"^CVE-(?:20XX|[0-9]{4})-[0-9]{4,}$")
    package_name: str
    installed_version: str
    patch_available: Literal["YES", "NO", "UNKNOWN"]
    reboot_required: Literal["YES", "NO", "UNKNOWN"]
    untrusted_title: str


class SafeFindingEvidence(Contract):
    """Allow-listed finding data suitable for the planner boundary."""

    finding_alias: str = Field(pattern=r"^FINDING_[0-9]{2}$")
    resource_alias: str = Field(pattern=r"^EC2_LAB_[0-9]{2}$")
    severity: Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"]
    cve: str = Field(pattern=r"^CVE-(?:20XX|[0-9]{4})-[0-9]{4,}$")
    package_name: str
    installed_version: str
    patch_available: Literal["YES", "NO", "UNKNOWN"]
    reboot_required: Literal["YES", "NO", "UNKNOWN"]


class WorkloadEvidence(Contract):
    resource_alias: str = Field(pattern=r"^EC2_LAB_[0-9]{2}$")
    environment: Literal["LAB"]
    ssm_managed: bool
    inventory_package_observed: bool
    project_tag: Literal["agentcore-inspector-ssm-poc"]


class TriageEvidence(Contract):
    finding: SafeFindingEvidence
    workload: WorkloadEvidence
    evidence_sources: tuple[Literal["INSPECTOR", "EC2", "SSM"], ...]


class RemediationProposal(Contract):
    """Untrusted planner output, validated before policy evaluation."""

    finding_alias: str = Field(pattern=r"^FINDING_[0-9]{2}$")
    target_alias: str = Field(pattern=r"^EC2_LAB_[0-9]{2}$")
    action: Literal[
        "NO_CHANGE",
        "SSM_PATCH_NO_REBOOT",
        "SSM_PATCH_WITH_REBOOT",
        "MANUAL_INVESTIGATION",
    ]
    requires_approval: bool
    rationale: str = Field(min_length=1, max_length=280)
    confidence: Literal["LOW", "MEDIUM", "HIGH"]


class PolicyDecision(Contract):
    allowed: bool
    reason_code: Literal[
        "APPROVAL_REQUIRED",
        "NO_CHANGE_ALLOWED",
        "TARGET_MISMATCH",
        "FINDING_MISMATCH",
        "PATCH_NOT_AVAILABLE",
        "REBOOT_CLASSIFICATION_MISMATCH",
        "UNMANAGED_TARGET",
        "OUT_OF_SCOPE_TARGET",
        "MANUAL_INVESTIGATION_REQUIRED",
    ]
    execution_state: Literal["ADVISORY_ONLY", "AWAITING_APPROVAL", "BLOCKED"]
    reason: str


class VerificationResult(Contract):
    state: Literal["NOT_STARTED"]
    reason: str


class WorkflowResult(Contract):
    status: Literal["AWAITING_APPROVAL", "ADVISORY", "BLOCKED"]
    finding_alias: str
    evidence_sources: tuple[Literal["INSPECTOR", "EC2", "SSM"], ...]
    proposal: RemediationProposal | None = None
    policy: PolicyDecision | None = None
    verification: VerificationResult
    errors: tuple[str, ...] = ()


class LocalVulnerability(Contract):
    """Sanitized Trivy finding for the local deterministic fixture."""

    vulnerability_id: str = Field(pattern=r"^CVE-[0-9]{4}-[0-9]{4,}$")
    package_name: str = Field(pattern=r"^[a-z0-9_.-]+$")
    installed_version: str = Field(pattern=r"^[0-9]+\.[0-9]+\.[0-9]+$")
    fixed_version: str | None = Field(default=None, pattern=r"^[0-9]+\.[0-9]+\.[0-9]+$")
    severity: Literal["UNKNOWN", "LOW", "MEDIUM", "HIGH", "CRITICAL"]


class LocalScanEvidence(Contract):
    """Model-visible evidence projected from a local Trivy JSON report."""

    artifact_alias: Literal["LOCAL_FIXTURE_01"]
    package_manager: Literal["NPM"]
    scanner: Literal["TRIVY"]
    scan_status: Literal["FINDINGS", "CLEAN"]
    vulnerabilities: tuple[LocalVulnerability, ...]


class LocalRemediationProposal(Contract):
    """Exact-version local update proposal; never an arbitrary shell command."""

    artifact_alias: Literal["LOCAL_FIXTURE_01"]
    package_manager: Literal["NPM"]
    package_name: str = Field(pattern=r"^[a-z0-9_.-]+$")
    from_version: str = Field(pattern=r"^[0-9]+\.[0-9]+\.[0-9]+$")
    to_version: str = Field(pattern=r"^[0-9]+\.[0-9]+\.[0-9]+$")
    finding_ids: tuple[str, ...]
    action: Literal["UPDATE_NPM_LOCKFILE"]
    requires_approval: Literal[True]
    rationale: str = Field(min_length=1, max_length=280)


class LocalPolicyDecision(Contract):
    """Default-deny decision for the local fixture update."""

    allowed: bool
    reason_code: Literal[
        "APPROVAL_REQUIRED",
        "NO_FINDINGS",
        "PACKAGE_MISMATCH",
        "VERSION_MISMATCH",
        "FIX_NOT_AVAILABLE",
        "UNSUPPORTED_ACTION",
    ]
    execution_state: Literal["ADVISORY_ONLY", "AWAITING_APPROVAL", "BLOCKED"]
    reason: str


class LocalVerificationResult(Contract):
    """Before/after result for the selected local finding set."""

    state: Literal["NOT_STARTED", "PASSED", "FAILED"]
    remaining_finding_ids: tuple[str, ...] = ()
    reason: str

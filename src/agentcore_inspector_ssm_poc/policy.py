"""Default-deny policy for a proposed remediation."""

from .contracts import PolicyDecision, RemediationProposal, TriageEvidence


def evaluate(proposal: RemediationProposal, evidence: TriageEvidence) -> PolicyDecision:
    """Return an advisory or approval state; this local slice never executes."""

    finding = evidence.finding
    workload = evidence.workload

    if proposal.finding_alias != finding.finding_alias:
        return _blocked("FINDING_MISMATCH", "Proposal is not bound to the selected finding.")
    if proposal.target_alias != finding.resource_alias:
        return _blocked("TARGET_MISMATCH", "Proposal target differs from the affected resource.")
    if workload.environment != "LAB" or workload.project_tag != "agentcore-inspector-ssm-poc":
        return _blocked("OUT_OF_SCOPE_TARGET", "Target is not the approved disposable lab.")
    if not workload.ssm_managed:
        return _blocked("UNMANAGED_TARGET", "Target is not managed by SSM.")
    if proposal.action.startswith("SSM_PATCH") and finding.patch_available != "YES":
        return _blocked("PATCH_NOT_AVAILABLE", "No patch is available for the selected finding.")
    if proposal.action == "SSM_PATCH_WITH_REBOOT" and finding.reboot_required != "YES":
        return _blocked(
            "REBOOT_CLASSIFICATION_MISMATCH",
            "Proposal adds reboot impact not supported by the evidence.",
        )
    if proposal.action == "SSM_PATCH_NO_REBOOT" and finding.reboot_required != "NO":
        return _blocked(
            "REBOOT_CLASSIFICATION_MISMATCH",
            "Proposal removes required reboot impact from the evidence.",
        )
    if proposal.action == "MANUAL_INVESTIGATION":
        return PolicyDecision(
            allowed=True,
            reason_code="MANUAL_INVESTIGATION_REQUIRED",
            execution_state="ADVISORY_ONLY",
            reason="Evidence does not support an SSM patch recommendation.",
        )
    if proposal.action == "NO_CHANGE":
        return PolicyDecision(
            allowed=True,
            reason_code="NO_CHANGE_ALLOWED",
            execution_state="ADVISORY_ONLY",
            reason="No change was proposed for the selected finding.",
        )
    if not proposal.requires_approval:
        return _blocked("APPROVAL_REQUIRED", "All patch actions require explicit human approval.")

    return PolicyDecision(
        allowed=True,
        reason_code="APPROVAL_REQUIRED",
        execution_state="AWAITING_APPROVAL",
        reason="Patch proposal is eligible only after a target-bound human approval.",
    )


def _blocked(reason_code: str, reason: str) -> PolicyDecision:
    return PolicyDecision(
        allowed=False,
        reason_code=reason_code,
        execution_state="BLOCKED",
        reason=reason,
    )

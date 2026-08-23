from pathlib import Path

from agentcore_inspector_ssm_poc.contracts import (
    LocalRemediationProposal,
    LocalScanEvidence,
    LocalVulnerability,
)
from agentcore_inspector_ssm_poc.local_workflow import evaluate, propose


def evidence() -> LocalScanEvidence:
    return LocalScanEvidence(
        artifact_alias="LOCAL_FIXTURE_01",
        package_manager="NPM",
        scanner="TRIVY",
        scan_status="FINDINGS",
        vulnerabilities=(
            LocalVulnerability(
                vulnerability_id="CVE-2021-23337",
                package_name="lodash",
                installed_version="4.17.20",
                fixed_version="4.17.21",
                severity="HIGH",
            ),
            LocalVulnerability(
                vulnerability_id="CVE-2020-28500",
                package_name="lodash",
                installed_version="4.17.20",
                fixed_version="4.17.21",
                severity="MEDIUM",
            ),
        ),
    )


def test_local_proposal_selects_one_exact_fixed_version() -> None:
    proposal = propose(evidence())

    assert proposal is not None
    assert proposal.package_name == "lodash"
    assert proposal.from_version == "4.17.20"
    assert proposal.to_version == "4.17.21"
    assert proposal.requires_approval is True


def test_local_policy_waits_for_approval() -> None:
    proposal = propose(evidence())
    assert proposal is not None

    decision = evaluate(proposal, evidence())

    assert decision.allowed is True
    assert decision.execution_state == "AWAITING_APPROVAL"


def test_local_policy_rejects_a_version_not_reported_as_fixed() -> None:
    proposal = LocalRemediationProposal(
        artifact_alias="LOCAL_FIXTURE_01",
        package_manager="NPM",
        package_name="lodash",
        from_version="4.17.20",
        to_version="9.9.9",
        finding_ids=("CVE-2021-23337",),
        action="UPDATE_NPM_LOCKFILE",
        requires_approval=True,
        rationale="Use an unrelated version.",
    )

    decision = evaluate(proposal, evidence(), approved=True)

    assert decision.allowed is False
    assert decision.reason_code == "FIX_NOT_AVAILABLE"

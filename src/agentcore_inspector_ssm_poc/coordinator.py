"""Small deterministic coordinator for triage, planning, and verification."""

from pydantic import ValidationError

from .contracts import (
    RemediationProposal,
    TriageEvidence,
    VerificationResult,
    WorkflowResult,
)
from .fixtures import FINDINGS, WORKLOADS
from .model import Planner, ScriptedPlanner
from .policy import evaluate
from .sanitization import sanitize_finding


class RemediationCoordinator:
    """Coordinate a local read-only workflow without calling AWS or a model API."""

    def __init__(self, planner: Planner | None = None) -> None:
        self.planner = planner or ScriptedPlanner()

    def run(self, finding_alias: str) -> WorkflowResult:
        finding = FINDINGS.get(finding_alias)
        if finding is None:
            return self._blocked(finding_alias, "Selected synthetic finding does not exist.")

        workload = WORKLOADS.get(finding.resource_alias)
        if workload is None:
            return self._blocked(finding_alias, "No synthetic workload exists for the finding.")

        evidence = TriageEvidence(
            finding=sanitize_finding(finding),
            workload=workload,
            evidence_sources=("INSPECTOR", "EC2", "SSM"),
        )
        try:
            proposal = RemediationProposal.model_validate(self.planner.propose(evidence))
        except ValidationError:
            return self._blocked(finding_alias, "Planner output did not match the remediation contract.")

        decision = evaluate(proposal, evidence)
        status = "AWAITING_APPROVAL" if decision.execution_state == "AWAITING_APPROVAL" else "ADVISORY"
        if not decision.allowed:
            status = "BLOCKED"

        return WorkflowResult(
            status=status,
            finding_alias=finding_alias,
            evidence_sources=evidence.evidence_sources,
            proposal=proposal,
            policy=decision,
            verification=VerificationResult(
                state="NOT_STARTED",
                reason="Local workflow does not execute SSM actions.",
            ),
        )

    @staticmethod
    def _blocked(finding_alias: str, error: str) -> WorkflowResult:
        return WorkflowResult(
            status="BLOCKED",
            finding_alias=finding_alias,
            evidence_sources=(),
            verification=VerificationResult(state="NOT_STARTED", reason="No action was executed."),
            errors=(error,),
        )

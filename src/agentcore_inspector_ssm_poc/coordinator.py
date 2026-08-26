"""Small deterministic coordinator for triage, planning, and verification."""

from pydantic import ValidationError

from .contracts import (
    RemediationProposal,
    TriageEvidence,
    VerificationResult,
    WorkflowResult,
)
from .model import Planner, ScriptedPlanner
from .policy import evaluate
from .sources import EvidenceSource, EvidenceSourceError, SyntheticEvidenceSource


class RemediationCoordinator:
    """Coordinate a local read-only workflow without calling AWS or a model API."""

    def __init__(
        self,
        planner: Planner | None = None,
        evidence_source: EvidenceSource | None = None,
    ) -> None:
        self.planner = planner or ScriptedPlanner()
        self.evidence_source = evidence_source or SyntheticEvidenceSource()

    def run(self, finding_alias: str) -> WorkflowResult:
        try:
            evidence = self.evidence_source.collect(finding_alias)
        except EvidenceSourceError as exc:
            return self._blocked(finding_alias, str(exc))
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

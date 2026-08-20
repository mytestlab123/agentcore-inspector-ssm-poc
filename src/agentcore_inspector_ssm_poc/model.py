"""Planner boundary with a deterministic local stand-in for a future model."""

from typing import Protocol

from .contracts import TriageEvidence


class Planner(Protocol):
    def propose(self, evidence: TriageEvidence) -> object: ...


class ScriptedPlanner:
    """Produce predictable proposals without a model API or AWS dependency."""

    def propose(self, evidence: TriageEvidence) -> object:
        finding = evidence.finding
        if (
            not evidence.workload.ssm_managed
            or finding.patch_available != "YES"
            or finding.reboot_required == "UNKNOWN"
        ):
            return {
                "finding_alias": finding.finding_alias,
                "target_alias": finding.resource_alias,
                "action": "MANUAL_INVESTIGATION",
                "requires_approval": False,
                "rationale": "SSM patching is not supported by the available evidence.",
                "confidence": "MEDIUM",
            }

        if finding.reboot_required == "YES":
            return {
                "finding_alias": finding.finding_alias,
                "target_alias": finding.resource_alias,
                "action": "SSM_PATCH_WITH_REBOOT",
                "requires_approval": True,
                "rationale": "A patch is available and reboot impact requires approval.",
                "confidence": "HIGH",
            }

        return {
            "finding_alias": finding.finding_alias,
            "target_alias": finding.resource_alias,
            "action": "SSM_PATCH_NO_REBOOT",
            "requires_approval": True,
            "rationale": "A patch is available and the fixture reports no reboot requirement.",
            "confidence": "HIGH",
        }

"""Deterministic projections for model-visible and evidence-visible data."""

from .contracts import RawFinding, SafeFindingEvidence


def sanitize_finding(finding: RawFinding) -> SafeFindingEvidence:
    """Drop untrusted free text before the finding enters planner context."""

    return SafeFindingEvidence(
        finding_alias=finding.finding_alias,
        resource_alias=finding.resource_alias,
        severity=finding.severity,
        cve=finding.cve,
        package_name=finding.package_name,
        installed_version=finding.installed_version,
        patch_available=finding.patch_available,
        reboot_required=finding.reboot_required,
    )

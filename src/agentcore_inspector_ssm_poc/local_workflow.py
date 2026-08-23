"""Local Trivy scan and exact-version remediation workflow.

This module is intentionally offline from AWS and model APIs. Trivy is used as
an evidence producer; its JSON is projected into typed, alias-only contracts
before any recommendation or fixer logic sees it.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from .contracts import (
    LocalPolicyDecision,
    LocalRemediationProposal,
    LocalScanEvidence,
    LocalVerificationResult,
    LocalVulnerability,
)

ARTIFACT_ALIAS = "LOCAL_FIXTURE_01"
ALLOWED_PACKAGE = "lodash"
SEVERITY_ORDER = {"UNKNOWN": 0, "LOW": 1, "MEDIUM": 2, "HIGH": 3, "CRITICAL": 4}


class LocalWorkflowError(RuntimeError):
    """Raised when the local scanner or fixture cannot satisfy the contract."""


def scan_fixture(path: Path, *, update_db: bool = False) -> LocalScanEvidence:
    """Run Trivy and return sanitized evidence, never raw scanner JSON."""

    command = [
        "trivy",
        "fs",
        "--scanners",
        "vuln",
        "--format",
        "json",
        "--quiet",
    ]
    if not update_db:
        command.append("--skip-db-update")
    command.append(str(path))
    try:
        completed = subprocess.run(command, capture_output=True, text=True, check=False)
    except OSError as exc:
        raise LocalWorkflowError("Trivy executable is not available.") from exc
    if completed.returncode != 0:
        raise LocalWorkflowError("Trivy did not produce a usable scan result.")
    try:
        report = json.loads(completed.stdout)
    except json.JSONDecodeError as exc:
        raise LocalWorkflowError("Trivy output was not valid JSON.") from exc
    vulnerabilities = _project_vulnerabilities(report)
    return LocalScanEvidence(
        artifact_alias=ARTIFACT_ALIAS,
        package_manager="NPM",
        scanner="TRIVY",
        scan_status="FINDINGS" if vulnerabilities else "CLEAN",
        vulnerabilities=tuple(vulnerabilities),
    )


def propose(evidence: LocalScanEvidence) -> LocalRemediationProposal | None:
    """Create one exact-version proposal from the selected local evidence."""

    if not evidence.vulnerabilities:
        return None
    packages = {v.package_name for v in evidence.vulnerabilities}
    if packages != {ALLOWED_PACKAGE}:
        raise LocalWorkflowError("Local proposal contains an unsupported package.")
    installed = {v.installed_version for v in evidence.vulnerabilities}
    fixed = {v.fixed_version for v in evidence.vulnerabilities if v.fixed_version}
    if len(installed) != 1 or not fixed:
        raise LocalWorkflowError("Local findings do not identify one exact update path.")
    from_version = next(iter(installed))
    to_version = max(fixed, key=_version_tuple)
    return LocalRemediationProposal(
        artifact_alias=ARTIFACT_ALIAS,
        package_manager="NPM",
        package_name=ALLOWED_PACKAGE,
        from_version=from_version,
        to_version=to_version,
        finding_ids=tuple(v.vulnerability_id for v in evidence.vulnerabilities),
        action="UPDATE_NPM_LOCKFILE",
        requires_approval=True,
        rationale=f"Update {ALLOWED_PACKAGE} from {from_version} to {to_version} to address the selected Trivy findings.",
    )


def evaluate(
    proposal: LocalRemediationProposal,
    evidence: LocalScanEvidence,
    *,
    approved: bool = False,
) -> LocalPolicyDecision:
    """Apply deterministic policy before any package-manager mutation."""

    if evidence.scan_status == "CLEAN":
        return _blocked("NO_FINDINGS", "No local vulnerability finding is available for remediation.")
    if proposal.package_name != ALLOWED_PACKAGE or proposal.package_manager != "NPM":
        return _blocked("PACKAGE_MISMATCH", "The package is outside the local fixture allowlist.")
    if proposal.from_version not in {v.installed_version for v in evidence.vulnerabilities}:
        return _blocked("VERSION_MISMATCH", "The proposal does not match the scanned installed version.")
    fixed_versions = {v.fixed_version for v in evidence.vulnerabilities if v.fixed_version}
    if not fixed_versions or proposal.to_version not in fixed_versions:
        return _blocked("FIX_NOT_AVAILABLE", "The proposed version is not a scanner-provided fixed version.")
    if proposal.action != "UPDATE_NPM_LOCKFILE":
        return _blocked("UNSUPPORTED_ACTION", "Only the exact npm lockfile update is allowed.")
    if not approved:
        return LocalPolicyDecision(
            allowed=True,
            reason_code="APPROVAL_REQUIRED",
            execution_state="AWAITING_APPROVAL",
            reason="The exact package update is eligible only after explicit approval.",
        )
    return LocalPolicyDecision(
        allowed=True,
        reason_code="APPROVAL_REQUIRED",
        execution_state="AWAITING_APPROVAL",
        reason="Approval is recorded; the caller may invoke the allow-listed fixer.",
    )


def apply_approved_update(workspace: Path, proposal: LocalRemediationProposal, *, approved: bool) -> None:
    """Update only the allow-listed package in a disposable workspace."""

    if not approved:
        raise LocalWorkflowError("Explicit approval is required before the local fixer runs.")
    if proposal.package_name != ALLOWED_PACKAGE or proposal.action != "UPDATE_NPM_LOCKFILE":
        raise LocalWorkflowError("The proposed local action is not allow-listed.")
    command = [
        "npm",
        "install",
        "--package-lock-only",
        "--ignore-scripts",
        "--no-audit",
        "--no-fund",
        f"{proposal.package_name}@{proposal.to_version}",
        "--prefix",
        str(workspace),
    ]
    completed = subprocess.run(command, capture_output=True, text=True, check=False)
    if completed.returncode != 0:
        raise LocalWorkflowError("The allow-listed npm update failed.")


def disposable_copy(source: Path, destination: Path) -> Path:
    """Create a clean disposable fixture copy for a proposed update."""

    if destination.exists():
        shutil.rmtree(destination)
    return Path(shutil.copytree(source, destination))


def verify_fixture(workspace: Path, *, update_db: bool = False) -> LocalVerificationResult:
    """Run the fixture test and return a clean/failing post-update result."""

    test = subprocess.run(
        [
            "npm",
            "ci",
            "--ignore-scripts",
            "--no-audit",
            "--no-fund",
            "--prefix",
            str(workspace),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if test.returncode != 0:
        return LocalVerificationResult(state="FAILED", reason="The fixed dependency install failed after the update.")
    test = subprocess.run(
        ["npm", "test", "--prefix", str(workspace)],
        capture_output=True,
        text=True,
        check=False,
    )
    if test.returncode != 0:
        return LocalVerificationResult(state="FAILED", reason="Fixture test failed after the update.")
    evidence = scan_fixture(workspace, update_db=update_db)
    remaining = tuple(v.vulnerability_id for v in evidence.vulnerabilities)
    if remaining:
        return LocalVerificationResult(
            state="FAILED",
            remaining_finding_ids=remaining,
            reason="The fixture test passed but Trivy still reports vulnerabilities.",
        )
    return LocalVerificationResult(state="PASSED", reason="Fixture test passed and the Trivy scan is clean.")


def _project_vulnerabilities(report: dict[str, Any]) -> list[LocalVulnerability]:
    projected: list[LocalVulnerability] = []
    for result in report.get("Results", []) or []:
        if result.get("Type") != "npm":
            continue
        for vulnerability in result.get("Vulnerabilities", []) or []:
            try:
                projected.append(
                    LocalVulnerability(
                        vulnerability_id=vulnerability.get("VulnerabilityID"),
                        package_name=vulnerability.get("PkgName"),
                        installed_version=vulnerability.get("InstalledVersion"),
                        fixed_version=vulnerability.get("FixedVersion"),
                        severity=vulnerability.get("Severity", "UNKNOWN"),
                    )
                )
            except ValidationError:
                continue
    return sorted(
        projected,
        key=lambda item: (-SEVERITY_ORDER[item.severity], item.package_name, item.vulnerability_id),
    )


def _version_tuple(version: str) -> tuple[int, int, int]:
    return tuple(int(part) for part in version.split("."))  # type: ignore[return-value]


def _blocked(code: str, reason: str) -> LocalPolicyDecision:
    return LocalPolicyDecision(
        allowed=False,
        reason_code=code,  # type: ignore[arg-type]
        execution_state="BLOCKED",
        reason=reason,
    )

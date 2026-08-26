"""Synthetic and AWS-backed read-only evidence sources."""

from collections.abc import Mapping
from typing import Any, Protocol

from pydantic import Field, ValidationError

from .contracts import Contract, SafeFindingEvidence, TriageEvidence, WorkloadEvidence
from .fixtures import FINDINGS, WORKLOADS
from .sanitization import sanitize_finding


class EvidenceSourceError(RuntimeError):
    """Raised when source data cannot satisfy the safe evidence contract."""


class EvidenceSource(Protocol):
    def collect(self, finding_alias: str) -> TriageEvidence: ...


class RuntimeLabBinding(Contract):
    """Runtime-only mapping; its values must stay outside tracked files and output."""

    finding_alias: str = Field(pattern=r"^FINDING_[0-9]{2}$")
    resource_alias: str = Field(pattern=r"^EC2_LAB_[0-9]{2}$")
    finding_arn: str = Field(min_length=1)
    instance_id: str = Field(min_length=1)


class SyntheticEvidenceSource:
    """Read public-safe local fixtures used by the default demo and tests."""

    def collect(self, finding_alias: str) -> TriageEvidence:
        finding = FINDINGS.get(finding_alias)
        if finding is None:
            raise EvidenceSourceError("Selected synthetic finding does not exist.")
        workload = WORKLOADS.get(finding.resource_alias)
        if workload is None:
            raise EvidenceSourceError("No synthetic workload exists for the finding.")
        return TriageEvidence(
            finding=sanitize_finding(finding),
            workload=workload,
            evidence_sources=("INSPECTOR", "EC2", "SSM"),
        )


class AwsReadOnlyEvidenceSource:
    """Collect one bound lab finding through Inspector, EC2, and SSM read APIs."""

    def __init__(
        self,
        inspector_client: Any,
        ec2_client: Any,
        ssm_client: Any,
        bindings: Mapping[str, RuntimeLabBinding],
    ) -> None:
        self.inspector_client = inspector_client
        self.ec2_client = ec2_client
        self.ssm_client = ssm_client
        self.bindings = dict(bindings)

    @classmethod
    def from_boto3(
        cls,
        bindings: Mapping[str, RuntimeLabBinding],
        profile_name: str = "amit",
        region_name: str | None = None,
    ) -> "AwsReadOnlyEvidenceSource":
        """Build clients only; callers choose when, or whether, to collect live data."""

        import boto3

        session = boto3.Session(profile_name=profile_name, region_name=region_name)
        return cls(
            inspector_client=session.client("inspector2"),
            ec2_client=session.client("ec2"),
            ssm_client=session.client("ssm"),
            bindings=bindings,
        )

    def collect(self, finding_alias: str) -> TriageEvidence:
        binding = self.bindings.get(finding_alias)
        if binding is None:
            raise EvidenceSourceError("No runtime binding exists for the requested finding alias.")

        finding = self._read_bound_finding(binding)
        self._verify_ec2_scope(binding)
        ssm_managed = self._is_ssm_managed(binding.instance_id)
        inventory_package_observed = (
            self._inventory_contains_package(binding.instance_id, finding.package_name)
            if ssm_managed
            else False
        )
        return TriageEvidence(
            finding=finding,
            workload=WorkloadEvidence(
                resource_alias=binding.resource_alias,
                environment="LAB",
                ssm_managed=ssm_managed,
                inventory_package_observed=inventory_package_observed,
                project_tag="agentcore-inspector-ssm-poc",
            ),
            evidence_sources=("INSPECTOR", "EC2", "SSM"),
        )

    def _read_bound_finding(self, binding: RuntimeLabBinding) -> SafeFindingEvidence:
        response = self.inspector_client.list_findings(
            filterCriteria={
                "findingArn": [{"comparison": "EQUALS", "value": binding.finding_arn}],
                "resourceType": [{"comparison": "EQUALS", "value": "AWS_EC2_INSTANCE"}],
            },
            maxResults=1,
        )
        findings = response.get("findings", [])
        if len(findings) != 1:
            raise EvidenceSourceError("Bound Inspector finding was not resolved exactly once.")

        finding = findings[0]
        resource_ids = {
            resource.get("id")
            for resource in finding.get("resources", [])
            if resource.get("type") == "AWS_EC2_INSTANCE"
        }
        if resource_ids != {binding.instance_id}:
            raise EvidenceSourceError("Inspector finding does not match the bound lab instance.")

        package_details = finding.get("packageVulnerabilityDetails") or {}
        packages = package_details.get("vulnerablePackages") or []
        if len(packages) != 1:
            raise EvidenceSourceError("Finding must identify exactly one vulnerable package for this POC.")

        package = packages[0]
        patch_available = "YES" if finding.get("fixAvailable") == "YES" and package.get("fixedInVersion") else "NO"
        try:
            return SafeFindingEvidence(
                finding_alias=binding.finding_alias,
                resource_alias=binding.resource_alias,
                severity=finding.get("severity"),
                cve=package_details.get("vulnerabilityId"),
                package_name=package.get("name"),
                installed_version=package.get("version"),
                patch_available=patch_available,
                reboot_required="UNKNOWN",
            )
        except ValidationError as exc:
            raise EvidenceSourceError("Inspector response lacked required safe package evidence.") from exc

    def _verify_ec2_scope(self, binding: RuntimeLabBinding) -> None:
        response = self.ec2_client.describe_instances(InstanceIds=[binding.instance_id])
        instances = [
            instance
            for reservation in response.get("Reservations", [])
            for instance in reservation.get("Instances", [])
        ]
        if len(instances) != 1 or instances[0].get("InstanceId") != binding.instance_id:
            raise EvidenceSourceError("Bound EC2 instance was not resolved exactly once.")

        tags = {tag.get("Key"): tag.get("Value") for tag in instances[0].get("Tags", [])}
        if tags.get("Project") != "agentcore-inspector-ssm-poc" or tags.get("Environment") != "lab":
            raise EvidenceSourceError("EC2 instance is outside the tagged personal lab scope.")

    def _is_ssm_managed(self, instance_id: str) -> bool:
        response = self.ssm_client.describe_instance_information(
            Filters=[{"Key": "InstanceIds", "Values": [instance_id]}],
            MaxResults=1,
        )
        information = response.get("InstanceInformationList", [])
        return len(information) == 1 and information[0].get("InstanceId") == instance_id

    def _inventory_contains_package(self, instance_id: str, package_name: str) -> bool:
        request: dict[str, Any] = {
            "InstanceId": instance_id,
            "TypeName": "AWS:Application",
            "MaxResults": 50,
        }
        while True:
            response = self.ssm_client.list_inventory_entries(**request)
            if any(entry.get("Name") == package_name for entry in response.get("Entries", [])):
                return True
            next_token = response.get("NextToken")
            if not next_token:
                return False
            request["NextToken"] = next_token

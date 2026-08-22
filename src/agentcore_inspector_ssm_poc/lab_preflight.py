"""Deterministic, read-only preflight for the disposable personal lab."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any


PROJECT = "agentcore-inspector-ssm-poc"
REGION = "ap-southeast-1"


class PreflightError(RuntimeError):
    """Raised when the approved lab footprint cannot be safely created."""


def _instances(ec2: Any) -> list[dict[str, Any]]:
    paginator = ec2.get_paginator("describe_instances")
    pages = paginator.paginate(
        Filters=[
            {
                "Name": "instance-state-name",
                "Values": ["pending", "running", "stopping", "stopped"],
            }
        ]
    )
    return [
        instance
        for page in pages
        for reservation in page.get("Reservations", [])
        for instance in reservation.get("Instances", [])
    ]


def _select_default_subnet(ec2: Any) -> str:
    vpcs = ec2.describe_vpcs(Filters=[{"Name": "isDefault", "Values": ["true"]}]).get("Vpcs", [])
    if len(vpcs) != 1:
        raise PreflightError("Exactly one existing default VPC is required; none will be created.")

    subnets = ec2.describe_subnets(Filters=[{"Name": "vpc-id", "Values": [vpcs[0]["VpcId"]]}]).get(
        "Subnets", []
    )
    eligible = sorted(
        subnet["SubnetId"]
        for subnet in subnets
        if subnet.get("State") == "available"
        and subnet.get("MapPublicIpOnLaunch") is True
        and subnet.get("AvailableIpAddressCount", 0) > 0
    )
    if not eligible:
        raise PreflightError(
            "No usable default-VPC subnet supports the explicitly approved public IPv4 design."
        )
    return eligible[0]


def _inspector_ec2_enabled(inspector: Any) -> bool:
    accounts = inspector.batch_get_account_status().get("accounts", [])
    if len(accounts) != 1:
        raise PreflightError("Inspector account status was not resolved exactly once.")
    state = accounts[0].get("resourceState", {}).get("ec2", {}).get("status")
    return state == "ENABLED"


def run(profile: str, region: str, ttl: str, tfvars_path: Path) -> dict[str, object]:
    """Check account and service boundaries, then write ignored Terraform inputs."""

    import boto3

    session = boto3.Session(profile_name=profile, region_name=region)
    identity = session.client("sts").get_caller_identity()
    account_id = identity["Account"]
    ec2 = session.client("ec2")

    existing = _instances(ec2)
    if existing:
        raise PreflightError("Account has existing EC2 instances; do not widen Inspector scanning for this POC.")

    inspector = session.client("inspector2")
    if not _inspector_ec2_enabled(inspector):
        raise PreflightError("Inspector EC2 scanning is not already enabled; this POC will not enable it account-wide.")

    subnet_id = _select_default_subnet(ec2)
    created_on = datetime.now(UTC).date().isoformat()
    tfvars_path.parent.mkdir(parents=True, exist_ok=True)
    tfvars_path.write_text(
        json.dumps(
            {
                "aws_profile": profile,
                "aws_region": region,
                "expected_account_id": account_id,
                "subnet_id": subnet_id,
                "ttl": ttl,
                "created_on": created_on,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    return {
        "account": "ACCOUNT_A",
        "region": region,
        "existing_ec2_instances": 0,
        "inspector_ec2_scanning": "ENABLED",
        "default_vpc": "AVAILABLE",
        "approved_public_ipv4": "NO_INGRESS_HTTPS_EGRESS_ONLY",
        "ttl": ttl,
        "terraform_inputs_written": str(tfvars_path),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the read-only lab safety preflight.")
    parser.add_argument("--profile", default="amit")
    parser.add_argument("--region", default=REGION)
    parser.add_argument("--ttl", default=date.today().strftime("%d-%m-%y"))
    parser.add_argument("--write-tfvars", type=Path, required=True)
    args = parser.parse_args()

    try:
        result = run(args.profile, args.region, args.ttl, args.write_tfvars)
    except PreflightError as exc:
        print(f"NO-GO: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:  # AWS SDK failures must never fall through to apply.
        print(f"NO-GO: AWS preflight failed: {exc.__class__.__name__}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

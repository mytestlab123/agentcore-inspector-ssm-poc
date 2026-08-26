"""Deterministic, read-only preflight for the disposable personal lab."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import UTC, date, datetime, timedelta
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


def _validate_existing_subnet(ec2: Any, vpc_id: str, subnet_id: str) -> None:
    """Require the exact operator-selected network; never discover one to reuse."""

    vpcs = ec2.describe_vpcs(VpcIds=[vpc_id]).get("Vpcs", [])
    if len(vpcs) != 1 or vpcs[0].get("State") != "available":
        raise PreflightError("The selected existing VPC is unavailable; none will be created.")

    subnets = ec2.describe_subnets(SubnetIds=[subnet_id]).get("Subnets", [])
    if len(subnets) != 1:
        raise PreflightError("The selected subnet was not resolved exactly once.")
    subnet = subnets[0]
    if subnet.get("VpcId") != vpc_id:
        raise PreflightError("The selected subnet does not belong to the selected VPC.")
    if (
        subnet.get("State") != "available"
        or subnet.get("MapPublicIpOnLaunch") is not True
        or subnet.get("AvailableIpAddressCount", 0) < 1
    ):
        raise PreflightError("The selected subnet cannot support the approved public IPv4 design.")

    igws = ec2.describe_internet_gateways(
        Filters=[{"Name": "attachment.vpc-id", "Values": [vpc_id]}]
    ).get("InternetGateways", [])
    if len(igws) != 1:
        raise PreflightError("The selected VPC must have exactly one attached Internet Gateway.")

    route_tables = ec2.describe_route_tables(
        Filters=[{"Name": "association.subnet-id", "Values": [subnet_id]}]
    ).get("RouteTables", [])
    if not route_tables:
        route_tables = ec2.describe_route_tables(
            Filters=[
                {"Name": "vpc-id", "Values": [vpc_id]},
                {"Name": "association.main", "Values": ["true"]},
            ]
        ).get("RouteTables", [])
    if len(route_tables) != 1:
        raise PreflightError("The selected subnet must resolve to exactly one route table.")
    has_igw_default_route = any(
        route.get("DestinationCidrBlock") == "0.0.0.0/0"
        and route.get("GatewayId", "").startswith("igw-")
        for route in route_tables[0].get("Routes", [])
    )
    if not has_igw_default_route:
        raise PreflightError("The selected subnet lacks the required existing Internet Gateway default route.")


def _inspector_ec2_enabled(inspector: Any) -> bool:
    accounts = inspector.batch_get_account_status().get("accounts", [])
    if len(accounts) != 1:
        raise PreflightError("Inspector account status was not resolved exactly once.")
    state = accounts[0].get("resourceState", {}).get("ec2", {}).get("status")
    return state == "ENABLED"


def _validate_old_al2023_ami(ec2: Any, ami_id: str) -> None:
    images = ec2.describe_images(ImageIds=[ami_id], Owners=["amazon"]).get("Images", [])
    if len(images) != 1:
        raise PreflightError("The selected AMI is not resolved exactly once as AWS-owned.")
    image = images[0]
    if image.get("State") != "available" or image.get("Architecture") != "x86_64":
        raise PreflightError("The selected AMI must be available and x86_64.")
    if not image.get("Name", "").startswith("al2023-ami-"):
        raise PreflightError("The selected AMI must be an Amazon Linux 2023 image.")
    try:
        created_at = datetime.fromisoformat(image["CreationDate"].replace("Z", "+00:00"))
    except (KeyError, ValueError) as exc:
        raise PreflightError("The selected AMI has no usable creation date.") from exc
    if created_at > datetime.now(UTC) - timedelta(days=30):
        raise PreflightError("The selected AMI must be at least 30 days old for this fixture.")


def run(
    profile: str,
    region: str,
    ttl: str,
    vpc_id: str,
    subnet_id: str,
    ami_id: str,
    tfvars_path: Path,
) -> dict[str, object]:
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

    _validate_existing_subnet(ec2, vpc_id, subnet_id)
    _validate_old_al2023_ami(ec2, ami_id)
    created_on = datetime.now(UTC).date().isoformat()
    tfvars_path.parent.mkdir(parents=True, exist_ok=True)
    tfvars_path.write_text(
        json.dumps(
            {
                "aws_profile": profile,
                "aws_region": region,
                "expected_account_id": account_id,
                "subnet_id": subnet_id,
                "lab_ami_id": ami_id,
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
        "existing_vpc": "APPROVED_AND_AVAILABLE",
        "old_al2023_ami": "AWS_OWNED_AND_VALIDATED",
        "approved_public_ipv4": "NO_INGRESS_HTTPS_EGRESS_ONLY",
        "ttl": ttl,
        "terraform_inputs_written": str(tfvars_path),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the read-only lab safety preflight.")
    parser.add_argument("--profile", default="amit")
    parser.add_argument("--region", default=REGION)
    parser.add_argument("--ttl", default=date.today().strftime("%d-%m-%y"))
    parser.add_argument("--vpc-id", required=True)
    parser.add_argument("--subnet-id", required=True)
    parser.add_argument("--ami-id", required=True)
    parser.add_argument("--write-tfvars", type=Path, required=True)
    args = parser.parse_args()

    try:
        result = run(
            args.profile,
            args.region,
            args.ttl,
            args.vpc_id,
            args.subnet_id,
            args.ami_id,
            args.write_tfvars,
        )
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

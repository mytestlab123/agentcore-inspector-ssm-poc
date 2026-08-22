"""Read-only verification that the tagged disposable EC2 lab is gone."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any


PROJECT = "agentcore-inspector-ssm-poc"


def _count_instances(ec2: Any) -> int:
    pages = ec2.get_paginator("describe_instances").paginate(
        Filters=[
            {"Name": "tag:project", "Values": [PROJECT]},
            {"Name": "instance-state-name", "Values": ["pending", "running", "stopping", "stopped"]},
        ]
    )
    return sum(
        1
        for page in pages
        for reservation in page.get("Reservations", [])
        for _ in reservation.get("Instances", [])
    )


def _count_volumes(ec2: Any) -> int:
    return len(
        ec2.describe_volumes(Filters=[{"Name": "tag:project", "Values": [PROJECT]}]).get("Volumes", [])
    )


def _count_snapshots(ec2: Any) -> int:
    return len(
        ec2.describe_snapshots(
            OwnerIds=["self"], Filters=[{"Name": "tag:project", "Values": [PROJECT]}]
        ).get("Snapshots", [])
    )


def _count_security_groups(ec2: Any) -> int:
    return len(
        ec2.describe_security_groups(Filters=[{"Name": "tag:project", "Values": [PROJECT]}]).get(
            "SecurityGroups", []
        )
    )


def _role_exists(iam: Any) -> bool:
    paginator = iam.get_paginator("list_roles")
    return any(
        role["RoleName"] == "agentcore-inspector-ssm-lab-ec2-v02"
        for page in paginator.paginate()
        for role in page.get("Roles", [])
    )


def _instance_profile_exists(iam: Any) -> bool:
    paginator = iam.get_paginator("list_instance_profiles")
    return any(
        profile["InstanceProfileName"] == "agentcore-inspector-ssm-lab-ec2-v02"
        for page in paginator.paginate()
        for profile in page.get("InstanceProfiles", [])
    )


def is_cleanup_complete(result: dict[str, object]) -> bool:
    """Accept only an empty result for every disposable resource type."""

    return all(value in (0, False) for key, value in result.items() if key != "project")


def run(profile: str, region: str) -> dict[str, object]:
    import boto3

    session = boto3.Session(profile_name=profile, region_name=region)
    ec2 = session.client("ec2")
    iam = session.client("iam")
    instance_count = _count_instances(ec2)
    volume_count = _count_volumes(ec2)
    snapshot_count = _count_snapshots(ec2)
    security_group_count = _count_security_groups(ec2)
    role_exists = _role_exists(iam)
    instance_profile_exists = _instance_profile_exists(iam)
    result = {
        "project": PROJECT,
        "instances": instance_count,
        "volumes": volume_count,
        "snapshots": snapshot_count,
        "security_groups": security_group_count,
        "ec2_role_exists": role_exists,
        "instance_profile_exists": instance_profile_exists,
    }
    result["cleanup_complete"] = is_cleanup_complete(result)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify that tagged disposable lab resources are gone.")
    parser.add_argument("--profile", default="amit")
    parser.add_argument("--region", default="ap-southeast-1")
    args = parser.parse_args()
    result = run(args.profile, args.region)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["cleanup_complete"] else 2


if __name__ == "__main__":
    raise SystemExit(main())

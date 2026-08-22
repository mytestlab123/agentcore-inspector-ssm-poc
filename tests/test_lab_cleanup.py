from agentcore_inspector_ssm_poc.lab_cleanup import is_cleanup_complete


def test_cleanup_requires_every_resource_type_to_be_empty():
    assert is_cleanup_complete(
        {
            "project": "agentcore-inspector-ssm-poc",
            "instances": 0,
            "volumes": 0,
            "snapshots": 0,
            "security_groups": 0,
            "ec2_role_exists": False,
            "instance_profile_exists": False,
        }
    )
    assert not is_cleanup_complete(
        {
            "project": "agentcore-inspector-ssm-poc",
            "instances": 0,
            "volumes": 0,
            "snapshots": 0,
            "security_groups": 1,
            "ec2_role_exists": False,
            "instance_profile_exists": False,
        }
    )

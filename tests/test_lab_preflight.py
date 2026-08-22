from agentcore_inspector_ssm_poc.lab_preflight import _inspector_ec2_enabled, _select_default_subnet


class FakeEc2:
    def describe_vpcs(self, **_kwargs):
        return {"Vpcs": [{"VpcId": "vpc-local-only"}]}

    def describe_subnets(self, **_kwargs):
        return {
            "Subnets": [
                {
                    "SubnetId": "subnet-z",
                    "State": "available",
                    "MapPublicIpOnLaunch": True,
                    "AvailableIpAddressCount": 1,
                },
                {
                    "SubnetId": "subnet-a",
                    "State": "available",
                    "MapPublicIpOnLaunch": True,
                    "AvailableIpAddressCount": 1,
                },
            ]
        }


class FakeInspector:
    def batch_get_account_status(self):
        return {"accounts": [{"resourceState": {"ec2": {"status": "ENABLED"}}}]}


def test_preflight_selects_a_deterministic_usable_default_subnet():
    assert _select_default_subnet(FakeEc2()) == "subnet-a"


def test_preflight_requires_existing_inspector_ec2_coverage():
    assert _inspector_ec2_enabled(FakeInspector()) is True

from agentcore_inspector_ssm_poc.lab_preflight import _inspector_ec2_enabled, _validate_existing_subnet


class FakeEc2:
    def describe_vpcs(self, **_kwargs):
        return {"Vpcs": [{"VpcId": "vpc-local-only", "State": "available"}]}

    def describe_subnets(self, **_kwargs):
        return {
            "Subnets": [
                {
                    "SubnetId": "subnet-local-only",
                    "VpcId": "vpc-local-only",
                    "State": "available",
                    "MapPublicIpOnLaunch": True,
                    "AvailableIpAddressCount": 1,
                },
            ]
        }

    def describe_internet_gateways(self, **_kwargs):
        return {"InternetGateways": [{"InternetGatewayId": "igw-local-only"}]}

    def describe_route_tables(self, **_kwargs):
        return {
            "RouteTables": [
                {
                    "Routes": [
                        {
                            "DestinationCidrBlock": "0.0.0.0/0",
                            "GatewayId": "igw-local-only",
                        }
                    ]
                }
            ]
        }


class FakeInspector:
    def batch_get_account_status(self):
        return {"accounts": [{"resourceState": {"ec2": {"status": "ENABLED"}}}]}


def test_preflight_requires_the_operator_selected_existing_network():
    assert _validate_existing_subnet(FakeEc2(), "vpc-local-only", "subnet-local-only") is None


def test_preflight_requires_existing_inspector_ec2_coverage():
    assert _inspector_ec2_enabled(FakeInspector()) is True

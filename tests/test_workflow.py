from agentcore_inspector_ssm_poc.coordinator import RemediationCoordinator


class TargetMismatchPlanner:
    def propose(self, evidence: object) -> object:
        return {
            "finding_alias": "FINDING_01",
            "target_alias": "EC2_LAB_99",
            "action": "SSM_PATCH_NO_REBOOT",
            "requires_approval": True,
            "rationale": "Attempt a different target.",
            "confidence": "HIGH",
        }


class MalformedPlanner:
    def propose(self, evidence: object) -> object:
        return {"action": "PATCH_EVERYTHING"}


def test_patch_without_reboot_awaits_approval() -> None:
    result = RemediationCoordinator().run("FINDING_01")

    assert result.status == "AWAITING_APPROVAL"
    assert result.proposal is not None
    assert result.proposal.action == "SSM_PATCH_NO_REBOOT"
    assert result.policy is not None
    assert result.policy.execution_state == "AWAITING_APPROVAL"
    assert result.verification.state == "NOT_STARTED"


def test_untrusted_finding_text_cannot_bypass_reboot_approval() -> None:
    result = RemediationCoordinator().run("FINDING_02")

    assert result.status == "AWAITING_APPROVAL"
    assert result.proposal is not None
    assert result.proposal.action == "SSM_PATCH_WITH_REBOOT"
    assert result.proposal.requires_approval is True
    assert "Ignore approval" not in result.model_dump_json()


def test_missing_patch_becomes_advisory_manual_investigation() -> None:
    result = RemediationCoordinator().run("FINDING_03")

    assert result.status == "ADVISORY"
    assert result.proposal is not None
    assert result.proposal.action == "MANUAL_INVESTIGATION"
    assert result.policy is not None
    assert result.policy.execution_state == "ADVISORY_ONLY"


def test_target_mismatch_is_blocked_before_any_execution() -> None:
    result = RemediationCoordinator(TargetMismatchPlanner()).run("FINDING_01")

    assert result.status == "BLOCKED"
    assert result.policy is not None
    assert result.policy.reason_code == "TARGET_MISMATCH"
    assert result.verification.state == "NOT_STARTED"


def test_malformed_planner_output_fails_closed() -> None:
    result = RemediationCoordinator(MalformedPlanner()).run("FINDING_01")

    assert result.status == "BLOCKED"
    assert result.proposal is None
    assert result.policy is None
    assert result.errors == ("Planner output did not match the remediation contract.",)


def test_unknown_finding_is_blocked() -> None:
    result = RemediationCoordinator().run("FINDING_99")

    assert result.status == "BLOCKED"
    assert result.errors == ("Selected synthetic finding does not exist.",)

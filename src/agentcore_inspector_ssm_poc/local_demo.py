"""Repo-owned command for the Phase 1 local deterministic demonstration."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from .local_workflow import (
    LocalWorkflowError,
    apply_approved_update,
    disposable_copy,
    evaluate,
    propose,
    scan_fixture,
    verify_fixture,
)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--approve", action="store_true", help="record explicit approval and apply the exact proposal")
    parser.add_argument("--refresh-db", action="store_true", help="allow Trivy to refresh its vulnerability database")
    parser.add_argument("--output-dir", type=Path, default=None, help="ignored local evidence directory")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parents[2]
    fixture = repo_root / "fixtures" / "local-npm-vuln"
    run_dir = args.output_dir or (
        Path.home()
        / ".AGENTS-temp"
        / "va_agent"
        / "local-demo"
        / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    )
    run_dir.mkdir(parents=True, exist_ok=True)
    try:
        baseline = scan_fixture(fixture, update_db=args.refresh_db)
        proposal = propose(baseline)
        if proposal is None:
            raise LocalWorkflowError("The baseline fixture did not produce a finding.")
        decision = evaluate(proposal, baseline, approved=args.approve)
        _write(run_dir / "baseline-evidence.json", baseline.model_dump(mode="json"))
        _write(run_dir / "proposal.json", proposal.model_dump(mode="json"))
        _write(run_dir / "policy.json", decision.model_dump(mode="json"))
        print(json.dumps({"phase": "baseline", "evidence": baseline.model_dump(mode="json")}, indent=2, sort_keys=True))
        print(json.dumps({"phase": "proposal", "proposal": proposal.model_dump(mode="json")}, indent=2, sort_keys=True))
        print(json.dumps({"phase": "policy", "policy": decision.model_dump(mode="json")}, indent=2, sort_keys=True))
        if not args.approve:
            print(f"approval_required=true evidence_dir={run_dir}")
            return 3
        if not decision.allowed:
            raise LocalWorkflowError(decision.reason)
        workspace = disposable_copy(fixture, run_dir / "workspace")
        apply_approved_update(workspace, proposal, approved=True)
        verification = verify_fixture(workspace, update_db=args.refresh_db)
        _write(run_dir / "verification.json", verification.model_dump(mode="json"))
        print(json.dumps({"phase": "verification", "verification": verification.model_dump(mode="json")}, indent=2, sort_keys=True))
        return 0 if verification.state == "PASSED" else 4
    except LocalWorkflowError as exc:
        print(json.dumps({"status": "BLOCKED", "reason": str(exc)}, indent=2, sort_keys=True))
        return 2


def _write(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    raise SystemExit(main())

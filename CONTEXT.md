# Context

## Current objective

Build `agentcore-inspector-ssm-poc` into a compact, demonstrable personal AWS
security and CloudOps MVP.

## Current status

- Repository baseline is published on `bootstrap/phase-0`.
- The first local workflow slice adds typed remediation contracts, synthetic
  Inspector/EC2/SSM evidence, deterministic policy evaluation, and tests.
- The next local slice adds Boto3 read-only adapters behind injected clients;
  its tests use fakes and do not contact AWS.
- No Bedrock model calls, AgentCore deployment, SSM commands, or credentials
  are in use. Live AWS use is limited to the disposable Inspector lab below.
- Validation passed: ten focused tests, Python compilation, and the local
  approval-pending demo.
- Live read-only preflight on 2026-08-20: personal profile `amit` identity
  passed in `ap-southeast-1`, but zero EC2 instances matched the POC's
  `Project` and `Environment` lab tags. No Inspector or adapter call ran.
- The approved live-lab implementation now has a Terraform root and
  `scripts/lab.sh` lifecycle command. It creates only one `t3.micro` AL2023
  instance, zero-ingress security group, EC2 SSM role, and profile; cleanup is
  a Terraform destroy plus tagged-resource verification.
- Read-only account discovery on 2026-08-22 found zero EC2 instances and
  already-enabled Inspector EC2 scanning. The repo-owned Boto3 preflight uses
  the static-key `amit` profile while clearing inherited office-profile
  variables. The earlier default-VPC condition was replaced by an exact,
  operator-supplied existing VPC/subnet condition; it creates no networking.
- The approved existing Singapore network passes preflight: zero existing EC2
  instances, Inspector EC2 scanning enabled, one attached existing IGW, and a
  public subnet with an existing IGW default route. Terraform plan is exactly
  five additions: one `t3.micro`, one zero-ingress security group, one EC2 SSM
  role, one inline role policy, and one instance profile. It creates no VPC,
  subnet, route, IGW, NAT, endpoint, EIP, or load balancer.
- The first lab target was destroyed and cleanup verified zero POC instances,
  volumes, snapshots, security groups, role, and instance profile before a
  replacement was created.
- The current five-resource lab uses a validated AWS-owned older AL2023
  fixture. It is running, SSM Online, has zero inbound rules, requires IMDSv2,
  and deletes its root volume on termination. The bounded Inspector watcher
  will poll for a package finding for up to eight hours and destroy the lab if
  no usable finding appears.
- The lifecycle, static-key profile handling, existing-network preflight,
  bounded watcher, and old-fixture validation are published to the public
  remote through the current branch head.
- The project now has an explicit two-layer plan in
  `docs/POC-PHASE-PLAN.md`: Phase 1 is a local Trivy/npm deterministic demo;
  Phase 2 reuses the contracts for the AWS Inspector/EC2/SSM adapter.
- GitHub issue #2 tracks the phase plan and acceptance gates.
- Phase 1 implementation has started with `fixtures/local-npm-vuln`, typed
  local scan/proposal/policy/verification contracts, and `scripts/local-demo.sh`.
  A real baseline run found five Trivy CVEs in `lodash@4.17.20`; the unapproved
  run stopped before mutation, and the approved disposable-copy run updated to
  `4.18.0`, passed the fixture test, and produced a clean rescan.

## Confirmed decisions

- This is a fast-development POC, not an incremental learning-lab clone.
- The local `agentic-ai-cybersecurity-lab` repository is a pattern reference
  only; do not copy its code or uncommitted work.
- Use public-safe aliases and the personal AWS profile `amit` only.
- Keep the final demonstration focused on Inspector, Strands/AgentCore, SSM,
  approval-gated remediation, verification, and cleanup.

## Next implementation step

Finish and validate the local Trivy/npm lane first. Then connect the shared
contracts to one real Inspector finding. Do not issue an SSM command without
the separate target-bound, expiring human approval required by `SPEC.md`.
The AWS lab remains destroyed until Phase 2 is explicitly started.

## Stop conditions

- Stop for a scoped personal-account and cleanup confirmation before creating
  paid or mutating AWS resources.
- Stop if public-safety review finds an identifier, credential, or other
  sensitive material that cannot be safely removed.

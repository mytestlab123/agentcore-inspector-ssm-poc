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
- No AWS resources, live AWS SDK calls, Bedrock model calls, AgentCore
  deployment, SSM commands, or credentials are in use.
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
- Live apply on 2026-08-22 created the five approved resources. The initial
  IAM create rejected duplicate case-insensitive tag keys after the security
  group was created; Terraform was corrected to use an IAM-safe tag subset and
  then completed the remaining resources. The target is running, SSM Online,
  has zero inbound rules, requires IMDSv2, and deletes its root volume on
  termination. Inspector has not yet produced a finding.
- Local implementation commit `1520b06` adds the lab lifecycle. Its push to
  the existing public remote stopped because GitHub reports the repository is
  archived and read-only. No attempt was made to unarchive it or create a
  replacement repository.

## Confirmed decisions

- This is a fast-development POC, not an incremental learning-lab clone.
- The local `agentic-ai-cybersecurity-lab` repository is a pattern reference
  only; do not copy its code or uncommitted work.
- Use public-safe aliases and the personal AWS profile `amit` only.
- Keep the final demonstration focused on Inspector, Strands/AgentCore, SSM,
  approval-gated remediation, verification, and cleanup.

## Next implementation step

Wait for one Inspector package finding, then collect only its sanitized
evidence. Do not issue an SSM command without a separate target-bound,
expiring human approval. If no usable finding is available by the approved
end-of-day cutoff, `scripts/await-inspector-finding.sh` destroys the lab and
runs cleanup verification.

## Stop conditions

- Stop for a scoped personal-account and cleanup confirmation before creating
  paid or mutating AWS resources.
- Stop if public-safety review finds an identifier, credential, or other
  sensitive material that cannot be safely removed.

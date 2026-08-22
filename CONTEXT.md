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
  already-enabled Inspector EC2 scanning. The repo-owned Boto3 preflight then
  stopped on an expired SSO token before Terraform initialization or any AWS
  mutation.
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

After Amit renews the `amit` SSO session and confirms `go`, rerun only STS,
then run `scripts/lab.sh plan` and apply the approved disposable lab. Before
publishing, Amit must decide whether to unarchive the existing repository or
name a replacement destination. Do not search or use unrelated resources.

## Stop conditions

- Stop for a scoped personal-account and cleanup confirmation before creating
  paid or mutating AWS resources.
- Stop if public-safety review finds an identifier, credential, or other
  sensitive material that cannot be safely removed.

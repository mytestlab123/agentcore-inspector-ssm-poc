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

## Confirmed decisions

- This is a fast-development POC, not an incremental learning-lab clone.
- The local `agentic-ai-cybersecurity-lab` repository is a pattern reference
  only; do not copy its code or uncommitted work.
- Use public-safe aliases and the personal AWS profile `amit` only.
- Keep the final demonstration focused on Inspector, Strands/AgentCore, SSM,
  approval-gated remediation, verification, and cleanup.

## Next implementation step

Provision a separately approved, disposable personal lab before attempting a
live read-only finding analysis. Do not search or use unrelated resources.

## Stop conditions

- Stop for a scoped personal-account and cleanup confirmation before creating
  paid or mutating AWS resources.
- Stop if public-safety review finds an identifier, credential, or other
  sensitive material that cannot be safely removed.

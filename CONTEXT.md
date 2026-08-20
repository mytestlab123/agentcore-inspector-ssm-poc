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
- Validation passed: six focused tests, Python compilation, and the local
  approval-pending demo.

## Confirmed decisions

- This is a fast-development POC, not an incremental learning-lab clone.
- The local `agentic-ai-cybersecurity-lab` repository is a pattern reference
  only; do not copy its code or uncommitted work.
- Use public-safe aliases and the personal AWS profile `amit` only.
- Keep the final demonstration focused on Inspector, Strands/AgentCore, SSM,
  approval-gated remediation, verification, and cleanup.

## Next implementation step

Review the Boto3 read-only adapter contract. The next safe runtime task is a
scoped personal-account identity and cost preflight before one live
read-only finding analysis.

## Stop conditions

- Stop for a scoped personal-account and cleanup confirmation before creating
  paid or mutating AWS resources.
- Stop if public-safety review finds an identifier, credential, or other
  sensitive material that cannot be safely removed.

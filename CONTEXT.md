# Context

## Current objective

Build `agentcore-inspector-ssm-poc` into a compact, demonstrable personal AWS
security and CloudOps MVP.

## Current status

- Repository bootstrap is in progress on `bootstrap/phase-0`.
- The repository contract files define the working POC boundary and public
  safety rules.
- No AWS resources, Bedrock model calls, AgentCore deployment, SSM commands,
  or credentials are in use yet.

## Confirmed decisions

- This is a fast-development POC, not an incremental learning-lab clone.
- The local `agentic-ai-cybersecurity-lab` repository is a pattern reference
  only; do not copy its code or uncommitted work.
- Use public-safe aliases and the personal AWS profile `amit` only.
- Keep the final demonstration focused on Inspector, Strands/AgentCore, SSM,
  approval-gated remediation, verification, and cleanup.

## Next implementation step

Create the first working local slice: typed remediation contracts, synthetic
Inspector/EC2/SSM fixtures, a deterministic policy boundary, and focused
tests. Keep it runnable without AWS or a paid model.

## Stop conditions

- Stop for a scoped personal-account and cleanup confirmation before creating
  paid or mutating AWS resources.
- Stop if public-safety review finds an identifier, credential, or other
  sensitive material that cannot be safely removed.

# AGENTS.md

This is a public personal POC repository for a working Amazon Inspector,
Strands, Bedrock AgentCore, and AWS Systems Manager remediation demonstration.

## Delivery style

- Build toward one usable end-to-end MVP, not a long sequence of isolated
  learning exercises.
- Keep changes small, readable, and directly connected to the demonstrable
  workflow.
- Prefer Python, typed data models, deterministic validation, and focused
  tests over framework-heavy abstractions.
- Keep `CONTEXT.md` current so work can restart without relying on chat
  history.

## Public safety

- Never commit credentials, tokens, `.env` values, AWS account IDs, ARNs,
  instance IDs, IP addresses, hostnames, DNS names, Terraform state, raw AWS
  exports, or screenshots containing identifiers.
- Never include office, customer, Synapxe, GovTech, GCC, or production data.
- Use safe aliases such as `ACCOUNT_A`, `EC2_LAB_01`, and `FINDING_01` in
  fixtures, examples, evidence, and screenshots.
- Review every diff for public safety before commit and push. Stop when
  publication safety is uncertain.

## AWS boundary

- The personal AWS profile is `amit`; never use an office profile or run
  `aws sso login` for this project.
- The final MVP may use only tagged, disposable personal-lab resources with a
  documented cleanup path.
- No public inbound access or SSH is required for the lab target.
- A model may recommend an action but may never self-authorize patching,
  rebooting, or any other mutation.

## Validation

- Run focused tests for changed behavior.
- Run Python compilation when Python source changes.
- Run `git diff --check` before committing.
- Keep unsafe inputs and failed authorization attempts as regression tests.

# Specification

## Objective

Deliver a compact, working, public POC that demonstrates a secure personal
AWS lab workflow from an Amazon Inspector finding to an approval-gated AWS
Systems Manager remediation and post-action verification.

## MVP outcome

An operator can use a CLI or small demo UI to:

1. select a sanitized Inspector finding for a disposable lab EC2 instance;
2. gather relevant Inspector, EC2, SSM, Inventory, and patch context;
3. receive a typed remediation recommendation from a Strands-based agent
   hosted through Bedrock AgentCore;
4. see whether an action requires approval or a maintenance window;
5. approve or reject one narrowly scoped lab remediation;
6. observe its SSM execution and sanitized verification result; and
7. clean up all lab resources at the end of the demonstration.

## Required scope

- Python, Strands Agents SDK, configurable Bedrock model, Bedrock AgentCore,
  Amazon Inspector, EC2, SSM, Pydantic-style typed contracts, and Terraform
  for disposable lab infrastructure.
- Three bounded responsibilities: triage, remediation planning, and
  verification. Keep orchestration explicit and simple.
- Read-only investigation is the default mode.
- Mutations use a separately scoped execution path and require an explicit,
  target-bound, expiring human approval.
- Results and evidence are structured, sanitized, and useful to an
  Ops/Security demonstration.
- The project proceeds directly toward the end-to-end MVP; avoid artificial
  phase paperwork or repeated learning-review cycles.

## Non-negotiable controls

- The LLM cannot create, widen, reuse, or bypass approval.
- Unknown tools, malformed arguments, unauthorized targets, expired approval,
  and untrusted instruction-like data fail closed.
- AWS identities and public repository output expose only approved aliases and
  sanitized metadata.
- The lab uses the personal `amit` profile only, no public inbound ports, and
  disposable tagged resources with an end-of-day cleanup path.

## Out of scope

- Production, office, customer, Synapxe, GovTech, GCC, or cross-account work.
- Autonomous remediation, arbitrary shell tools, SSH access, broad IAM
  permissions, and internet-facing vulnerable targets.
- Tenable/Nessus, ITSM, Slack/Teams, Kubernetes, Windows patching, and a large
  autonomous agent swarm.

## Completion criteria

- A real personal-lab Inspector finding is analyzed end to end.
- The recommendation is typed, auditable, and safe by default.
- One approved, scoped SSM remediation is demonstrated and verified.
- Reboot or downtime-sensitive remediation stays blocked until its stated
  approval or scheduling condition is met.
- Public-repository privacy checks and cleanup verification pass.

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

## Phase order

The project is implemented in two layers that share one safety model.

### Phase 1: local deterministic vulnerability demonstration

The first proof uses a tiny repository fixture and Trivy. A pinned, deliberately
vulnerable dependency is scanned from its lockfile, converted into sanitized
typed evidence, turned into an exact fixed-version proposal, checked by
deterministic policy, held for explicit approval, updated, tested, and scanned
again. Phase 1 creates no AWS resources, does not require Docker, makes no
paid-model call, and never executes arbitrary shell text from scanner or model
output.

Phase 1 is complete only when the baseline finding and the post-fix clean
result are both captured by a repeatable repo-owned command.

### Phase 2: AWS adapter demonstration

After Phase 1, the same evidence and policy contracts are connected to one
real Amazon Inspector finding for one disposable EC2 target. The workflow
remains read-only until a separate target-bound, expiring approval authorizes
one narrowly scoped SSM remediation, followed by verification and cleanup.

Phase 2 includes AWS runtime, Inspector timing, cost, IAM, and Terraform
cleanup gates. It must not broaden the Phase 1 tool or target policy.

## Required scope

- Python, Trivy, a small npm or Python dependency fixture, Strands Agents SDK,
  configurable Bedrock model, Bedrock AgentCore, Amazon Inspector, EC2, SSM,
  Pydantic-style typed contracts, and Terraform for the later disposable lab.
- Three bounded responsibilities: triage, remediation planning, and
  verification. Keep orchestration explicit and simple.
- Read-only investigation is the default mode.
- Mutations use a separately scoped execution path and require an explicit,
  target-bound, expiring human approval.
- Results and evidence are structured, sanitized, and useful to an
  Ops/Security demonstration.
- The project proceeds directly toward the end-to-end MVP; avoid artificial
  phase paperwork or repeated learning-review cycles.

## Operating model and authorization

This project is spec-driven. When Amit gives an explicit high-level operational
approval for a bounded outcome in this SPEC, implementation proceeds through
the necessary in-spec sequence without asking again at each normal step. That
includes repository edits and publication, read-only AWS discovery, approved
Terraform plan/apply/destroy actions, readiness waits, sanitized evidence
collection, deterministic validation, and the defined cleanup path.

An implementation must still stop for a real scope or safety change: a new AWS
service or resource class not named here, a higher cost ceiling, public inbound
access, a different account or region, a paid model or external service not
listed here, destructive action outside the disposable lab, missing cleanup,
or any target-bound remediation approval. A model recommendation never grants
the final SSM mutation approval.

### Vulnerability-fixture direction

For the EC2/SSM demonstration, use an AWS-owned, supported but intentionally
older Amazon Linux 2023 AMI selected at runtime after owner, region, age, SSM,
and network preflight checks. Do not use a malicious image, a public exploit,
or an end-of-life operating system as the primary fixture. Destroy the current
lab target before replacing it, so the POC never runs overlapping EC2 targets.

Amazon ECR/container scanning may be documented only as a separate comparison
path. It is not part of the EC2-to-SSM remediation MVP unless this SPEC is
explicitly expanded to include ECR, registry scanning, and image rebuild
remediation.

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

# AgentCore Inspector SSM POC

A compact, public AWS security and CloudOps POC that demonstrates how bounded
agent reasoning can investigate an Amazon Inspector finding, gather EC2 and
SSM context, propose a typed remediation, wait for human approval, execute a
scoped SSM action, and verify the outcome.

The intended message is simple: agentic AI helps with investigation and
reasoning; deterministic controls, human approval, IAM, and AWS enforce what
can actually happen.

## Target demo

1. Select a sanitized Inspector finding for `EC2_LAB_01`.
2. Analyze Inspector, EC2, SSM, Inventory, and patch evidence.
3. Display a typed remediation recommendation and its confidence.
4. Explain whether patching, rebooting, or scheduled maintenance is required.
5. Approve or reject one eligible disposable-lab remediation.
6. Watch the narrowly scoped SSM execution and post-action verification.
7. Destroy the lab and confirm that no recurring resources remain.

## Technology

- Python and Strands Agents SDK
- Amazon Bedrock AgentCore Runtime and configurable Bedrock model
- Amazon Inspector, EC2, and AWS Systems Manager
- Pydantic-style typed contracts and deterministic policy checks
- Terraform for disposable personal-lab infrastructure

## Scope

This is a personal learning and portfolio project. It uses only a disposable
personal AWS lab through profile `amit`; it never uses office, customer,
GovTech, GCC, or production systems. The lab requires no SSH or public inbound
ports.

The MVP is deliberately bounded. It does not include autonomous remediation,
arbitrary shell execution, broad IAM access, cross-account actions, ITSM,
Tenable/Nessus, Kubernetes, or Windows patching.

## Repository safety

This public repository must never contain real credentials, account IDs, ARNs,
resource IDs, IP addresses, hostnames, DNS names, Terraform state, or raw AWS
exports. Examples and evidence use aliases such as `ACCOUNT_A`, `EC2_LAB_01`,
and `FINDING_01`.

See [SPEC.md](SPEC.md) for the MVP contract and [CONTEXT.md](CONTEXT.md) for
the current implementation state.

## Local workflow slice

The first runnable slice uses only synthetic, public-safe fixtures. It proves
the typed triage, planning, policy, and verification boundaries without AWS or
a model API:

```bash
uv sync --extra dev
uv run pytest -q
uv run agentcore-inspector-ssm-demo
```

The demo returns an approval-pending SSM patch recommendation for
`FINDING_01`; it does not execute a command or contact AWS.

## Two-layer demonstration order

The MVP is built in two layers with the same safety boundary.

### Phase 1: local deterministic vulnerability demonstration

This phase uses a tiny npm fixture pinned to an intentionally vulnerable
dependency. Trivy produces the baseline JSON finding; the workflow sanitizes
it, proposes an exact fixed version, waits for explicit approval, updates a
disposable copy, runs the fixture test, and rescans.

```bash
# Baseline scan and proposal; stops before changing anything.
scripts/local-demo.sh

# Explicit approval: updates only the allow-listed dependency in a disposable copy.
scripts/local-demo.sh --approve
```

The command creates only local evidence under `~/.AGENTS-temp/va_agent/` and
does not require Docker, AWS, ECR, SSM, or a paid model. The fixture is
intentionally vulnerable but contains no malware, exploit payload, listener,
credential, or destructive behavior.

### Phase 2: AWS adapter demonstration

After Phase 1 is green, the same typed proposal and deterministic policy are
connected to one real Amazon Inspector finding for one disposable EC2 target.
The AWS path remains read-only until a separate target-bound, expiring human
approval authorizes a narrowly scoped SSM action. Terraform destroy and tagged
cleanup verification remain mandatory.

See [docs/POC-PHASE-PLAN.md](docs/POC-PHASE-PLAN.md) for the complete phase
order, acceptance gates, and non-goals.

## AWS read-only adapter

The repository now includes a Boto3-backed evidence source for one explicitly
bound lab finding. It uses only Inspector `list_findings`, EC2
`describe_instances`, SSM `describe_instance_information`, and SSM
`list_inventory_entries`. Runtime binding values remain local in `.env` or an
equivalent secret store and are never returned by the workflow.

The adapter is covered by fake-client tests and is not invoked by the local
demo. A live run requires a later scoped personal-account decision; no AWS
call is made during normal test or demo execution.

## Disposable live lab

The approved live-lab path is deterministic and intentionally small:

```bash
LAB_VPC_ID=VPC_ID_LOCAL_ONLY LAB_SUBNET_ID=SUBNET_ID_LOCAL_ONLY LAB_AMI_ID=AMI_ID_LOCAL_ONLY scripts/lab.sh preflight
LAB_VPC_ID=VPC_ID_LOCAL_ONLY LAB_SUBNET_ID=SUBNET_ID_LOCAL_ONLY LAB_AMI_ID=AMI_ID_LOCAL_ONLY scripts/lab.sh plan
LAB_VPC_ID=VPC_ID_LOCAL_ONLY LAB_SUBNET_ID=SUBNET_ID_LOCAL_ONLY LAB_AMI_ID=AMI_ID_LOCAL_ONLY scripts/lab.sh apply
# ...run only a separately approved, target-bound SSM remediation...
scripts/lab.sh destroy
```

After an approved apply, start the bounded Inspector watcher to enforce the
cleanup deadline. It exits when a finding appears; otherwise it destroys the
lab and runs the cleanup verification after eight hours.

```bash
scripts/await-inspector-finding.sh
```

Preflight is read-only. It requires the `amit` profile, zero pre-existing EC2
instances, already-enabled Inspector EC2 scanning, and an explicitly approved
existing VPC/subnet. It writes resource identifiers only to ignored local
Terraform inputs. Terraform creates one `t3.micro` Amazon Linux 2023 instance,
an empty-ingress security group, and the least-privilege EC2 SSM role/profile.
No VPC, NAT, endpoint, EIP, load balancer, database, bucket, ECR repository,
or AgentCore service is created by this command.

The existing-VPC instance receives the separately approved public IPv4 address
solely for SSM and Inspector HTTPS access. It has no inbound access, no SSH
key, IMDSv2 required, and DNS/HTTPS-only egress. `destroy` removes the Terraform
resources and performs a tagged EC2, volume, snapshot, security-group, role,
and instance-profile cleanup check.

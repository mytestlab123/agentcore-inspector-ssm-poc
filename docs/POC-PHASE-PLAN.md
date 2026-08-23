# POC phase plan

## Purpose

Deliver one safe, demonstrable vulnerability-assessment flow in two layers.
The layers share the same typed evidence, proposal, policy, approval, and
verification concepts, but they use different scanners and remediation
surfaces.

## Phase order

### Phase 1 - local deterministic demonstration (current focus)

Use a tiny repository fixture with a deliberately vulnerable, non-malicious
npm dependency. Trivy scans the lockfile and emits JSON. The local workflow
sanitizes the result, creates a typed recommendation for the exact fixed
version, evaluates deterministic policy, waits for an explicit local approval,
updates the dependency lockfile, runs the fixture test, and rescans.

The baseline must show a known finding. The fixed run must show that the
selected finding is no longer present. No AWS account, EC2, ECR, Docker
daemon, paid model, or remote execution is required for the first proof.

Expected flow:

```text
fixture lockfile
  -> Trivy JSON finding
  -> sanitized local evidence
  -> typed update proposal
  -> deterministic policy
  -> explicit approval
  -> exact package update
  -> test and Trivy verification
```

Acceptance gates:

- the baseline scan finds the pinned vulnerable package and a fixed version;
- raw paths, URLs, and scanner metadata do not cross the model/public boundary;
- malformed, mismatched, unsupported, or unapproved proposals fail closed;
- the fixer can change only the allow-listed package and lockfile;
- the post-fix scan is clean for the selected finding;
- the whole run is repeatable from a repo-owned command;
- no Docker or AWS resource is required.

### Phase 2 - AWS adapter demonstration (after Phase 1)

Reuse the Phase 1 contracts and policy with a real Amazon Inspector finding
bound to one disposable EC2 target. The adapter collects Inspector, EC2, SSM,
and inventory evidence. The recommendation remains read-only until a separate
target-bound, expiring approval authorizes one narrowly scoped SSM action.

Expected flow:

```text
Inspector finding
  -> sanitized AWS evidence
  -> shared typed proposal
  -> shared deterministic policy
  -> target-bound approval
  -> scoped SSM remediation
  -> SSM/Inspector verification
  -> Terraform destroy and cleanup proof
```

Phase 2 adds AWS cost, runtime readiness, Inspector scan timing, and cleanup
gates. It must not weaken Phase 1's policy or approval model.

## Explicit non-goals

- Do not use malware, an exploit payload, a backdoor, or an EOL image as the
  demonstration fixture.
- Do not use `npm update` or `pip install --upgrade` without a package allowlist
  and a fixed-version recommendation.
- Do not deploy AgentCore or call a paid model during Phase 1.
- Do not create ECR, EC2, networking, or other AWS resources during Phase 1.
- Do not execute a local fix merely because a scanner found a vulnerability;
  approval remains a separate state transition.

## Initial implementation slices

1. Add this phase contract to `SPEC.md` and keep the AWS path as Phase 2.
2. Add a tiny npm fixture pinned to `lodash@4.17.20` and verify its finding with
   Trivy's current local vulnerability database.
3. Add a repo-owned local scan command that emits sanitized JSON evidence.
4. Add typed local proposal and policy tests, including fail-closed cases.
5. Add an approval-gated exact-version fixer and before/after verification.
6. Add the Phase 1 demo and update the learning documentation.
7. Only after Phase 1 passes, implement the live AWS adapter path.

## Evidence and cleanup

Raw scanner JSON stays under `~/.AGENTS-temp/va_agent/` or an ignored local
run directory. Public examples use aliases such as `LOCAL_FIXTURE_01` and
`FINDING_01`. Phase 1 cleanup removes temporary virtual environments, package
install directories, scanner reports, and caches created by the run. Phase 2
retains the existing Terraform destroy and tagged-resource verification path.

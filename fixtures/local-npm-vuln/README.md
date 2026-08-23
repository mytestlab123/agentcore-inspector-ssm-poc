# Local npm vulnerability fixture

This fixture is intentionally vulnerable but not malicious. It pins
`lodash@4.17.20`, which the current Trivy database reports with known package
vulnerabilities and a fixed version. The fixture contains no exploit payload,
network listener, credential, or destructive code.

The local Phase 1 workflow will:

1. scan this directory with Trivy;
2. sanitize the finding to `LOCAL_FIXTURE_01`;
3. propose an exact dependency update;
4. require explicit approval; and
5. update, test, and rescan a disposable working copy.

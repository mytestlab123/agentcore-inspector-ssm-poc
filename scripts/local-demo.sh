#!/usr/bin/bash
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
exec uv --directory "$repo_root" run python -m agentcore_inspector_ssm_poc.local_demo "$@"

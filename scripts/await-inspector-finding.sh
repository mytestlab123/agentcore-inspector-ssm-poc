#!/usr/bin/bash
set -euo pipefail

# Poll the one Terraform-managed lab target. If Inspector does not produce a
# finding within the approved window, destroy the complete lab automatically.
repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
infra_dir="$repo_root/infra"
region="ap-southeast-1"
profile="amit"
max_wait_seconds="${INSPECTOR_MAX_WAIT_SECONDS:-28800}"
poll_seconds="${INSPECTOR_POLL_SECONDS:-300}"
personal_env=(env -u AWS_PROFILE -u AWS_DEFAULT_PROFILE -u AWS_REGION -u AWS_DEFAULT_REGION)

if ! [[ "$max_wait_seconds" =~ ^[1-9][0-9]*$ && "$poll_seconds" =~ ^[1-9][0-9]*$ ]]; then
  echo "INSPECTOR_MAX_WAIT_SECONDS and INSPECTOR_POLL_SECONDS must be positive integers." >&2
  exit 64
fi

instance_id="$(terraform -chdir="$infra_dir" output -raw lab_instance_id)"
started_at="$(date +%s)"

while true; do
  finding_count="$("${personal_env[@]}" aws inspector2 list-findings \
    --profile "$profile" \
    --region "$region" \
    --filter-criteria "{\"resourceId\":[{\"comparison\":\"EQUALS\",\"value\":\"$instance_id\"}],\"resourceType\":[{\"comparison\":\"EQUALS\",\"value\":\"AWS_EC2_INSTANCE\"}]}" \
    --query 'length(findings)' \
    --output text)"

  if [[ "$finding_count" =~ ^[1-9][0-9]*$ ]]; then
    echo "Inspector finding detected for the approved lab target."
    exit 0
  fi

  if (( $(date +%s) - started_at >= max_wait_seconds )); then
    echo "Inspector deadline reached without a finding; destroying the disposable lab."
    /usr/bin/bash "$repo_root/scripts/lab.sh" destroy
    exit 2
  fi

  sleep "$poll_seconds"
done

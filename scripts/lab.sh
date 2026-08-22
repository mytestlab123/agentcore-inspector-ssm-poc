#!/usr/bin/env bash
set -euo pipefail

action="${1:-}"
if [[ "$action" != "preflight" && "$action" != "plan" && "$action" != "apply" && "$action" != "destroy" ]]; then
  echo "Usage: scripts/lab.sh {preflight|plan|apply|destroy}" >&2
  exit 64
fi

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
infra_dir="$repo_root/infra"
tfvars_path="$infra_dir/local.auto.tfvars.json"
plan_path="$infra_dir/lab.tfplan"
profile="${AWS_PROFILE:-amit}"
region="${AWS_REGION:-ap-southeast-1}"
ttl="${LAB_TTL:-$(date +%d-%m-%y)}"

run_preflight() {
  uv --directory "$repo_root" run python -m agentcore_inspector_ssm_poc.lab_preflight \
    --profile "$profile" \
    --region "$region" \
    --ttl "$ttl" \
    --write-tfvars "$tfvars_path"
}

case "$action" in
  preflight)
    run_preflight
    ;;
  plan)
    run_preflight
    terraform -chdir="$infra_dir" init
    terraform -chdir="$infra_dir" plan -out="$plan_path"
    ;;
  apply)
    run_preflight
    terraform -chdir="$infra_dir" init
    terraform -chdir="$infra_dir" plan -out="$plan_path"
    terraform -chdir="$infra_dir" apply "$plan_path"
    ;;
  destroy)
    terraform -chdir="$infra_dir" init
    terraform -chdir="$infra_dir" destroy -auto-approve
    uv --directory "$repo_root" run python -m agentcore_inspector_ssm_poc.lab_cleanup \
      --profile "$profile" \
      --region "$region"
    ;;
esac

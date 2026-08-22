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
profile="amit"
region="ap-southeast-1"
ttl="${LAB_TTL:-$(date +%d-%m-%y)}"
personal_env=(env -u AWS_PROFILE -u AWS_DEFAULT_PROFILE -u AWS_REGION -u AWS_DEFAULT_REGION)

run_preflight() {
  : "${LAB_VPC_ID:?Set LAB_VPC_ID to the approved existing VPC ID}"
  : "${LAB_SUBNET_ID:?Set LAB_SUBNET_ID to the approved existing subnet ID}"
  : "${LAB_AMI_ID:?Set LAB_AMI_ID to the approved old Amazon Linux 2023 AMI ID}"
  "${personal_env[@]}" uv --directory "$repo_root" run python -m agentcore_inspector_ssm_poc.lab_preflight \
    --profile "$profile" \
    --region "$region" \
    --ttl "$ttl" \
    --vpc-id "$LAB_VPC_ID" \
    --subnet-id "$LAB_SUBNET_ID" \
    --ami-id "$LAB_AMI_ID" \
    --write-tfvars "$tfvars_path"
}

case "$action" in
  preflight)
    run_preflight
    ;;
  plan)
    run_preflight
    "${personal_env[@]}" terraform -chdir="$infra_dir" init
    "${personal_env[@]}" terraform -chdir="$infra_dir" plan -out="$plan_path"
    ;;
  apply)
    run_preflight
    "${personal_env[@]}" terraform -chdir="$infra_dir" init
    "${personal_env[@]}" terraform -chdir="$infra_dir" plan -out="$plan_path"
    "${personal_env[@]}" terraform -chdir="$infra_dir" apply "$plan_path"
    ;;
  destroy)
    "${personal_env[@]}" terraform -chdir="$infra_dir" init
    "${personal_env[@]}" terraform -chdir="$infra_dir" destroy -auto-approve
    "${personal_env[@]}" uv --directory "$repo_root" run python -m agentcore_inspector_ssm_poc.lab_cleanup \
      --profile "$profile" \
      --region "$region"
    ;;
esac

#!/usr/bin/env bash
set +x
set -euo pipefail
umask 077

# Validate arguments
if [[ $# -lt 2 || ${2:-} == -* ]]; then
    echo 'Usage: scripts/tf-wrapper.sh <dev|iam> <command> [options]' >&2
    exit 1
fi

# Resolve repository root
root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)

# Select Terraform target
target="$1"
shift


case "$target" in
    dev)
        workdir="$root/terraform/environments/dev"
        backend_profile="terraform-backend-dev"
        provider_profile="terraform-dev"
        ;;

    iam)
        workdir="$root/terraform/iam"
        backend_profile="terraform-backend-iam"
        provider_profile="terraform-iam-admin"
        ;;

    *)
        echo "ERROR: Unsupported target: $target" >&2
        exit 1
        ;;
esac

cd "$workdir"

echo "Terraform target: $target" >&2
echo "Working directory: $workdir" >&2

[[ ${TF_WORKSPACE:-default} == default && -z ${TF_DATA_DIR:-} ]] || exit 1
export TF_WORKSPACE=default
unset ALIBABA_CLOUD_ACCESS_KEY_ID ALIBABA_CLOUD_ACCESS_KEY_SECRET ALIBABA_CLOUD_SECURITY_TOKEN
unset ALICLOUD_ACCESS_KEY ALICLOUD_SECRET_KEY ALICLOUD_SECURITY_TOKEN TF_VAR_provider_sts
ots=cd-tflock-01.cn-shanghai.ots.aliyuncs.com
export NO_PROXY="${NO_PROXY:+$NO_PROXY,}$ots"
export no_proxy="${no_proxy:+$no_proxy,}$ots"

get_sts_credentials() {
    local profile=$1 arn
    arn=$(aliyun sts GetCallerIdentity --profile "$profile" | jq -er '.Arn') || return 1
    if [[ "$arn" != "acs:ram::1376756018818626:user/$profile" ]]; then
        echo "Unexpected identity for $profile" >&2
        return 1
    fi
    echo "CLI verified $arn" >&2
    jq -ce --arg p "$profile" '
      [.profiles[] | select(.name == $p and .mode == "OAuth")]
      | if length != 1 then error("Check OAuth profile " + $p) else .[0] end
      | if (.sts_expiration|type) != "number" or .sts_expiration <= now + 300
        then error("Refresh STS before proceeding: " + $p) else . end
      | {access_key_id, access_key_secret, security_token: .sts_token}
      | if all(.[]; type == "string" and length > 0) then .
        else error("Incomplete STS credentials for " + $p) end
    ' "$HOME/.aliyun/config.json"
}

##改成对应profile参数
backend=$(get_sts_credentials "$backend_profile")
provider=$(get_sts_credentials "$provider_profile")

ALIBABA_CLOUD_ACCESS_KEY_ID=$(jq -er .access_key_id <<< "$backend")
ALIBABA_CLOUD_ACCESS_KEY_SECRET=$(jq -er .access_key_secret <<< "$backend")
ALIBABA_CLOUD_SECURITY_TOKEN=$(jq -er .security_token <<< "$backend")
if [[ "$ALIBABA_CLOUD_ACCESS_KEY_ID" == "$(jq -er .access_key_id <<< "$provider")" ]]; then
    echo 'Unexpected shared STS key' >&2
    exit 1
fi
export ALIBABA_CLOUD_ACCESS_KEY_ID ALIBABA_CLOUD_ACCESS_KEY_SECRET ALIBABA_CLOUD_SECURITY_TOKEN
export TF_VAR_provider_sts="$provider"
#清理中间变量unset backend, unset provider
unset backend provider
#exec 会使用新的程序terraform替换当前 Shell 进程
exec terraform "$@"

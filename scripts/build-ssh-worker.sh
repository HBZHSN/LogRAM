#!/bin/sh
set -eu

case "${1:-}" in
    linux-x64|linux-arm64) rid=$1; shift ;;
    *) echo "Usage: $0 {linux-x64|linux-arm64} [dotnet publish arguments]" >&2; exit 2 ;;
esac

root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
output=$(mktemp -d)
trap 'rm -rf -- "$output"' EXIT
dotnet publish "$root/LogRAM.SshWorker/LogRAM.SshWorker.csproj" -c Release -r "$rid" \
    -p:IncludeSshWorkerPayloads=false -o "$output" "$@"
mkdir -p "$root/artifacts/ssh-worker"
install -m 755 "$output/LogRAM.SshWorker" "$root/artifacts/ssh-worker/logram-ssh-$rid"

#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")" && pwd -P)
runtime="$root/.runtime"
binary="$runtime/meko-1.20261215.0/bin/meko"
exec env -i PATH=/usr/bin:/bin HOME="$runtime/home" MEKO_HOME="$runtime/state" \
  MEKO_CALL_HOME=false YB_DISABLE_CALLHOME=1 "$binary" stop

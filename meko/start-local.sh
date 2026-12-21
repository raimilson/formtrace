#!/usr/bin/env bash
set -euo pipefail
umask 077

root=$(cd "$(dirname "$0")" && pwd -P)
runtime="$root/.runtime"
version=1.20261215.0
port="${MEKO_LOCAL_PORT:-18777}"
if [[ ! "$port" =~ ^[1-9][0-9]{3,4}$ ]] || (( port < 1024 || port > 65535 )); then
  echo "MEKO_LOCAL_PORT must be 1024–65535." >&2
  exit 2
fi
case "$(uname -s)-$(uname -m)" in
  Darwin-arm64) arch=darwin-arm64 ;;
  Linux-x86_64) arch=linux-x64 ;;
  Linux-aarch64) arch=linux-arm64 ;;
  *) echo "Unsupported platform for Meko release $version." >&2; exit 2 ;;
esac
mkdir -p "$runtime/home" "$runtime/state"
binary="$runtime/meko-$version/bin/meko"
if [[ ! -x "$binary" ]]; then
  package="meko-$version-$arch.tar.gz"
  base="https://github.com/yugabyte/meko/releases/download/meko-v$version"
  stage=$(mktemp -d "$runtime/bootstrap.XXXXXXXX")
  trap 'rm -rf "$stage"' EXIT
  openssl_cmd="${OPENSSL:-openssl}"
  cd "$stage"
  curl -fsSL --retry 2 -o SHA256SUMS "$base/SHA256SUMS"
  curl -fsSL --retry 2 -o SHA256SUMS.sig "$base/SHA256SUMS.sig"
  curl -fsSL --retry 2 -o release-2026.pub "https://raw.githubusercontent.com/yugabyte/meko/meko-v$version/src/meko/internal/update/keys/release-2026.pub"
  printf '%s  %s\n' 17a7e3cf608f9e6b48f5b1f124a2f713ea634a354c65f8399f18a146f128b850 release-2026.pub | shasum -a 256 -c -
  read -r _ signature < SHA256SUMS.sig
  printf '%s' "$signature" | "$openssl_cmd" base64 -d -A -out signature.bin
  "$openssl_cmd" pkeyutl -verify -pubin -inkey release-2026.pub -rawin -in SHA256SUMS -sigfile signature.bin
  curl -fsSL --retry 2 -o "$package" "$base/$package"
  awk -v package="$package" '$2 == package {print $1 "  " $2}' SHA256SUMS | shasum -a 256 -c -
  tar -xzf "$package"
  mv "meko-$version" "$runtime/"
  cd "$root"
  rm -rf "$stage"
  trap - EXIT
fi

cat > "$runtime/state/config.toml" <<'EOF'
[server]
auth = "token"
[web]
access = "local"
enabled = false
[secrets]
store = "file"
[update]
channel = "off"
auto = false
[call_home]
enabled = false
EOF

if [[ "$arch" == darwin-* ]]; then
  exec env -i PATH=/usr/bin:/bin HOME="$runtime/home" MEKO_HOME="$runtime/state" \
    MEKO_CALL_HOME=false YB_DISABLE_CALLHOME=1 /usr/bin/sandbox-exec \
    -D "MEKO_RUN=$runtime/state/run" -f "$root/loopback.sb" "$binary" serve --port "$port"
fi
exec env -i PATH=/usr/bin:/bin HOME="$runtime/home" MEKO_HOME="$runtime/state" \
  MEKO_CALL_HOME=false YB_DISABLE_CALLHOME=1 "$binary" serve --port "$port"

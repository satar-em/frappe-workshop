#!/usr/bin/env bash
set -euo pipefail

PROJECT="$(cd -P -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
DOWNLOAD_DIR="$PROJECT/.lab/.em-temp"

[[ "$(uname -s)" == Linux && "$(uname -m)" == x86_64 ]] || {
  echo "These local service binaries target Linux x86_64." >&2
  exit 1
}
for cmd in curl sha256sum; do
  command -v "$cmd" >/dev/null || { echo "Missing prerequisite: $cmd" >&2; exit 1; }
done
for item in "$PROJECT/.lab" "$DOWNLOAD_DIR"; do
  [[ ! -L "$item" ]] || { echo "Refusing symlink: $item" >&2; exit 1; }
done
mkdir -p "$DOWNLOAD_DIR"

fetch_verified() {
  local name="$1" url="$2" checksum="$3"
  local target="$DOWNLOAD_DIR/$name" temporary="$DOWNLOAD_DIR/$name.part"

  [[ ! -L "$target" && ! -d "$target" ]] || { echo "Unexpected target: $name" >&2; exit 1; }
  if [[ -f "$target" ]] && printf '%s  %s\n' "$checksum" "$target" | sha256sum -c --status; then
    echo "Already verified: $name"
    return
  fi

  rm -f -- "$temporary"
  curl --proto "=https" --proto-redir "=https" -fL --retry 3 --retry-delay 2 -o "$temporary" "$url"
  printf '%s  %s\n' "$checksum" "$temporary" | sha256sum -c -
  mv -- "$temporary" "$target"
}

fetch_verified \
  mariadb-11.8.10-linux-systemd-x86_64.tar.gz \
  https://mirrors.aliyun.com/mariadb/mariadb-11.8.10/bintar-linux-systemd-x86_64/mariadb-11.8.10-linux-systemd-x86_64.tar.gz \
  15ca40274597af84fa8f89f8248b37740c5a712c003df80b4c7b32a4486e2027

fetch_verified \
  redis-7.4.12.tar.gz \
  https://download.redis.io/releases/redis-7.4.12.tar.gz \
  56588ee1648539556f2b6cf4e873e3734afbbe40fa952fec2fcd6b6d7dae2924

echo "Downloads completed and checksums verified."
ls -lh "$DOWNLOAD_DIR"

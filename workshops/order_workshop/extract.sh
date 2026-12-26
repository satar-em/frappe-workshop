#!/usr/bin/env bash
set -euo pipefail

PROJECT="$(cd -P -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
DOWNLOAD_DIR="$PROJECT/.lab/.em-temp"
PREFIX="$PROJECT/.lab/services-bin"
STAGE="$PROJECT/.lab/services-bin.installing"
MARIADB_ARCHIVE="$DOWNLOAD_DIR/mariadb-11.8.10-linux-systemd-x86_64.tar.gz"
REDIS_ARCHIVE="$DOWNLOAD_DIR/redis-7.4.12.tar.gz"

[[ "$(uname -s)" == Linux && "$(uname -m)" == x86_64 ]] || {
  echo "These local service binaries target Linux x86_64." >&2
  exit 1
}
for cmd in tar make gcc find realpath sha256sum nproc; do
  command -v "$cmd" >/dev/null || { echo "Missing prerequisite: $cmd" >&2; exit 1; }
done
JOBS="${JOBS:-$(nproc)}"
[[ "$JOBS" =~ ^[1-9][0-9]*$ ]] || { echo "JOBS must be a positive integer" >&2; exit 1; }
for item in "$PROJECT/.lab" "$DOWNLOAD_DIR" "$PREFIX" "$STAGE"; do
  [[ ! -L "$item" ]] || { echo "Refusing symlink: $item" >&2; exit 1; }
done

[[ -f "$MARIADB_ARCHIVE" && -f "$REDIS_ARCHIVE" ]] || {
  echo "Run ./download.sh first." >&2
  exit 1
}
printf '%s  %s\n' \
  15ca40274597af84fa8f89f8248b37740c5a712c003df80b4c7b32a4486e2027 "$MARIADB_ARCHIVE" \
  56588ee1648539556f2b6cf4e873e3734afbbe40fa952fec2fcd6b6d7dae2924 "$REDIS_ARCHIVE" | sha256sum -c -

[[ ! -e "$PREFIX" ]] || {
  echo "services-bin already exists. Inspect it before proceeding." >&2
  exit 1
}
[[ ! -e "$STAGE" ]] || {
  echo "Temporary installation directory already exists. Inspect it before proceeding." >&2
  exit 1
}

mkdir -p "$STAGE/bin" "$STAGE/sbin"

# Extract MariaDB without installing anything into the host system.
tar -xzf "$MARIADB_ARCHIVE" -C "$STAGE" --strip-components=1
INSTALL_DB="$(find "$STAGE" -type f -name mariadb-install-db -print -quit)"
[[ -n "$INSTALL_DB" ]] || { echo "mariadb-install-db not found in archive" >&2; exit 1; }

if [[ ! -e "$STAGE/bin/mariadb-install-db" ]]; then
  ln -s "$(realpath --relative-to="$STAGE/bin" "$INSTALL_DB")" "$STAGE/bin/mariadb-install-db"
fi

for exe in mariadbd mariadb mariadb-dump; do
  if [[ ! -x "$STAGE/bin/$exe" && ! -x "$STAGE/sbin/$exe" ]]; then
    FOUND="$(find "$STAGE" -type f -name "$exe" -print -quit)"
    [[ -n "$FOUND" ]] || { echo "Missing MariaDB executable: $exe" >&2; exit 1; }
    ln -s "$(realpath --relative-to="$STAGE/bin" "$FOUND")" "$STAGE/bin/$exe"
  fi
done

if [[ ! -f "$STAGE/include/mariadb/mysql.h" && -f "$STAGE/include/mysql/mysql.h" ]]; then
  ln -s mysql "$STAGE/include/mariadb"
fi
[[ -f "$STAGE/include/mariadb/mysql.h" ]] || {
  echo "MariaDB development headers not found" >&2
  exit 1
}

if [[ ! -e "$STAGE/lib/libmariadb.so" && ! -e "$STAGE/lib64/libmariadb.so" && \
      ! -e "$STAGE/lib/x86_64-linux-gnu/libmariadb.so" ]]; then
  LIB="$(find "$STAGE" \( -type f -o -type l \) -name 'libmariadb.so*' -print -quit)"
  [[ -n "$LIB" ]] || { echo "MariaDB Connector/C library not found" >&2; exit 1; }
  mkdir -p "$STAGE/lib"
  ln -s "$(realpath --relative-to="$STAGE/lib" "$LIB")" "$STAGE/lib/libmariadb.so"
fi

# Build Redis from its verified source archive into the same project prefix.
BUILD="$(mktemp -d "$DOWNLOAD_DIR/redis-build.XXXXXXXX")"
trap 'rm -rf -- "$BUILD"' EXIT
tar -xzf "$REDIS_ARCHIVE" -C "$BUILD" --strip-components=1
make -C "$BUILD" -j"$JOBS"
make -C "$BUILD" PREFIX="$STAGE" install

for exe in redis-server redis-cli; do
  [[ -x "$STAGE/bin/$exe" ]] || { echo "Missing Redis executable: $exe" >&2; exit 1; }
done

mv -- "$STAGE" "$PREFIX"
echo "Local MariaDB 11.8.10 and Redis 7.4.12 installation completed."
echo "Prefix: $PREFIX"

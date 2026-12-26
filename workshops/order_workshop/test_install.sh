#!/usr/bin/env bash
set -euo pipefail

PROJECT="$(cd -P -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT"
source "$PROJECT/env.sh"

python "$PROJECT/doctor.py" host
[[ "$(mariadb --version)" == *"11.8.10"* ]] || { echo "Expected MariaDB 11.8.10" >&2; exit 1; }
[[ "$(redis-server --version)" == *"v=7.4.12"* ]] || { echo "Expected Redis 7.4.12" >&2; exit 1; }


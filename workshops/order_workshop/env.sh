# Source from Bash in a dedicated workshop terminal.
ORDER_LAB_HOME="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)" || return 1
export ORDER_LAB_HOME
runtime="$ORDER_LAB_HOME/.lab"
private_dirs=(
  "$runtime" "$runtime"/{home,tmp,cache,config,data,state,tools,node,python,services,services-bin}
  "$runtime/services/native"
)
for lab_path in "${private_dirs[@]}" "$runtime/.em-temp" "$runtime/services-bin.installing" "$ORDER_LAB_HOME/frappe-bench"; do
  if [[ -L "$lab_path" ]]; then
    echo "Refusing linked project path: $lab_path" >&2
    unset runtime lab_path private_dirs
    return 1
  fi
  if [[ -e "$lab_path" && ( ! -d "$lab_path" || ! -O "$lab_path" ) ]]; then
    echo "Refusing non-directory or non-owned runtime path: $lab_path" >&2
    unset runtime lab_path private_dirs
    return 1
  fi
done
(umask 077; mkdir -p "$runtime"/{home,tmp,cache,config,data,state,tools,node,python,services,services-bin} "$runtime/services/native") || return 1
for lab_path in "${private_dirs[@]}"; do
  chmod 700 -- "$lab_path" || {
    echo "Cannot make runtime directory private: $lab_path" >&2
    unset runtime lab_path private_dirs
    return 1
  }
done
for lab_path in "$runtime/.em-temp" "$runtime/services-bin.installing"; do
  if [[ -d "$lab_path" ]]; then
    chmod 700 -- "$lab_path" || {
      echo "Cannot make runtime directory private: $lab_path" >&2
      unset runtime lab_path private_dirs
      return 1
    }
  fi
done
unset lab_path private_dirs
export HOME="$runtime/home" TMPDIR="$runtime/tmp" TMP="$runtime/tmp" TEMP="$runtime/tmp"
export XDG_CACHE_HOME="$runtime/cache" XDG_CONFIG_HOME="$runtime/config"
export XDG_DATA_HOME="$runtime/data" XDG_STATE_HOME="$runtime/state"
export UV_CACHE_DIR="$runtime/cache/uv" UV_PYTHON_INSTALL_DIR="$runtime/python"
export PIP_CACHE_DIR="$runtime/cache/pip" YARN_CACHE_FOLDER="$runtime/cache/yarn"
export npm_config_cache="$runtime/cache/npm" npm_config_prefix="$runtime/node"
export PYTHONDONTWRITEBYTECODE=1 HISTFILE="$runtime/home/.bash_history"
export IPYTHONDIR="$runtime/home/.ipython" PYTHON_HISTORY="$runtime/home/.python_history"
lab_bins="$runtime/tools/bin:$runtime/node/bin:$runtime/services-bin/bin:$runtime/services-bin/sbin"
case "$PATH" in
  "$lab_bins:"*) ;;
  *) export PATH="$lab_bins:$PATH" ;;
esac
unset runtime lab_bins

# The Linux pathname limit for a Unix socket is 107 bytes plus its terminator.
unset FRAPPE_BENCH_ROOT
if [[ -d "$ORDER_LAB_HOME/frappe-bench/apps/frappe" ]]; then
  lab_socket="$ORDER_LAB_HOME/frappe-bench/flow-server/flow.sock"
  if (( $(printf %s "$lab_socket" | wc -c) > 107 )); then
    lab_alias="$ORDER_LAB_HOME/b"
    if [[ ! -e "$lab_alias" && ! -L "$lab_alias" ]]; then
      ln -s -- frappe-bench "$lab_alias" || return 1
    fi
    if [[ ! -L "$lab_alias" || "$(readlink -- "$lab_alias")" != frappe-bench ]]; then
      echo "Cannot use the Flow shortcut. Review $lab_alias." >&2
      return 1
    fi
    export FRAPPE_BENCH_ROOT="$lab_alias"
    if (( $(printf %s "$lab_alias/flow-server/flow.sock" | wc -c) > 107 )); then
      echo "The project path is still too long for the optional Flow socket." >&2
    fi
  fi
  unset lab_alias lab_socket
fi

# Support a development package unpacked under the local MariaDB prefix.
lab_prefix="$ORDER_LAB_HOME/.lab/services-bin"
for lab_lib in "$lab_prefix/lib" "$lab_prefix/lib64" "$lab_prefix/lib/x86_64-linux-gnu"; do
  if [[ -f "$lab_lib/libmariadb.so" && -f "$lab_prefix/include/mariadb/mysql.h" ]]; then
    export MYSQLCLIENT_CFLAGS="-I$lab_prefix/include/mariadb"
    export MYSQLCLIENT_LDFLAGS="-L$lab_lib -lmariadb"
    case ":${LD_LIBRARY_PATH:-}:" in
      *":$lab_lib:"*) ;;
      *) export LD_LIBRARY_PATH="$lab_lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}" ;;
    esac
    break
  fi
done
for lab_pc in "$lab_prefix/lib/pkgconfig" "$lab_prefix/lib64/pkgconfig" \
              "$lab_prefix/lib/x86_64-linux-gnu/pkgconfig" "$lab_prefix/share/pkgconfig"; do
  if [[ -d "$lab_pc" ]]; then
    case ":${PKG_CONFIG_PATH:-}:" in
      *":$lab_pc:"*) ;;
      *) export PKG_CONFIG_PATH="$lab_pc${PKG_CONFIG_PATH:+:$PKG_CONFIG_PATH}" ;;
    esac
  fi
done
unset lab_lib lab_pc lab_prefix

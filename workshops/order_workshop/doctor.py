"""Non-destructive local checks. Does not contact the AI gateway or read API keys."""
import argparse
import os
import json
import platform
import re
import shutil
import socket
import subprocess
import sys
from pathlib import Path

folder = Path(__file__).resolve().parent
bench = folder / "frappe-bench"
lab = folder / ".lab"
service_prefix = lab / "services-bin"
tool_prefix = lab / "tools"
node_prefix = lab / "node"
issues = []


def check(label, value, detail=""):
    print((" OK  " if value else "CHECK"), label, detail)
    if not value:
        issues.append(label)


def output(*argv):
    try:
        proc = subprocess.run(argv, capture_output=True, timeout=12, text=True)
        if proc.returncode == 0:
            return proc.stdout.strip().splitlines()[0] if proc.stdout.strip() else "OK"
    except (OSError, subprocess.TimeoutExpired):
        pass
    return ""


def is_inside(path, root):
    if not path:
        return False
    try:
        Path(path).resolve().relative_to(Path(root).resolve())
        return True
    except (OSError, ValueError):
        return False


def sdk_flags_ok(prefix, env):
    include = prefix / "include/mariadb"
    if env.get("MYSQLCLIENT_CFLAGS") != f"-I{include}" or not (include / "mysql.h").is_file():
        return False
    return any(env.get("MYSQLCLIENT_LDFLAGS") == f"-L{directory} -lmariadb"
               and (directory / "libmariadb.so").is_file()
               for directory in (prefix / "lib", prefix / "lib64", prefix / "lib/x86_64-linux-gnu"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("level", nargs="?", choices=["demo", "preflight", "tools", "host", "data", "bench", "app"], default="demo")
    parser.add_argument("--site", choices=("development.localhost", "test-order.localhost", "restore-lab.localhost"),
                        default="development.localhost")
    args = parser.parse_args()
    issues.clear()
    level, site = args.level, args.site
    web_port = 8001 if site == "restore-lab.localhost" else 8000
    print("Checking", level, "at", folder)
    check("Python >= 3.10", sys.version_info[:2] >= (3, 10), platform.python_version())
    for item in ("order_lab/rules.py", ".vscode/launch.json", "demo.py", "tests/test_rules.py"):
        check(item, (folder / item).is_file())

    if level != "demo":
        check("Linux x86_64", platform.system() == "Linux" and platform.machine() == "x86_64")
        check("Workshop environment", os.environ.get("ORDER_LAB_HOME") == str(folder), "source ./env.sh")
        check("Path without whitespace", not any(c.isspace() for c in str(folder)))
        for exe in ("git", "curl", "npm", "python3.14", "gcc", "g++", "make", "pkg-config", "tar",
                    "gzip", "find", "realpath", "sha256sum", "nproc", "ldd", "ss"):
            path = shutil.which(exe)
            check(exe, bool(path), path or "missing in this shell")
        check("Python 3.14", output("python3.14", "--version").startswith("Python 3.14."))

    if level not in ("demo", "preflight"):
        for exe in ("node", "yarn"):
            path = shutil.which(exe)
            check(f"{exe} from project prefix", is_inside(path, node_prefix), path or "not found")
        for exe in ("uv", "bench", "honcho"):
            path = shutil.which(exe)
            check(f"{exe} from project prefix", is_inside(path, tool_prefix), path or "not found")

        check("Node v24", output("node", "--version").startswith("v24."))
        check("Yarn 1.22", output("yarn", "--version").startswith("1.22."))
        check("Bench CLI works", bool(output("bench", "--version")))
        pip = output(str(tool_prefix / "bin/python"), "-m", "pip", "--version")
        match = re.match(r"pip (\d+)\.(\d+)", pip)
        check("Tools pip >= 25.3", bool(match and tuple(map(int, match.groups())) >= (25, 3)), pip)

    if level in ("host", "data", "bench", "app"):
        for exe in ("mariadb", "mariadb-dump", "mariadbd", "mariadb-install-db", "redis-server", "redis-cli"):
            path = shutil.which(exe)
            check(f"{exe} from project prefix", is_inside(path, service_prefix), path or "not found")
        check("MariaDB development headers",
              (service_prefix / "include/mariadb/mysql.h").is_file())
        library_candidates = (
            service_prefix / "lib/libmariadb.so",
            service_prefix / "lib64/libmariadb.so",
            service_prefix / "lib/x86_64-linux-gnu/libmariadb.so",
        )
        check("MariaDB Connector/C library", any(p.is_file() for p in library_candidates))
        pkg_version = output("pkg-config", "--modversion", "mariadb") or output("pkg-config", "--modversion", "mysqlclient")
        check("Local mysqlclient build flags", sdk_flags_ok(service_prefix, os.environ),
              "source ./env.sh after extraction")
        print(" INFO pkg-config MariaDB:", pkg_version or "optional with explicit flags")
        for exe in ("mariadbd", "mariadb", "redis-server"):
            path = shutil.which(exe)
            if is_inside(path, service_prefix) and shutil.which("ldd"):
                try:
                    result = subprocess.run(["ldd", path], capture_output=True, text=True, timeout=12)
                    valid = result.returncode == 0 and "not found" not in result.stdout
                except (OSError, subprocess.TimeoutExpired):
                    valid = False
                check(f"{exe} shared libraries", valid)
    if level in ("data", "bench", "app"):
        for port in (13306, 16379, 16380):
            try:
                with socket.create_connection(("127.0.0.1", port), 2) as client:
                    if port == 13306:
                        valid = client.recv(5, socket.MSG_WAITALL)[3:] == b"\x00\x0a"
                    else:
                        client.sendall(b"*1\r\n$4\r\nPING\r\n")
                        valid = client.recv(7, socket.MSG_WAITALL) == b"+PONG\r\n"
            except OSError:
                valid = False
            check("loopback service", valid, port)

    if level in ("bench", "app"):
        check("Bench Python 3.14", output(str(bench / "env/bin/python"), "--version").startswith("Python 3.14."))
        for item in ("apps/frappe", "apps/erpnext", f"sites/{site}/site_config.json", "Procfile.debug", "Procfile.lab"):
            check(item, (bench / item).exists())
        try:
            conf = json.loads((bench / "sites/common_site_config.json").read_text())
        except (OSError, ValueError):
            conf = {}
        expected = {
            "socketio_port": 19000,
            "redis_socketio": "redis://127.0.0.1:16380",
            "db_host": "127.0.0.1",
            "db_port": 13306,
            "redis_cache": "redis://127.0.0.1:16379",
            "redis_queue": "redis://127.0.0.1:16380",
        }
        for key, value in expected.items():
            check(key, str(conf.get(key)) == str(value))

    if level == "app":
        check("Order Lab controller",
              (bench / "apps/order_lab/order_lab/order_lab/doctype/order_follow_up/order_follow_up.py").is_file())
        check("Bench debug profiles", (bench / ".vscode/launch.json").is_file())
        reply = output("curl", "--noproxy", "*", "-fsS", "--resolve",
                       f"{site}:{web_port}:127.0.0.1", f"http://{site}:{web_port}/api/method/ping")
        try:
            pong = json.loads(reply) == {"message": "pong"}
        except ValueError:
            pong = False
        check("HTTP ping", pong, site)

    print("Checks requiring attention:", len(issues))
    return int(bool(issues))


if __name__ == "__main__":
    sys.exit(main())

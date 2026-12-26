"""Run inside a fresh native Bench. Writes only lab-specific Procfiles and shared settings."""
import json
from pathlib import Path
import re
import sys
from paths import local

local(Path.cwd())
for name in ('apps/frappe', 'sites/common_site_config.json', 'Procfile',
             'Procfile.lab', 'Procfile.debug', 'sites/common_site_config.lab.tmp', 'sites/common_site_config.before-lab'):
    local(name)

if not (Path("apps/frappe").is_dir() and Path("sites").is_dir() and Path("Procfile").is_file()):
    sys.exit("Start from the new frappe-bench directory.")
settings = Path("sites/common_site_config.json")
original = settings.read_bytes()
data = json.loads(original)
changes = dict(socketio_port=19000, db_host="127.0.0.1", db_port=13306,
               redis_cache="redis://127.0.0.1:16379",
               redis_queue="redis://127.0.0.1:16380",
               redis_socketio="redis://127.0.0.1:16380")
lines = Path("Procfile").read_text().splitlines()
base = [s for s in lines if not re.match(r"^\s*redis[\w-]*\s*:", s)]
# Vite compares canonical page paths. The short Flow socket alias breaks imports.
base = [re.sub(r"^(\s*watch\s*:\s*)", r"\1env -u FRAPPE_BENCH_ROOT ", s) for s in base]
debug = [s for s in base if not re.match(r"^\s*web\s*:", s)]
if len(base)-len(debug) != 1:
    sys.exit("Expected a single web process. Review Procfile manually.")
if not re.search(r"(?m)^\s*worker[\w-]*\s*:", "\n".join(base)):
    sys.exit("Worker entry not found. Check Procfile.")
files = {Path("Procfile.lab"):base, Path("Procfile.debug"):debug}
if settings.with_suffix(".lab.tmp").exists() or any(p.exists() for p in files) or Path("sites/common_site_config.before-lab").exists():
    sys.exit("Previous lab config found; no files changed.")
print(json.dumps(changes,indent=2))
print("Processes:", [x.split(':')[0] for x in base if ':' in x])
if not sys.argv[1:]:
    print("Preview only. Verify before using --apply.")
    sys.exit(0)
if sys.argv[1:] != ["--apply"]:
    sys.exit("Unknown arguments. Use --apply or nothing. No files changed.")
if any(p.is_file() for p in Path("sites").glob("*/site_config.json")):
    sys.exit("Expected a fresh bench with no sites. Stopping.")
data.update(changes)
import os
os.umask(0o077)
Path("sites/common_site_config.before-lab").write_bytes(original)
for p, items in files.items():
    p.write_text("\n".join(items)+"\n")
temp = settings.with_suffix(".lab.tmp")
with temp.open("x") as out:
    json.dump(data,out,indent=2)
temp.replace(settings)
print("Created Procfile.lab, Procfile.debug and shared settings.")

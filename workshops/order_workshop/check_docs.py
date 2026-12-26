#!/usr/bin/env python3
"""Validate the English Markdown course and its embedded examples without executing them."""
from collections import Counter
from pathlib import Path
from urllib.parse import unquote
import os
import json
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
GUIDE = ROOT / "guide"
CHAPTER_DOCS = [
    "01-foundations.md",
    "02-local-environment.md",
    "03-erpnext-workflows.md",
    "04-app-development.md",
    "05-api-and-testing.md",
    "06-iteration-and-flow.md",
    "07-delivery-and-troubleshooting.md",
]
EXPECTED_EXAMPLES = {f"code{i}" for i in range(1, 96)}
SOURCE_EXAMPLES = {
    "code32": ROOT / "install.py",
    "code38": ROOT / "order_lab/order_lab/doctype/order_follow_up/order_follow_up.py",
    "code39": ROOT / "order_lab/rules.py",
    "code40": ROOT / "order_lab/api.py",
    "code76": ROOT / "extra/flow.py",
}
ARABIC_RANGES = (
    (0x0600, 0x06FF),
    (0x0750, 0x077F),
    (0x08A0, 0x08FF),
    (0xFB50, 0xFDFF),
    (0xFE70, 0xFEFF),
)


EXCLUDED_DIRS = {".git", ".lab", ".venv", "__pycache__", "frappe-bench", "node_modules", ".pytest_cache", ".mypy_cache"}


def iter_repo_files(suffixes):
    repo_root = REPO.resolve()
    for directory, names, filenames in os.walk(REPO):
        names[:] = [
            name for name in names
            if name not in EXCLUDED_DIRS and not (Path(directory) / name).is_symlink()
        ]
        for filename in filenames:
            path = Path(directory) / filename
            if path.is_symlink() or path.suffix.lower() not in suffixes:
                continue
            if not path.resolve().is_relative_to(repo_root):
                continue
            yield path


def fail(message):
    raise SystemExit(message)


def is_arabic_script(text):
    return any(any(start <= ord(char) <= end for start, end in ARABIC_RANGES) for char in text)


def slugify(heading):
    heading = re.sub(r"[`*_~]", "", heading.strip().lower())
    heading = re.sub(r"[^\w\- ]", "", heading, flags=re.UNICODE)
    heading = re.sub(r"\s+", "-", heading)
    return re.sub(r"-+", "-", heading).strip("-")


def check_markdown_links(paths):
    checked = 0
    for source in paths:
        content = source.read_text(encoding="utf-8")
        headings = {
            slugify(match.group(1))
            for match in re.finditer(r"^#{1,6}\s+(.+?)\s*#*\s*$", content, re.M)
        }
        headings.update(re.findall(r'<(?:a|[^>]+)\s+id=["\']([^"\']+)', content))
        for match in re.finditer(r"(?<!!)\[[^\]]*\]\(([^)]+)\)", content):
            target = match.group(1).strip().split()[0].strip("<>")
            if not target or target.startswith(("https://", "http://", "mailto:", "tel:")):
                continue
            path_text, separator, fragment = target.partition("#")
            path_text = unquote(path_text)
            destination = (source.parent / path_text).resolve() if path_text else source.resolve()
            if not destination.is_relative_to(REPO.resolve()):
                fail(f"Markdown link escapes repository root in {source.relative_to(REPO)}: {target}")
            if not destination.exists():
                fail(f"Broken Markdown link in {source.relative_to(REPO)}: {target}")
            if separator and fragment:
                if not destination.is_file() or destination.suffix.lower() not in {".md", ".txt"}:
                    fail(f"Anchor target is not a Markdown/text file in {source.relative_to(REPO)}: {target}")
                dest_text = destination.read_text(encoding="utf-8")
                dest_headings = {
                    slugify(item.group(1))
                    for item in re.finditer(r"^#{1,6}\s+(.+?)\s*#*\s*$", dest_text, re.M)
                }
                dest_headings.update(re.findall(r'<(?:a|[^>]+)\s+id=["\']([^"\']+)', dest_text))
                if fragment not in dest_headings:
                    fail(f"Broken Markdown anchor in {source.relative_to(REPO)}: {target}")
            checked += 1
    return checked


def check_examples():
    examples = {}
    chapter_numbers = []
    for filename in CHAPTER_DOCS:
        path = GUIDE / filename
        if not path.is_file():
            fail(f"Missing guide document: {path.relative_to(REPO)}")
        content = path.read_text(encoding="utf-8")
        chapter_numbers.extend(
            int(item.group(1))
            for item in re.finditer(r"^## Chapter (\d{2})\s+[—-]", content, re.M)
        )
        markers = list(re.finditer(r"<!-- example: (code\d+)(?:; source: ([^ ]+))? -->", content))
        for index, marker in enumerate(markers):
            key, source_name = marker.groups()
            if key in examples:
                fail(f"Duplicate Markdown example: {key}")
            end = markers[index + 1].start() if index + 1 < len(markers) else len(content)
            tail = content[marker.end():end]
            fence = re.search(r"```([a-z0-9_-]+)\n(.*?)\n```", tail, re.S)
            if not fence:
                fail(f"Example {key} has no fenced code block in {filename}")
            language, code = fence.groups()
            examples[key] = (language, code, path, source_name)

            try:
                if language in {"bash", "sh"}:
                    subprocess.run(
                        ["bash", "--noprofile", "--norc", "-n"],
                        input=code,
                        text=True,
                        check=True,
                        capture_output=True,
                    )
                elif language == "python":
                    compile(code, key, "exec")
                elif language in {"javascript", "js", "cjs"}:
                    with tempfile.NamedTemporaryFile("w", suffix=".cjs", encoding="utf-8") as handle:
                        handle.write(code)
                        handle.flush()
                        subprocess.run(
                            ["node", "--check", handle.name],
                            check=True,
                            capture_output=True,
                            text=True,
                        )
                elif language == "json":
                    json.loads(code)
                elif language != "text":
                    fail(f"Unsupported example language {language!r} in {key}")
            except (SyntaxError, json.JSONDecodeError, subprocess.CalledProcessError) as error:
                fail(f"Invalid {language} example {key} in {filename}: {error}")

            if key in SOURCE_EXAMPLES:
                expected_source = SOURCE_EXAMPLES[key]
                if source_name != expected_source.relative_to(ROOT).as_posix():
                    fail(f"Example {key} must declare source {expected_source.relative_to(ROOT)}")
                if code.strip() != expected_source.read_text(encoding="utf-8").strip():
                    fail(f"Example {key} differs from {expected_source.relative_to(ROOT)}")
            elif source_name:
                fail(f"Unexpected source annotation on {key}: {source_name}")

    if chapter_numbers != list(range(1, 22)):
        fail(f"Expected chapters 01–21 in order; found {chapter_numbers}")
    missing = EXPECTED_EXAMPLES - examples.keys()
    extra = examples.keys() - EXPECTED_EXAMPLES
    if missing or extra:
        fail(f"Example set mismatch; missing={sorted(missing)}, extra={sorted(extra)}")

    template = Path("templates/bench/.vscode/launch.json")
    profiles = json.loads((ROOT / template).read_text(encoding="utf-8"))["configurations"]
    expected_profiles = {
        "Order Lab | Frappe HTTP",
        "Order Lab | Site tests",
        "Order Lab | Flow tool",
    }
    if {profile["name"] for profile in profiles} != expected_profiles:
        fail("Unexpected Bench debug profiles")
    copy_command = f"cp -n ../{template.as_posix()} .vscode/launch.json"
    if copy_command not in examples["code45"][1] or copy_command not in (ROOT / "START.txt").read_text(encoding="utf-8"):
        fail("Bench template copy command differs between the guide and START.txt")

    return examples


def check_language_and_legacy_files():
    forbidden = [
        ROOT / "Order_Lab_FA.html",
        ROOT / "README.fa.md",
        REPO / "README.fa.md",
        REPO / "docs/review.fa.md",
        ROOT / "check_guide.py",
    ]
    present = [path.relative_to(REPO) for path in forbidden if path.exists()]
    if present:
        fail(f"Legacy Persian/HTML files remain: {present}")

    suffixes = {
        ".md", ".txt", ".py", ".sh", ".js", ".cjs", ".json", ".yml", ".yaml",
        ".toml", ".ini", ".conf", ".sql", ".html", ".css", ".xml", ".cfg",
    }
    checked = 0
    for path in iter_repo_files(suffixes):
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        if is_arabic_script(text):
            fail(f"Non-English Arabic-script text found in {path.relative_to(REPO)}")
        checked += 1
    return checked



def check_ci_configuration():
    workflow_path = REPO / ".github/workflows/ci.yml"
    workflow = workflow_path.read_text(encoding="utf-8")
    if "node-version: '24'" not in workflow:
        fail("CI must use Node.js 24 for the Frappe v16 toolchain")
    if "persist-credentials: false" not in workflow:
        fail("Checkout must not persist the repository token in CI")
    if not re.search(r"actions/checkout@[0-9a-f]{40}", workflow):
        fail("actions/checkout must be pinned to a full commit SHA")
    if not re.search(r"actions/setup-python@[0-9a-f]{40}", workflow):
        fail("actions/setup-python must be pinned to a full commit SHA")
    if not re.search(r"actions/setup-node@[0-9a-f]{40}", workflow):
        fail("actions/setup-node must be pinned to a full commit SHA")
    if "node-version: '22'" in workflow:
        fail("Obsolete Node.js 22 CI baseline remains")


def main():
    examples = check_examples()
    check_ci_configuration()
    text_files = check_language_and_legacy_files()
    markdown_paths = list(iter_repo_files({".md", ".txt"}))
    links = check_markdown_links(markdown_paths)
    print(
        f"Docs OK: 21 chapters, {len(examples)} examples, "
        f"{len(CHAPTER_DOCS)} guide documents, {links} links, {text_files} English-only text files."
    )


if __name__ == "__main__":
    main()

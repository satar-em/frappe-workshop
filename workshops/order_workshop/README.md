# Order Workshop

An independent, hands-on Frappe/ERPNext workshop built around Sales Order follow-ups.

**Status:** active development / starter overlay; not a standalone installable Frappe app yet.

## Start here

- [START.txt](START.txt): installation and daily workflow (read first).
- [English learning guide](guide/README.md): complete 21-chapter course, split into seven Markdown documents.
- [ACCEPTANCE.md](ACCEPTANCE.md) and [LOCAL_ONLY_REPORT.md](LOCAL_ONLY_REPORT.md): preserved historical reports, not new live test results.

```bash
# Run from this directory; no Bench needed for these checks.
python3 demo.py
python3 -m unittest discover -s tests -v
python3 check_docs.py
node tests/forms.cjs
node extra/check_summary.cjs
```

The standalone checks require Python 3.10+, Bash and Node.js. The full native installation targets Arch Linux x86_64 with Frappe/ERPNext v16 and the toolchain described in START.txt. Arch is a community-maintained path, not an officially supported Frappe distribution. Do not run the installer in CI or a production environment.

## Layout and naming

- `order_lab/` is the app starter overlay, copied into a Bench-generated `order_lab` app using `install.py`. It is deliberately not renamed to `order_workshop`.
- `guide/` contains the English course and all 95 code examples from the former HTML guide.
- `tests/` contains offline Python and Node checks.
- `extra/` contains optional exercises and Flow/summary examples. The unfinished `Soon` exercise is intentionally excluded from the baseline checks.
- `templates/bench/` and `.vscode/` contain editor/debugging setup.
- `env.sh`, `lab`, `native.py`, `doctor.py`, `download.sh`, `extract.sh`, `configure.py`, `install.py` and other scripts support the local workflow.

The original source paths are retained so imports, local-path guards and VS Code profiles remain consistent. Open this directory itself as the VS Code workspace. Runtime files stay local and ignored by Git.

# Verification

The current review and test scope are documented in [the engineering review](review.md). Counts below describe the revised English documentation and offline test suite as of 2026-12-26.

Run `python3 scripts/check.py` from the repository root. The checker validates Python and Bash syntax, the 38-test standalone suite, the 95 Markdown examples, source-example consistency, internal documentation links, English-only text in project documentation and Node mock UI behavior.

The optional incomplete `Soon` exercise, external gateway, archive downloads, MariaDB/Redis startup, full Bench installation, real ERPNext site integration, browser session and hosted GitHub Actions execution are outside the local offline test scope.

## Local verification on 2026-12-26

| Check | Result |
| --- | --- |
| Host environment | Debian-based container, Python 3.13.5, Node.js 22.16.0, Bash 5.2 |
| Python syntax | 27 project source files compile |
| Shell syntax | All five workshop shell entry points pass `bash -n` |
| Demo doctor | No issues reported |
| Standalone demo | Runs and prints the expected rule outcomes and date buckets |
| Python unit suite | 38 tests pass |
| English guide | 21 chapters, 95 examples, unique example IDs and required source snippets checked |
| Example syntax | Bash, Python, JavaScript and JSON examples parsed without executing them |
| Markdown links | Relative file and anchor references checked |
| English-only scan | No Persian/Arabic-script characters in tracked text files |
| JavaScript form mock | Passes under local Node.js 22 |
| JavaScript summary mock | Passes under local Node.js 22 |
| Native installer | Not run; no Arch host, service archives or native service environment available |
| Frappe integration | Not run; no Python 3.14 Bench, MariaDB or Redis services available |
| Site tests | Not run; `test-order.localhost` requires a real disposable Bench site |
| Flow / external gateway | Not run; optional provider and Flow runtime are not available |
| CI | Workflow updated to Node.js 24; hosted GitHub Actions was not executed here |

The local environment uses Node.js 22, which is sufficient to run the current mock tests but is below the Frappe v16 requirement. CI now uses Node.js 24. The local Python interpreter is 3.13.5, which is below the Frappe v16 requirement of Python 3.14. No claim is made that the full Frappe/ERPNext environment or the Arch service installer was validated in this container.

## Historical reports

`workshops/order_workshop/ACCEPTANCE.md` and `LOCAL_ONLY_REPORT.md` contain older environment-specific test evidence. Their historical results are not re-labelled as current verification. Re-run the full checklist on the target Arch x86_64 host before relying on the pinned MariaDB and Redis downloads or the complete Bench workflow.

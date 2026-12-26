# Contributing

This repository welcomes focused, reproducible improvements. Discuss substantial changes in an issue before beginning work.

1. Start from `main` and create a descriptive branch, such as `feat/order-follow-up` or `fix/guide-links`.
2. Keep changes in the relevant project directory. Avoid coupling independent projects without a documented reason.
3. Add or update tests and documentation. Run `python3 scripts/check.py` before opening a pull request.
4. When changing a starter file used in the Order Workshop guide, update the corresponding Markdown example as well. The guide checker enforces source consistency for selected complete-file examples. Keep the intentionally incomplete optional exercise red until the learner implements it.
5. Open a pull request with a summary, test results, limitations and relevant issue links. Never attach real ERP data, passwords or private site configuration.

Use clear names and small changes; follow the existing project's formatting. New installable Frappe apps should start with `bench new-app`, not an invented package layout. Record non-obvious architectural choices under `docs/decisions/`.

Please follow the [code of conduct](CODE_OF_CONDUCT.md) and [security policy](SECURITY.md). Licensing terms must be resolved before soliciting external code contributions.

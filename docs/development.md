# Development guide

## Offline development

On Linux with Bash, Python 3.10+ and Node.js, run from the repository root:

```bash
python3 scripts/check.py
```

This checks Python syntax, shell syntax, the standalone unit suite, all 95 documented examples, internal Markdown links and Node mock UI behavior. It does not install dependencies, start services, contact a gateway or run live site tests. The optional `Soon` exercise is intentionally excluded from the baseline.

## Local Frappe development

Follow [Order Workshop START.txt](../workshops/order_workshop/START.txt) for native services and the Frappe/ERPNext v16 Bench. Work from the workshop directory, not the repository root, when sourcing `env.sh`. Use a dedicated shell: the script intentionally changes HOME and cache locations for that shell.

The native service recipe targets Arch Linux x86_64. Frappe's official installation documentation lists macOS and Debian/Ubuntu as supported distributions; prefer Debian 13+ or Ubuntu 24.04+ for a supported Linux installation. Treat the Arch path as a community-maintained development environment, not as a production recommendation.

Use a dedicated test site and synthetic data. Do not apply this workshop to production. If an existing local installation has data, keep it in place until you have verified backups and a separate migration plan; the scaffold only migrates source files.

## Adding a workshop or component

1. Choose an existing category and a descriptive folder name (snake_case for Frappe/Python identifiers).
2. Include a local README with scope, prerequisites, run instructions, compatibility, status and limitations.
3. Keep dependencies and test commands project-local. Add offline validation to `scripts/check.py` and the catalog in the root README.
4. For Frappe apps, use the official `bench new-app` scaffold, retaining the generated metadata, package, hooks, modules and migration files. Test installation in an isolated Bench and document how the repository source is connected to it.
5. Review security, licensing and whether the component should eventually have its own repository. Do not assume the umbrella is itself installable with `bench get-app`.

## Coding and CI

Follow the existing project's style, add focused tests and use clear commit messages. Formatters and linters can be introduced per project once a baseline is agreed; avoid blanket reformatting of imported source. GitHub Actions runs offline checks on pushes and pull requests with Python 3.10, 3.13 and 3.14 plus Node.js 24. Live Frappe CI should be added separately once native/site installation is validated.

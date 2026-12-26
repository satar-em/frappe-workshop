# Order Workshop — English Learning Guide

This guide replaces the former single-page Persian HTML course. It is split into seven focused Markdown documents so that the material is readable in GitHub, editors, code review and offline documentation tools.

## What you will build

You will create an `order_lab` Frappe app that adds personal follow-ups to Sales Orders. The workshop covers:

- Python business rules and debugging without Frappe;
- a local Arch Linux development environment;
- MariaDB, Redis, Bench, Frappe and ERPNext;
- DocTypes, permissions, client scripts and a read-only API;
- unit, browser-mock and site integration tests;
- a personal summary button and an optional Frappe Flow tool;
- backup, restore, handover and troubleshooting.

The workshop is a development exercise, not a production deployment recipe.

## Choose a path

| Goal | Chapters | Completion evidence |
| --- | --- | --- |
| Learn Python debugging only | 1–2 | Breakpoints show delivery values of 40 and 100; offline tests pass. |
| Build the complete workshop | 1–17, then 20–21 | Follow-up DocType, Sales Order buttons, API, tests and a verified restore. |
| Continue from an existing v16 Bench | 1–2, compatibility review in 3, then 6 onward | The app is installed on the intended site and the installed source is understood. |
| Add an AI assistant | 18–19 after 17 | Flow returns the same read-only queue as the authenticated API. |
| Work independently after the core build | 20–21 | Version inventory, test evidence, backup and rollback plan. |

A suggested six-week pace is: week 1 through site login; week 2 through ERPNext sales and stock; week 3 through the API; week 4 through tests and code changes; week 5 through backup and restore; week 6 through optional Flow evaluation.

## Chapter map

| Chapters | Document | Topics |
| --- | --- | --- |
| 1–3 | [01 — Foundations](01-foundations.md) | Project layout, Python debugging, Arch tools |
| 4–6 | [02 — Local environment](02-local-environment.md) | MariaDB, Redis, Bench, daily operation |
| 7–8 | [03 — ERPNext workflows](03-erpnext-workflows.md) | Buying, selling, stock, DocTypes and permissions |
| 9–10 | [04 — App development](04-app-development.md) | Create the app, wire the form, validate and read data |
| 11–14 | [05 — API and testing](05-api-and-testing.md) | Two-user access, API verification, debugging, site tests |
| 15–19 | [06 — Iteration and Flow](06-iteration-and-flow.md) | Soon priority, summary UI, restore, optional AI integration |
| 20–21 | [07 — Delivery and troubleshooting](07-delivery-and-troubleshooting.md) | Handover, release hygiene and diagnostics |

## Supported and tested environments

The live recipe in this repository targets **Arch Linux x86_64 with Bash**. This is a community-maintained workshop path, not an officially supported Frappe installation platform. Frappe's installation documentation officially lists macOS and Debian/Ubuntu; it recommends Debian 13+ or Ubuntu 24.04+ for Linux. If you need the least-surprising supported route, use one of those distributions or the official Frappe Docker setup rather than treating the Arch scripts as universal.

The current Frappe v16 installation baseline is:

| Component | v16 baseline | Workshop pin / policy |
| --- | --- | --- |
| Python | 3.14+ | Python 3.14 for Bench; standalone demo supports Python 3.10+ |
| Node.js | 24+ | Node 24 |
| MariaDB | 11.8 | MariaDB 11.8.10 local binary archive |
| Redis / Valkey | 6+ | Redis 7.4.12 local source build |
| Yarn | 1.22+ | Yarn 1.22.22 |
| pip | 25.3+ | pip 25.3 or newer in the tools environment |

The Frappe and ERPNext `version-16` branches move over time. Record full commit IDs and exact tool versions for every integration run. A branch name alone is not a reproducible version lock.

## Safety and scope

- Use fictional data and a disposable site. Never run the setup, migration, restore or destructive examples against production.
- Keep `.lab.env`, `.lab/`, `site_config.json`, encryption keys, API credentials and raw logs private.
- The local database and Redis services bind to loopback and are intended for a trusted development machine only.
- The optional Flow section is experimental. Frappe documents Flow as beta; test with synthetic data and a narrowly scoped user.
- A successful offline check does not prove that Bench installation, real permissions, browser behavior, backup recovery or production security are correct.

## Run the offline checks

From the repository root:

```bash
python3 scripts/check.py
```

From this workshop directory, the same checks can be run individually:

```bash
python3 doctor.py demo
python3 demo.py
python3 -m unittest discover -s tests -v
python3 check_docs.py
node tests/forms.cjs
node extra/check_summary.cjs
```

The optional `Soon` exercise is intentionally red until you implement the behavior in chapter 15. Do not change the expected failure merely to make the baseline suite green.

## Upstream references

The version-sensitive recommendations in this guide were checked against the following sources on 2026-12-26:

- [Frappe installation requirements](https://docs.frappe.io/framework/user/en/installation)
- [Frappe v16 migration notes](https://github.com/frappe/frappe/wiki/Migrating-to-version-16)
- [Frappe Database API](https://docs.frappe.io/framework/user/en/api/database)
- [Frappe REST API](https://docs.frappe.io/framework/user/en/api/rest)
- [Frappe Flow introduction](https://docs.frappe.io/framework/flow/introduction)
- [Extending Flow](https://docs.frappe.io/framework/flow/extending-flow)
- [Flow permissions](https://docs.frappe.io/framework/flow/permissions)
- [Flow Server](https://docs.frappe.io/framework/flow/flow-server)
- [MariaDB 11.8 maintenance releases](https://mariadb.org/mariadb-server-12-3-11-8-11-4-and-10-11-q4-2026-maintenance-releases/)
- [Redis source archive hashes](https://github.com/redis/redis-hashes)
- [GitHub Actions dependency locking](https://docs.github.com/en/actions/concepts/security/workflow-dependency-lockfiles)

For project-level engineering findings and verification limits, see [the engineering review](../../../docs/review.md).

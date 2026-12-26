# Frappe Workshop

**Explore ideas. Build useful software. Extend the Frappe ecosystem.**

A development workshop for exploring and extending the Frappe and ERPNext ecosystem through experiments, custom applications, tools, plugins, integrations and practical solutions.

[Getting started](#getting-started) · [Projects](#projects) · [Architecture](docs/architecture.md) · [Contributing](CONTRIBUTING.md)

## About

Frappe Workshop is a collection of independent, hands-on development projects. It is not a Frappe app, a Bench distribution or a production deployment. Projects can grow from prototypes into independently released applications without changing the identity of the repository.

## Projects

| Project | Type | Status | Description |
| --- | --- | --- | --- |
| [Order Workshop](workshops/order_workshop/) | Workshop | Active development | Sales Order follow-ups, business rules, DocTypes, client scripts, REST API, testing and local Bench setup. |

## Getting started

For the offline starter checks, use Linux, Bash, Python 3.10+ and Node.js. No ERPNext installation, database or network access is needed for these checks. CI uses Node.js 24 to match the Frappe v16 toolchain.

```bash
# From the repository root
python3 scripts/check.py
```

To work directly on the first workshop:

```bash
cd workshops/order_workshop
python3 demo.py
python3 -m unittest discover -s tests -v
python3 check_docs.py
```

Read [START.txt](workshops/order_workshop/START.txt) before creating local services or a Bench. The complete [English learning guide](workshops/order_workshop/guide/README.md) is split into seven Markdown documents and 21 chapters. The live native recipe targets Arch Linux x86_64, which is a community-maintained workshop path rather than an officially supported Frappe distribution. Frappe officially lists macOS and Debian/Ubuntu; see the [installation requirements](https://docs.frappe.io/framework/user/en/installation).

The live Bench target is Frappe/ERPNext v16. Its current baseline is Python 3.14+, Node.js 24+, MariaDB 11.8, Redis/Valkey 6+, Yarn 1.22+ and pip 25.3+. The standalone exercises intentionally support Python 3.10+.

## Repository layout

| Directory | Purpose |
| --- | --- |
| [`workshops/`](workshops/) | Self-contained experiments, tutorials and prototypes |
| [`apps/`](apps/) | Standalone Frappe applications, when ready |
| [`plugins/`](plugins/) | Focused extensions and add-ons |
| [`integrations/`](integrations/) | External service adapters and connectors |
| [`tools/`](tools/) | Reusable developer utilities |
| [`environments/`](environments/) | Shared, reproducible environment recipes |
| [`docs/`](docs/) | Repository-level architecture, development and decisions |
| [`scripts/`](scripts/) | Repository maintenance and offline checks |
| [`.github/`](.github/) | CI and contribution workflows |

Each category other than `workshops/` is reserved for future work; a directory README does not imply an implemented application or tool.

## Development

- [Development guide](docs/development.md)
- [Verification and limitations](docs/verification.md)
- [Engineering review](docs/review.md)
- [Roadmap](ROADMAP.md) and [changelog](CHANGELOG.md)
- [GitHub setup](docs/github-setup.md)
- [Security policy](SECURITY.md)

## License

A repository-wide license has not been selected. See [licensing notes](docs/licensing.md) before public distribution or reuse. Third-party code and dependencies retain their own license terms.

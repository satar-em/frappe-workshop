# Engineering review and update report

**Review date:** 2026-12-26  
**Repository:** `frappe-workshop`  
**Input snapshot:** `c15caccb64fff8aeb373f7612d0eb756aa6636d5` (2026-12-26)  
**Scope:** source audit, Frappe v16 compatibility, local setup, documentation conversion, offline tests and current upstream guidance.

## Executive summary

The repository is a useful development workshop, but it should not be described as a production deployment or an officially supported Arch installation. The GitHub origin page was not publicly accessible during this review, so the audit is based on the supplied commit and publicly available upstream Frappe/tooling sources; no newer private-origin commits are assumed. The most visible documentation issue was the single large Persian HTML course. It has been replaced by seven English Markdown documents covering all 21 chapters and preserving all 95 original code examples. The embedded Persian agent prompt and issue-report template were translated as well.

The most important compatibility mismatch was the CI Node.js 22 setting. Frappe's current v16 installation requirements call for Node.js 24 and Python 3.14, with MariaDB 11.8, Redis/Valkey 6+, Yarn 1.22+ and pip 25.3+. CI now uses Node.js 24. The standalone exercises still intentionally support Python 3.10+, which is not the same thing as the live Frappe v16 runtime requirement.

The application logic is reasonably conservative: the UI hides actions that are not currently applicable, but the controller repeats the business checks on the server; the queue uses permission-aware `frappe.get_list`, filters by owner and verifies access to linked Sales Orders. The review did not find a reason to replace that basic design. The remaining issues are mostly packaging, integration verification, operational safety and long-term maintainability.

## Changes made in this update

### 1. Documentation is now English Markdown

- Removed `Order_Lab_FA.html`, `README.fa.md` and `docs/review.fa.md`.
- Added `workshops/order_workshop/guide/README.md` and seven topic documents.
- Preserved the 21-chapter sequence and all 95 code examples.
- Converted the embedded Persian Flow-agent instructions and issue-report template to English.
- Added an automated checker for chapter order, example IDs, syntax, source drift, internal links, CI pinning and Arabic-script text.
- Added regression tests that assert the queue API is explicitly GET-only, uses permission-aware queries and checks linked Sales Order read permission.
- Updated the root README, workshop README, START instructions, contributor guide, verification notes and changelog.

### 2. Frappe v16 toolchain and CI

- Changed CI from Node.js 22 to Node.js 24.
- Pinned GitHub Actions to full commit SHAs rather than mutable major-version tags.
- Set `persist-credentials: false` on checkout because the workflow only reads the repository and does not push.
- Increased the offline job timeout to 15 minutes to allow the expanded documentation checks and test suite.
- Kept the Python matrix at 3.10, 3.13 and 3.14: 3.10/3.13 validate the standalone code; 3.14 matches the current Frappe v16 baseline.

### 3. Frappe Flow guidance

- Clarified that Flow is built into Frappe from v16.60 and is still a beta/pre-release feature, not a separate app to install.
- Replaced the undocumented `bench flow-server setup` instruction with the documented `bench flow-server start` / `status` commands.
- Added explicit warnings about permission-aware tools, shared knowledge bases, triggers without interactive approval and least-privilege `Run As` users.
- Kept Flow optional and synthetic-data-only. The core workshop remains useful without a model provider.

### 4. Platform support clarity

The native service scripts target Arch Linux x86_64. Frappe's official installation documentation lists macOS and Debian/Ubuntu; Debian 13+ and Ubuntu 24.04+ are the recommended Linux paths. The guide now labels Arch as a community-maintained workshop path, not an officially supported Frappe distribution. This is a documentation correction, not a claim that the Arch scripts were tested on every current Arch image.

## Source-code review

### Follow-up validation and permissions

The main design is sound for a teaching example:

- `order_follow_up.py` loads the linked Sales Order and checks the current user's read permission before applying the business rules.
- `rules.py` contains framework-independent validation and date bucketing, which makes the core behavior easy to unit test.
- `api.py` uses `frappe.get_list` rather than `get_all`, applies an owner filter, limits candidate rows and filters linked Sales Orders by read permission.
- The client script is only a usability layer. The server controller remains authoritative if a record is created outside the form.
- The response contains only the reference, linked order, due date and bucket; it does not return follow-up notes or customer details.

### Known API contract limitation

`my_queue` fetches the first 20 open follow-up candidates for the current owner and then removes rows whose linked Sales Orders are not readable. If some of those 20 are inaccessible, the response can contain fewer than 20 rows even when later authorized candidates exist. The guide now documents this accurately. It is acceptable as a bounded workshop contract, but a production queue that promises 20 visible rows should paginate or apply the linked-order permission filter before the final limit.

### Installer and app packaging

The repository stores an app starter overlay under `workshops/order_workshop/order_lab`. `install.py` copies it into a Bench-generated app; it is not itself a complete installable app that can be installed directly with `bench get-app`. This is intentional for the workshop, but it creates two source locations after installation. The installed `apps/order_lab` tree becomes the active source and needs its own Git history/backup discipline. The guide now explains that boundary more clearly.

The overlay installer previews by default and refuses to overwrite files that differ from the starter, which is a useful safety property. It still modifies multiple files rather than committing one atomic directory swap. For future hardening, consider a transactional staging directory, a complete manifest of expected hook assignments and a rollback path if a later write fails.

### Local service downloads

`download.sh` uses HTTPS, rejects symlinked targets, downloads into a temporary `.part` file and verifies SHA-256 before moving the archive into place. Redis 7.4.12 is present in the upstream Redis hash repository. MariaDB 11.8.10 is an official maintenance release dated 2026-11-16. However, the MariaDB binary archive checksum in the project was not independently matched against the upstream signed binary checksum manifest during this review, and the native archive was not downloaded in this environment. Verify that exact binary archive and its signature/checksum on the target host before running the installer. Do not treat a successful local `sha256sum -c` as proof that the expected hash was obtained from an authentic upstream manifest.

### Production readiness

This project is not production-ready. It uses local development services and sample credentials, and the workshop intentionally includes destructive site/app management commands as disabled examples. Keep `.lab.env`, `.lab/`, site configuration, encryption keys, API secrets and raw logs private. A real deployment needs a separate review of HTTPS, authentication, authorization, secrets, backups, restore drills, workers, monitoring, outbound integrations, patch management and Flow Server operation.

The repository-wide license is still undecided. Do not distribute the project as an open-source release until the license and any third-party obligations have been reviewed.

## Current upstream and community findings

The following sources informed the compatibility notes and recommendations. They are dated/versioned references, not a promise that a moving `version-16` branch will remain unchanged.

### Official Frappe documentation and release notes

- [Installation requirements](https://docs.frappe.io/framework/user/en/installation) — current v16 toolchain requirements and supported installation paths.
- [Migrating to version 16](https://github.com/frappe/frappe/wiki/Migrating-to-version-16) — breaking changes and migration cautions.
- [Database API](https://docs.frappe.io/framework/user/en/api/database) — `get_list` applies permissions; use the ORM/Query Builder deliberately.
- [REST API](https://docs.frappe.io/framework/user/en/api/rest) — standard method/resource endpoints and request methods.
- [Frappe security advisory GHSA-cgwf-xgph-hxgm](https://github.com/frappe/frappe/security/advisories/GHSA-cgwf-xgph-hxgm) — a 2026 workflow-approval issue; the advisory says the issue has been patched and recommends updating Frappe. For custom methods, explicitly allow GET only for reads and POST for mutations.
- [Flow introduction](https://docs.frappe.io/framework/flow/introduction), [Extending Flow](https://docs.frappe.io/framework/flow/extending-flow), [Flow permissions](https://docs.frappe.io/framework/flow/permissions) and [Flow Server](https://docs.frappe.io/framework/flow/flow-server).
- [MariaDB 11.8 maintenance release announcement](https://mariadb.org/mariadb-server-12-3-11-8-11-4-and-10-11-q4-2026-maintenance-releases/) and [official MariaDB 11.8.10 release metadata](https://downloads.mariadb.org/rest-api/mariadb/11.8/).
- [Redis source hashes](https://github.com/redis/redis-hashes).

### Maintainer and user feedback

- In the [Frappe v16.50 announcement and discussion](https://discuss.frappe.io/t/officially-announcing-v16-50-for-frappe-framework-erpnext-and-frappe-hr/165098), maintainers said user feedback made UI/UX the clearest area to improve and described the release as a polish update. A developer asked for documented, pluggable UI extension points. In a separate [Frappeverse compatibility discussion](https://discuss.frappe.io/t/frappeverse-2026-has-left-me-confused/164673), a maintainer warned that changes to CSS classes/selectors can break custom apps and that internal DOM manipulation increases upgrade risk. This supports the workshop's use of standard DocType client scripts and server hooks instead of internal UI overrides.
- The [v16.60 announcement](https://discuss.frappe.io/t/announcing-v16-60-for-frappe-framework-erpnext-and-frappe-hr/165819) introduced Flow as a pre-release and described it as an AI harness built into Framework. Community questions also covered local setups and custom providers; the maintainers clarified that Flow runs on the server and supports external providers such as OpenRouter. This is why the Flow section remains optional and synthetic-data-only.
- In the [Frappeverse 2026 compatibility discussion](https://discuss.frappe.io/t/frappeverse-2026-has-left-me-confused/164673), users raised concerns about release cadence, LTS support and custom-app upgrade costs. Maintainers emphasized that Framework and ERPNext major versions are designed to work together, and that relying on internal functions or direct DOM manipulation increases breakage risk. The guide therefore recommends matching major versions, recording exact commit IDs and testing upgrades in a separate Bench.
- A community discussion on [moving raw SQL to Query Builder](https://discuss.frappe.io/t/a-utility-to-port-your-apps-frappe-db-sql-to-frappe-query-builder/163269) reflects the growing importance of database portability. This workshop's queue uses the Frappe ORM rather than database-specific SQL, which is the safer direction for future portability.

### GitHub Actions security guidance

- [GitHub's workflow dependency lockfile guidance](https://docs.github.com/en/actions/concepts/security/workflow-dependency-lockfiles) recommends immutable action references.
- Current upstream releases used for this update: [checkout v7.0.1](https://github.com/actions/checkout/releases), [setup-python v7.1.0](https://github.com/actions/setup-python/releases) and [setup-node v7.2.0](https://github.com/actions/setup-node/releases). The workflow pins the verified release commit SHAs and keeps the version labels in comments.

## Verification performed

The following checks were run locally in a Debian-based container on 2026-12-26:

| Check | Result |
| --- | --- |
| Python syntax | 27 source files compiled |
| Shell syntax | All five workshop shell entry points passed `bash -n` |
| Demo and doctor | Passed |
| Standalone unit tests | 38 passed |
| Markdown guide | 21 chapters and all 95 example IDs verified |
| Example syntax | All Bash, Python, JavaScript and JSON example blocks parsed without executing them |
| Source drift | Full installer, controller, rules, API and Flow examples match their source files |
| Markdown links | Relative file links and heading anchors checked |
| Language scan | No Persian/Arabic-script characters in repository text files |
| Node form mock | Passed under Node.js 22.16.0 |
| Node summary mock | Passed under Node.js 22.16.0 |
| GitHub Actions YAML | Reviewed and updated; hosted CI not run |
| Arch native installation | Not run |
| Real Bench / ERPNext site tests | Not run |
| Flow / external provider | Not run |

The local environment has Python 3.13.5 and Node.js 22.16.0. The latter is sufficient for the existing mock tests but is below the Frappe v16 Node.js 24 requirement; CI now uses Node 24. The environment did not include Python 3.14, Bench, MariaDB or Redis. The Arch native installer, real Frappe site integration tests and Flow provider were therefore not run. These are explicit verification limits, not passing tests.

## Recommended next engineering steps

1. Run the native installer on a disposable Arch Linux x86_64 host and verify the MariaDB binary archive against the official signed checksum manifest before extraction.
2. Add a separate integration CI job on a Frappe-supported Debian/Ubuntu environment with Python 3.14, Node 24, MariaDB 11.8 and Redis/Valkey; create a disposable site and run the four site tests.
3. Decide whether the app should remain a teaching overlay or become a complete installable app with committed package metadata and an independent release/version strategy.
4. If the queue must guarantee 20 visible rows, redesign the candidate query/pagination so linked-order permission filtering occurs before the final limit, while preserving Frappe permission semantics.
5. Make the overlay installer transactional and add rollback tests.
6. Select a repository license before public distribution.
7. Keep the Flow integration optional until beta behavior, provider data handling and the organization's approval model are reviewed.

## Conclusion

The requested language and documentation migration is complete, and the offline validation suite passes. The core app logic remains intentionally small and permission-aware. The next high-value work is not a speculative rewrite of the app; it is live integration verification on the target platform, stronger packaging boundaries, a verified MariaDB binary manifest and a clear licensing decision.

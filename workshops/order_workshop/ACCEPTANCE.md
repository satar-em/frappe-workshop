# Order Lab acceptance checklist

Keep a copy inside the project for each run. Record the date, app revision,
Python, Node, Frappe and ERPNext versions, and the separate test site name.
Use fictional records. Leave out passwords, tokens, real IDs and config dumps.

| Check | Expected result | Observed |
|---|---|---|
| Demo doctor | No issues | |
| Python discovery | 49 passing tests | |
| Python debugger at line 19 | 40 then 100 | |
| Form and summary mocks | Both scripts pass | |
| Local binary install | MariaDB 11.8.10 and Redis 7.4.12; both checksums pass | |
| MariaDB SDK | Header and Connector/C library exist under .lab/services-bin | |
| Native services | MariaDB and two Redis processes answer on loopback | |
| Service persistence | Database and queue data survive a clean restart | |
| Site | Ping returns pong and login works | |
| Purchase and delivery | 7 units before manufacturing | |
| Sales invoice | Zero outstanding balance on 450 | |
| Open follow-up | Only submitted, active, partially or wholly undelivered orders | |
| Close without notes | Rejected | |
| Second user | First user's follow-up absent from personal queue | |
| Authorized API | Expected references and dates | |
| HTTP debugger | Breakpoints in my_queue and validate | |
| Dedicated site | 4 passing tests on test-order.localhost | |
| Soon exercise | Yesterday, today, next two days and day three | |
| Summary button | Chapter 16 counts of 1, 1, 2 and 1 | |
| Restore | Verify record counts and attachments on separate site, port 8001 | |
| Optional gateway | Correct model and one valid tool call | |
| Optional assistant | Matches the API and leaves documents unchanged | |

For each issue record the chapter, working directory, action, expected and
actual results, first relevant error, fix and retest. Explain any skipped checks.

## Historical local verification on 2026-12-25

The following observations are specific to the disposable Arch x86_64 test
environment. They do not certify a production deployment or a future checkout
of the moving version-16 branches.

- Python 3.14.10, Node 24.24.0, Yarn 1.22.22 and Bench 5.32.0.
- Frappe 16.68.0 (1e59ebb), ERPNext 16.64.1 (3eb2a94), MariaDB 11.8.9
  and Redis 7.4.7. The tests used local native services and project-local data.
- All 19 standalone tests and all 4 dedicated site tests passed. The latter
  used a synthetic order fixture with two Sales User accounts. The records
  were rolled back. This did not exercise stock or accounting postings.
- The form and summary mocks passed. The unmodified Soon exercise failed
  for days 1 and 2 as designed. The isolated solution passed all five dates.
- The WSGI client received 200 for ping, administrator login and the personal
  queue. Guest access and an authenticated POST to the queue returned 403.
- Flow answered its health check and the tool executed locally. Gateway checks
  used a loopback substitute. No external model or credentials were used.
- A backup restored into a separate test database matched 800 tables/views and
  870 DocTypes. The public and private test file bytes matched their archives.
  On port 8001, ping, public file download, administrator login and the
  authenticated queue returned HTTP 200 on the separate restored site.
- The guide rendered at 390 and 1440 pixels with no page-level horizontal
  overflow. The chapter checkbox survived a reload. All 84 code blocks
  were present and all internal links resolved.
- The native launcher initialized a separate MariaDB and two Redis processes
  on loopback ports. SQL login and both PING checks passed again after restart.
  A test queue value survived restart. Both shutdowns completed.
- doctor.py app --site passed on both test-order.localhost and
  restore-lab.localhost with local web servers on ports 8000 and 8001.
- A headless Brave session loaded the real login form, logged in, opened Desk
  and confirmed the authenticated user's queue response. Interactive VS Code
  debugging and the purchase-to-payment walkthrough were not run.
- A Python line trace reached line 19 with 40 then 100. The final forced asset
  build completed with the canonical Bench path. All 86 main and 15 RTL
  manifest entries resolved to files. The build emitted upstream dependency
  and bundle-size warnings.
- For faster testing, the disposable site database ran with reduced disk
  synchronization. The native launcher was separately tested with normal
  synchronization. The test did not measure crash recovery or durability.

## Revalidation required for the bundled installer

The local installer scripts now target MariaDB 11.8.10 and Redis 7.4.12.
The historical test above used MariaDB 11.8.9 and Redis 7.4.7; it does not
validate the newer downloads or a fresh build. Run download.sh, extract.sh,
test_install.sh and the checklist on the target Arch x86_64 machine before
relying on the updated service bundle.

## Review addendum — 2026-12-26

Scope remained limited to `workshops/order_workshop/`.

### Changes made in this review

- `env.sh` now verifies ownership and enforces mode `700` on the project-local runtime directories, including the native service data directory. It refuses symlinked, non-directory, or foreign-owned runtime paths.
- `lab` now refuses operational commands when invoked as root, before sourcing `env.sh`; `./lab help` remains available without creating runtime state.
- `native.py` independently validates that `.lab.env` is a user-owned regular file with mode `600` and the expected generated password format. It also secures the runtime, MariaDB, and Redis directories.
- `extract.sh` validates `JOBS` before checking or extracting the large service archives, so invalid input cannot leave a partially created install stage.
- `check_docs.py` skips symlinked repository files and rejects Markdown links that resolve outside the repository root.
- `order_lab/api.py` now uses the explicit Frappe `limit_page_length` argument for both permission-aware queries.
- Added offline tests for runtime permissions, credential-file validation, documentation path escapes, extraction preflight, and the local gateway probe.

The MariaDB installer already passed `--no-defaults` as its first option; that behavior was checked and retained. The native launcher also retains `innodb_snapshot_isolation=OFF`, matching the current `frappe_docker` MariaDB override. MariaDB tracks a READ COMMITTED regression with the setting enabled (MDEV-42557).

### Offline verification

- 49 standalone Python tests passed, run in test-module batches.
- All 29 Python files compiled successfully.
- `doctor.py demo` and `demo.py` passed.
- Both Node mock suites passed under Node.js 22.16.0.
- Bash syntax checks passed for `env.sh`, `lab`, `download.sh`, `extract.sh`, and `test_install.sh`.
- `check_docs.py` passed in an isolated repository fixture containing only this workshop folder plus placeholder parent-level files. The actual parent repository workflow and parent documentation were not inspected because they are outside the requested scope.
- The optional `extra.test_soon` exercise still has its two expected failing cases; this is intentional teaching material, not part of the baseline suite.

### Environment limits

This environment has Python 3.13.5 and Node.js 22.16.0, not the Python 3.14 and Node.js 24 versions targeted by the current Frappe v16 installation guide. It also has no Bench site, ERPNext installation, project-local MariaDB binaries, or project-local Redis binaries. Accordingly, the following remain unverified here: Frappe site integration tests, Flow registration and execution, MariaDB initialization and live queries, Redis startup, the complete native archive build, browser form behavior, and the authenticated gateway against a real provider. `doctor.py preflight`, `doctor.py tools`, `doctor.py host`, and `doctor.py app` report the corresponding missing prerequisites rather than passing them.

### Upstream version review

The current project pins were checked against upstream release information on 2026-12-26. Frappe v16.68.0 and ERPNext v16.64.1 are current release references; MariaDB 11.8.10 is the current 11.8 maintenance release; Redis 7.4.12 is the pinned 7.4 LTS line. The Redis 7.4.12 SHA-256 value in `download.sh` matches the Redis upstream hash manifest. MariaDB 11.8.10 is confirmed as the current stable GA release, but its specific archive digest was not independently confirmed from the official download metadata in this environment. The local installer still pins and checks that digest, and its corrupted-download test rejects mismatches. No speculative major-version upgrade was made.

References:

- [Frappe v16.68.0 release](https://github.com/frappe/frappe/releases/tag/v16.68.0)
- [ERPNext v16.64.1 release](https://github.com/frappe/erpnext/releases/tag/v16.64.1)
- [Frappe v16 migration guide](https://github.com/frappe/frappe/wiki/Migrating-to-version-16)
- [Frappe installation requirements](https://docs.frappe.io/framework/user/en/installation)
- [MariaDB Q4 2026 11.8.10 release announcement](https://mariadb.com/resources/blog/mariadb-community-server-q4-2026-maintenance-releases/)
- [MariaDB MDEV-42557: snapshot-isolation regression](https://jira.mariadb.org/browse/MDEV-42557)
- [Frappe Docker MariaDB override](https://github.com/frappe/frappe_docker/blob/main/overrides/compose.mariadb.yaml)
- [Redis 7.4 release notes](https://raw.githubusercontent.com/redis/redis/7.4/00-RELEASENOTES)
- [Redis upstream archive hash manifest](https://github.com/redis/redis-hashes)
- [Frappe Flow tool documentation](https://docs.frappe.io/framework/flow/extending-flow)

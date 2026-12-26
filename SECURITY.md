# Security policy

This repository contains development and learning projects, not a supported production distribution. No production support or response-time guarantee is implied.

Report suspected vulnerabilities privately using GitHub private vulnerability reporting if enabled for the repository, or a private channel provided by the maintainer. Do not disclose exploitable details, secrets or personal data in a public issue.

Use synthetic ERP data. Keep `.lab.env`, `.env`, `site_config.json`, database dumps, keys, private files, and logs out of Git. Do not expose the Order Workshop's native database or queue services publicly. Review dependencies, archive checksums and upstream licenses before installing or redistributing them. The gateway examples are optional; never run them automatically in CI.

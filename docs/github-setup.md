# GitHub setup

Create an empty repository named `frappe-workshop` under your account or organization. Start private until the license and public-content review are complete. Do not initialize GitHub's repository with a separate README or license if uploading this scaffold.

Description:

> A development workshop for exploring and extending the Frappe and ERPNext ecosystem through experiments, custom applications, tools, plugins, integrations, and practical solutions.

From the extracted `frappe-workshop/` directory:

```bash
git init -b main
git add .
git status --short
git diff --cached --stat
# Inspect staged files for credentials, data and third-party licensing first.
git commit -m "chore: initialize frappe workshop repository"
git remote add origin https://github.com/YOUR-USERNAME/frappe-workshop.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your actual account or organization. Authenticate using GitHub's supported methods; never paste an access token into a tracked file or remote URL.

After pushing, review the Actions run, enable available security features (including Dependabot alerts and private vulnerability reporting), and configure branch protection or rulesets when available. Require the offline CI check only once its first run has succeeded. Add a LICENSE after the licensing decision and configure CODEOWNERS only after real maintainers are known.

Suggested topics: `frappe`, `erpnext`, `frappe-framework`, `python`, `javascript`, `workshops`, `experiments`, `custom-apps`, `developer-tools`, `integrations`.

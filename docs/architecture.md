# Repository architecture

Frappe Workshop is an umbrella monorepo for independently maintained experiments and software, rather than a single deployable package. It has no root Python or Node dependency manifest because the root is not an application.

## Boundaries

- Repository: shared documentation, governance, CI and maintenance commands.
- Workshop: self-contained course, exercises, starter code, tests and environment instructions.
- Application: independently installable Frappe package with its own generated packaging metadata, hooks, modules, migrations, assets and tests.
- Runtime: generated Bench, sites, credentials, caches, service binaries and data; excluded from version control.

A workshop can graduate into an app once its install, migration, tests, licensing and supported versions are defined. Move reusable code only when a concrete dependency exists and document its interface.

## Order Workshop

The repository owns `workshops/order_workshop/order_lab/`, the starter overlay. The actual Frappe app is generated separately by `bench new-app order_lab` inside the local `frappe-bench/apps/` directory. `install.py` previews and applies the starter overlay; it refuses conflicting existing files. The imported HTML course, file paths and app name remain unchanged.

```text
frappe-workshop/                       # tracked repository
  workshops/order_workshop/           # tracked workshop
    order_lab/                        # tracked starter overlay
    .lab/                             # ignored runtime
    .lab.env                          # ignored private credential
    frappe-bench/                     # ignored generated Bench
      apps/order_lab/                 # generated app + installed overlay
      sites/                          # local configuration and data
  apps/                               # future independently installable sources
```

Changes made to the generated Bench are not automatically tracked. Port deliberate code changes back to the overlay or, when appropriate, promote the full generated app into `apps/` using a reviewed migration. Never commit the entire Bench. No automatic sync is provided because blindly overwriting the app can lose work.

## References

- [Frappe app creation and structure](https://docs.frappe.io/framework/user/en/tutorial/create-an-app)
- [Bench directory structure](https://docs.frappe.io/framework/user/en/basics/directory-structure)
- [Frappe Framework repository](https://github.com/frappe/frappe)
- [ERPNext repository](https://github.com/frappe/erpnext)
- [Frappe Docker repository](https://github.com/frappe/frappe_docker)
- [GitHub repository best practices](https://docs.github.com/en/repositories/creating-and-managing-repositories/best-practices-for-repositories)

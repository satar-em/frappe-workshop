# ADR 0001: Independent projects in an umbrella repository

Status: accepted for the initial scaffold.

## Context

The repository will contain learning workshops, tools, applications and extensions. The first imported workshop has a path-sensitive local installer and HTML course.

## Decision

Keep each project self-contained. Preserve the original Order Workshop under `workshops/order_workshop/` and keep the `order_lab` app identity. Reserve category directories only with short READMEs. Keep runtime data outside version control. Share governance and offline verification, but defer shared dependencies and build tooling until necessary.

## Consequences

The first workshop continues to use its existing commands and relative paths. The umbrella is not directly installable as a Frappe application. Future mature applications can be separately versioned or extracted into independent repositories; a reviewed migration is needed before changing the current overlay workflow.

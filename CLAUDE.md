# Career Assistant

Read `README.md` for the product and setup, and `docs/architecture.md` for the
design.

## Keep the docs current

The docs are part of every change. In the same change that alters behaviour,
update whichever of these it affects, including the diagrams:

| Change | Update |
|---|---|
| Feature added, finished, removed, or re-planned | README: status table and "How it works" diagram (node and its colour class) |
| Setup, commands, ports, or environment variables | README: setup and checks |
| Module, table, column, or relationship | architecture.md: system diagram and data model |
| Login, sessions, or how requests are handled | architecture.md: sequence diagrams |
| Technology or design decision | README: technology. architecture.md: decisions |

- When the user changes a requirement, update the docs even if no code changes yet.
- Describe only what exists as built. Mark everything else as planned.
- Before finishing, compare the docs with the code, and say which docs changed or
  that none needed to.

## Working agreements

- Before a new feature, show the API contract and file list and wait for approval.
- Keep steps small and reviewable. Explain important trade-offs briefly.
- Follow the conventions and run the checks in `README.md`.

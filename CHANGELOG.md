# Changelog

All notable changes to this project are documented in this file.

## [Unreleased]

### Fixed
- Auth comparison switched to constant-time `timingSafeEqual` (was a raw `===`); added an
  explicit 503 for the unconfigured-key case.
- `npm audit`: resolved all 8 findings to 0 — `hono`/`defu` (direct deps, though `hono` is
  actually unused — this Worker is a plain `fetch` handler) via `npm audit fix`; wrangler's
  dev-only toolchain via a manual `wrangler@4.120.1` + `workers-types@^5` pin.

### Added
- First test suite: `vitest`, 10 tests covering `timingSafeEqual` and all four auth states.
- `SECURITY.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `LICENSE`, `.github/` templates + CI.
- Testing section and a tech-stack correction (was listed as "Hono", is actually a plain
  `fetch`/`scheduled` handler) added to the pre-existing README.

## [1.0.0] and earlier

See git history — this file starts tracking from the current consolidation pass forward.

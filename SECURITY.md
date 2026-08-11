# Security Policy

## Supported Versions

Only the latest deployed revision of `echo-revenue-engine` receives security fixes.

## Reporting a Vulnerability

Do not open a public GitHub issue for a suspected vulnerability. Email **security@echo-ept.com**.

## Fixed This Pass

### Auth comparison timing side-channel (hardening, fixed)

`requireAuth()` used a raw `key === env.ECHO_API_KEY` comparison — a timing side-channel on the
key itself. Switched to constant-time `timingSafeEqual`, and added an explicit `503` when
`ECHO_API_KEY` is unconfigured (previously an unset key correctly denied every request via
`===`'s type mismatch against `undefined`, but with no explicit "service misconfigured" signal).

**Note on scope:** unlike two other repos consolidated in this same campaign, this repo does
**not** have a fail-open or exempt-all-reads bug. `requireAuth()` is checked exactly once, in a
single linear dispatch chain, positioned before every sensitive route; only `/`, `/health`, and
`/catalog` (a public product-listing/status endpoint, analogous to `/plans` in this campaign's
other repos) precede that checkpoint and are genuinely meant to be public.

## Already Solid (reviewed, not changed)

- Every D1 query (including three multi-line template-literal `prepare()` calls) uses `?`
  placeholders exclusively — no string-interpolated values in any SQL, anywhere in the repo.
- `gumroad.ts` / `shopify.ts`: API tokens are sent only to their respective hardcoded API hosts
  (no SSRF surface — no user-controlled URL is ever fetched), and are never logged.
- `body_html`/description construction in the Shopify/Gumroad listers only uses fields from the
  internal fixed `PRODUCT_CATALOG` array, never attacker-supplied request-body content — the
  `/generate` endpoint only accepts a `product_id` to select a catalog entry, not arbitrary
  title/description overrides, so there is no stored-XSS-via-request-body path.
- No `eval`, `new Function`, or shell-execution anywhere in the codebase.
- No webhook endpoints (no Gumroad/Shopify webhook receiver exists in this repo — sales data is
  pulled via `getGumroadSales()`/`getShopifySales()`, not pushed).

## Design Notes

- Single shared `ECHO_API_KEY` gates all mutating/data-listing routes — this is an internal
  autonomous pipeline, not a multi-tenant product.
- `/debug/*` routes are gated behind the same auth as everything else; one of them
  (`/debug/engine`) echoes the first 10 characters of the caller's own configured API key back
  — low risk since reaching that route already requires possessing the full correct key.

# Contributing

## Setup

```bash
git clone https://github.com/echoomegaprime/echo-revenue-engine.git
cd echo-revenue-engine
npm install
```

## Development loop

```bash
npm run typecheck                       # tsc --noEmit
npm test                                # vitest run
npx wrangler deploy --dry-run           # verify bindings without deploying
npm run dev                             # local dev server (wrangler dev)
```

## Adding a product

Add an entry to `PRODUCT_CATALOG` in `src/product-catalog.ts`. Never accept product
title/description/pricing overrides from an HTTP request body — the pipeline is designed so
every listing's content comes from the fixed catalog, not attacker-reachable input.

## Adding a route

New routes go in the linear dispatch chain in `src/index.ts`. Anything beyond `/`, `/health`,
and `/catalog` must be added **after** the `requireAuth()` check, not before it.

## Security-sensitive changes

Anything touching `requireAuth`/`timingSafeEqual` needs a test that would fail without the fix.

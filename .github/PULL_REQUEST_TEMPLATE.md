## What

## Why

## Testing

- [ ] `npm run typecheck` passes
- [ ] `npm test` passes
- [ ] `npx wrangler deploy --dry-run` succeeds
- [ ] New routes are placed after the `requireAuth()` check unless genuinely public
- [ ] If touching auth/`timingSafeEqual`: added a test that would fail without the fix

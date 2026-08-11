import { describe, it, expect } from 'vitest';
import handler, { timingSafeEqual } from '../src/index.js';

describe('timingSafeEqual', () => {
  it('returns true for identical strings', () => {
    expect(timingSafeEqual('secret-value', 'secret-value')).toBe(true);
  });
  it('returns false for different strings of the same length', () => {
    expect(timingSafeEqual('secret-value', 'secret-vlaue')).toBe(false);
  });
  it('returns false for strings of different length', () => {
    expect(timingSafeEqual('short', 'a-much-longer-string')).toBe(false);
  });
  it('returns false when either side is missing', () => {
    expect(timingSafeEqual(undefined, 'x')).toBe(false);
    expect(timingSafeEqual('x', null)).toBe(false);
  });
});

// A trivial "always empty" fake D1 -- enough to let an authenticated route
// reach a 200 without needing real data (the auth gate is what's under test).
function fakeDB() {
  const stmt = {
    bind: () => stmt,
    first: async () => ({ count: 0 }),
    run: async () => ({ success: true }),
    all: async () => ({ results: [] }),
  };
  return { prepare: () => stmt } as any;
}

function fakeEnv(overrides: Record<string, unknown> = {}) {
  return {
    DB: fakeDB(),
    CACHE: { get: async () => null, put: async () => undefined },
    PRODUCTS: { get: async () => null, put: async () => undefined },
    AI: { run: async () => ({}) },
    ENGINE_RUNTIME: { fetch: async () => new Response('{}') },
    ECHO_CHAT: { fetch: async () => new Response('{}') },
    SHARED_BRAIN: { fetch: async () => new Response('{}') },
    SWARM_BRAIN: { fetch: async () => new Response('{}') },
    KNOWLEDGE_FORGE: { fetch: async () => new Response('{}') },
    ECHO_API_KEY: 'correct-horse-battery-staple',
    XAI_API_KEY: '',
    GUMROAD_ACCESS_TOKEN: '',
    SHOPIFY_ADMIN_TOKEN: '',
    SHOPIFY_STORE_DOMAIN: '',
    ENVIRONMENT: 'test',
    VERSION: '1.0.0',
    ...overrides,
  } as any;
}

function fakeCtx() {
  return { waitUntil: () => undefined } as any;
}

describe('auth gate', () => {
  it('allows the genuinely public paths with no key', async () => {
    for (const path of ['/', '/health', '/catalog']) {
      const res = await handler.fetch(new Request(`https://worker${path}`), fakeEnv(), fakeCtx());
      expect(res.status).toBe(200);
    }
  });

  it('rejects a protected route with no key (401)', async () => {
    const res = await handler.fetch(new Request('https://worker/stats'), fakeEnv(), fakeCtx());
    expect(res.status).toBe(401);
  });

  it('rejects a protected route with a wrong key (401)', async () => {
    const res = await handler.fetch(
      new Request('https://worker/stats', { headers: { 'X-Echo-API-Key': 'garbage' } }),
      fakeEnv(),
      fakeCtx()
    );
    expect(res.status).toBe(401);
  });

  it('fails closed (503) when ECHO_API_KEY is not configured', async () => {
    const res = await handler.fetch(
      new Request('https://worker/stats', { headers: { 'X-Echo-API-Key': 'anything' } }),
      fakeEnv({ ECHO_API_KEY: '' }),
      fakeCtx()
    );
    expect(res.status).toBe(503);
  });

  it('allows a protected route with the correct key (positive control)', async () => {
    const res = await handler.fetch(
      new Request('https://worker/stats', {
        headers: { 'X-Echo-API-Key': 'correct-horse-battery-staple' },
      }),
      fakeEnv(),
      fakeCtx()
    );
    expect(res.status).toBe(200);
  });

  it('blocks product generation without a key', async () => {
    const res = await handler.fetch(
      new Request('https://worker/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ product_id: 'p1' }),
      }),
      fakeEnv(),
      fakeCtx()
    );
    expect(res.status).toBe(401);
  });
});

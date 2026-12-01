import { expect, test, type Page } from '@playwright/test';
import { ANCHORS } from '../src/shared/anchors';
import { APP_VERSION } from '../src/shared/version';

interface ViewportAuditSpec {
  name: string;
  width: number;
  height: number;
  expectPortraitGuard: boolean;
}

const ALL_REQUIRED_VIEWPORTS: readonly ViewportAuditSpec[] = [
  { name: 'SE Portrait', width: 320, height: 568, expectPortraitGuard: true },
  { name: 'Phone Portrait 375', width: 375, height: 667, expectPortraitGuard: true },
  { name: 'Phone Portrait 390', width: 390, height: 844, expectPortraitGuard: true },
  { name: 'Tablet Portrait', width: 768, height: 1024, expectPortraitGuard: true },
  { name: 'SE Landscape', width: 568, height: 320, expectPortraitGuard: false },
  { name: 'Phone Landscape 667', width: 667, height: 375, expectPortraitGuard: false },
  { name: 'Phone Landscape 844', width: 844, height: 390, expectPortraitGuard: false },
  { name: 'Tablet Landscape', width: 1024, height: 768, expectPortraitGuard: false },
  { name: 'Desktop', width: 1280, height: 800, expectPortraitGuard: false },
];

async function assertZeroOverflowAndBounds(page: Page) {
  const audit = await page.evaluate(() => {
    const docOverflow =
      document.documentElement.scrollWidth > document.documentElement.clientWidth;
    const vw = window.innerWidth;
    const outOfBounds: Array<{ tag: string; id: string; left: number; right: number }> = [];

    for (const el of document.querySelectorAll('*')) {
      const style = window.getComputedStyle(el);
      if (style.display === 'none' || style.visibility === 'hidden') {
        continue;
      }
      const rect = el.getBoundingClientRect();
      if (rect.width <= 0 || rect.height <= 0) {
        continue;
      }
      if (rect.right > vw + 0.5 || rect.left < -0.5) {
        outOfBounds.push({
          tag: el.tagName.toLowerCase(),
          id: el.id,
          left: Math.round(rect.left),
          right: Math.round(rect.right),
        });
      }
    }

    return {
      docOverflow,
      scrollWidth: document.documentElement.scrollWidth,
      clientWidth: document.documentElement.clientWidth,
      outOfBounds,
    };
  });

  expect(
    audit.docOverflow,
    `Horizontal overflow: scrollWidth=${audit.scrollWidth} > clientWidth=${audit.clientWidth}`,
  ).toBe(false);
  expect(audit.outOfBounds, JSON.stringify(audit.outOfBounds)).toEqual([]);
}

test.describe('Production Monolith Static Serving, API Contracts & Multi-Viewport Audit (#25)', () => {
  test('serves /api/health with unified SemVer, SPA fallback HTML, WASM MIME type, and JSON API 404', async ({
    request,
  }) => {
    const healthRes = await request.get('/api/health');
    expect(healthRes.status()).toBe(200);
    const health = (await healthRes.json()) as {
      status: string;
      version: string;
      adapters: { auth: string; storage: string; coach: string };
    };
    expect(health.status).toBe('ok');
    expect(health.version).toBe(APP_VERSION);
    expect(health.adapters.auth).toBe('dev');

    const manifestRes = await request.get('/manifest.webmanifest');
    expect(manifestRes.status()).toBe(200);
    expect(manifestRes.headers()['content-type']).toContain('application/manifest+json');
    expect(manifestRes.headers()['cache-control']).toBe('no-cache');

    const spaDeepRes = await request.get('/play?mode=etude&id=etude-1');
    expect(spaDeepRes.status()).toBe(200);
    expect(spaDeepRes.headers()['content-type']).toContain('text/html');
    expect(spaDeepRes.headers()['cache-control']).toBe('no-cache');
    const html = await spaDeepRes.text();
    const assetMatch = html.match(/\/assets\/[^"']+\.js/);
    expect(assetMatch, 'Expected hashed Vite JS bundle in production index.html').not.toBeNull();

    const assetRes = await request.get(assetMatch![0]);
    expect(assetRes.status()).toBe(200);
    expect(assetRes.headers()['cache-control']).toContain('immutable');

    const bundleText = await assetRes.text();
    const workerMatch = bundleText.match(/\/engine\/stockfish[^"']+\.js/);
    expect(workerMatch, 'Expected synced Stockfish worker path in production bundle').not.toBeNull();

    const workerJsRes = await request.get(workerMatch![0]);
    expect(workerJsRes.status()).toBe(200);

    const wasmUrl = workerMatch![0].replace(/\.js$/i, '.wasm');
    const wasmRes = await request.get(wasmUrl);
    expect(wasmRes.status()).toBe(200);
    expect(wasmRes.headers()['content-type']).toContain('application/wasm');

    const unknownApiRes = await request.get('/api/nonexistent-route');
    expect(unknownApiRes.status()).toBe(404);
    const unknownApiBody = (await unknownApiRes.json()) as { error: string };
    expect(unknownApiBody.error).toBe('NotFoundError');
  });

  for (const vp of ALL_REQUIRED_VIEWPORTS) {
    test(`zero runtime errors and zero bounding-box overflow at ${vp.name} (${vp.width}x${vp.height})`, async ({
      page,
    }) => {
      const consoleErrors: string[] = [];
      const pageErrors: string[] = [];
      page.on('console', (msg) => {
        if (msg.type() === 'error') {
          consoleErrors.push(msg.text());
        }
      });
      page.on('pageerror', (err) => {
        pageErrors.push(err.message);
      });

      await page.setViewportSize({ width: vp.width, height: vp.height });
      await page.goto('/play?mode=sparring&level=1');

      if (vp.expectPortraitGuard) {
        await expect(page.locator(`#${ANCHORS.portraitGuard}`)).toBeVisible();
        await expect(page.locator(`#${ANCHORS.playArena}`)).toHaveCount(0);
      } else {
        await expect(page.locator(`#${ANCHORS.portraitGuard}`)).toHaveCount(0);
        await expect(page.locator(`#${ANCHORS.playArena}`)).toBeVisible();
        await expect(page.locator(`#${ANCHORS.coachCorner}`)).toBeVisible();
      }

      await assertZeroOverflowAndBounds(page);
      expect(consoleErrors, `Console errors: ${consoleErrors.join(' | ')}`).toEqual([]);
      expect(pageErrors, `Page errors: ${pageErrors.join(' | ')}`).toEqual([]);
    });
  }
});

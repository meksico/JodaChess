import { expect, test } from '@playwright/test';
import { ANCHORS } from '../src/shared/anchors';

test.describe('Stockfish 19 WASM Web Worker & Tactical Analyzer E2E', () => {
  test('computes real A/D math and Stockfish WASM best move on Etude 1 and Etude 2', async ({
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

    await page.setViewportSize({ width: 844, height: 390 });
    await page.goto('/play?mode=etude&id=etude-1');

    await page.getByRole('button', { name: 'e5' }).click();
    const adPill = page.locator(`#${ANCHORS.playArenaAdPill}`);
    await expect(adPill).toBeVisible();
    await expect(adPill).toContainText(/e5:\s*1A vs 0D/i);

    await page.getByRole('button', { name: /^hint$/i }).click();
    const toast = page.locator(`#${ANCHORS.toastBanner}`);
    await expect(toast).toBeVisible({ timeout: 15000 });
    await expect(toast).toContainText(/Nxe5.*c4e5/i);

    await page.getByRole('button', { name: /dismiss notification/i }).click();

    await page.getByLabel(/select mode or etude/i).selectOption('etude-2');
    await expect(page).toHaveURL(/mode=etude&id=etude-2/);

    await page.getByRole('button', { name: 'd5' }).click();
    await expect(adPill).toContainText(/d5:\s*2A vs 2D/i);

    await page.getByRole('button', { name: 'g4' }).click();
    await expect(adPill).toContainText(/g4:\s*1A vs 0D/i);

    expect(consoleErrors).toEqual([]);
    expect(pageErrors).toEqual([]);
  });

  test('finds back-rank checkmate Re8# via Stockfish WASM worker on Etude 4', async ({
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

    await page.setViewportSize({ width: 844, height: 390 });
    await page.goto('/play?mode=etude&id=etude-4');

    await page.getByRole('button', { name: /^hint$/i }).click();
    const toast = page.locator(`#${ANCHORS.toastBanner}`);
    await expect(toast).toBeVisible({ timeout: 15000 });
    await expect(toast).toContainText(/Re8#.*e1e8/i);

    expect(consoleErrors).toEqual([]);
    expect(pageErrors).toEqual([]);
  });
});

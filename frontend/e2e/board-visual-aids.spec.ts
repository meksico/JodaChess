import { expect, test, type Page } from '@playwright/test';
import { ANCHORS } from '../src/shared/anchors';

const LANDSCAPE_VIEWPORTS = [
  { name: 'SE Landscape', width: 568, height: 320 },
  { name: 'Phone Landscape 667', width: 667, height: 375 },
  { name: 'Phone Landscape 844', width: 844, height: 390 },
  { name: 'Tablet Landscape', width: 1024, height: 768 },
  { name: 'Desktop', width: 1280, height: 800 },
] as const;

async function assertZeroOverflow(page: Page, checkVertical = false) {
  const layout = await page.evaluate((verifyVertical) => {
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
      scrollWidth: document.documentElement.scrollWidth,
      clientWidth: document.documentElement.clientWidth,
      scrollHeight: document.documentElement.scrollHeight,
      clientHeight: document.documentElement.clientHeight,
      verifyVertical,
      outOfBounds,
    };
  }, checkVertical);

  expect(layout.scrollWidth).toBeLessThanOrEqual(layout.clientWidth);
  if (layout.verifyVertical) {
    expect(layout.scrollHeight).toBeLessThanOrEqual(layout.clientHeight);
  }
  expect(layout.outOfBounds).toEqual([]);
}

test.describe('Landscape Board Visual Aids, Danger Halos, SVG Arrows & A/D Pill E2E', () => {
  test('toggles piece values, danger halos, SVG arrows, and A/D pill live via Visual Aids popover', async ({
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
    await page.goto('/play?mode=etude&id=etude-3');

    const board = page.locator(`#${ANCHORS.playArenaBoard}`);
    await expect(board.locator('[data-piece-value]')).not.toHaveCount(0);
    await expect(page.getByRole('button', { name: 'd4' })).toHaveAttribute('data-hanging', 'true');
    await expect(
      page.locator(
        `#${ANCHORS.playArenaArrows} [data-arrow-from="g7"][data-arrow-to="d4"][data-arrow-color="red"]`,
      ),
    ).toBeVisible();

    await page.getByRole('button', { name: 'd4' }).click();
    const adPill = page.locator(`#${ANCHORS.playArenaAdPill}`);
    await expect(adPill).toBeVisible();
    await expect(adPill).toContainText(/d4:\s*1A vs 0D/i);

    await page.getByRole('button', { name: /visual aids settings/i }).click();
    const popover = page.locator(`#${ANCHORS.visualAidsPopover}`);
    await expect(popover).toBeVisible();

    await popover.getByRole('button', { name: /piece values/i }).click();
    await expect(board.locator('[data-piece-value]')).toHaveCount(0);

    await popover.getByRole('button', { name: /danger halos/i }).click();
    await expect(board.locator('[data-danger-halo="true"]')).toHaveCount(0);

    await popover.getByRole('button', { name: /coach tactical arrows/i }).click();
    await expect(page.locator(`#${ANCHORS.playArenaArrows}`)).toHaveCount(0);

    await popover.getByRole('button', { name: /attacker vs defender pill/i }).click();
    await expect(adPill).toHaveCount(0);

    await page.keyboard.press('Escape');
    await expect(popover).toHaveCount(0);

    expect(consoleErrors).toEqual([]);
    expect(pageErrors).toEqual([]);
  });

  test('draws attacker/defender SVG arrows on Etude 2 d5 inspection and Hint green arrow on Etude 1', async ({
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
    await page.goto('/play?mode=etude&id=etude-2');

    await page.getByRole('button', { name: 'd5' }).click();
    const adPill = page.locator(`#${ANCHORS.playArenaAdPill}`);
    await expect(adPill).toBeVisible();
    await expect(adPill).toContainText(/d5:\s*2A vs 2D/i);

    const arrowsSvg = page.locator(`#${ANCHORS.playArenaArrows}`);
    await expect(
      arrowsSvg.locator('[data-arrow-from="c6"][data-arrow-to="d5"][data-arrow-color="red"]'),
    ).toBeVisible();
    await expect(
      arrowsSvg.locator('[data-arrow-from="e6"][data-arrow-to="d5"][data-arrow-color="red"]'),
    ).toBeVisible();
    await expect(
      arrowsSvg.locator('[data-arrow-from="e3"][data-arrow-to="d5"][data-arrow-color="green"]'),
    ).toBeVisible();
    await expect(
      arrowsSvg.locator('[data-arrow-from="d2"][data-arrow-to="d5"][data-arrow-color="green"]'),
    ).toBeAttached();

    await page.getByRole('button', { name: /dismiss square inspection/i }).click();
    await expect(adPill).toHaveCount(0);

    await page.getByLabel(/select mode or etude/i).selectOption('etude-1');
    await expect(page).toHaveURL(/mode=etude&id=etude-1/);
    await expect(page.getByRole('button', { name: 'e5' })).toHaveAttribute('data-hanging', 'true');

    await page.getByRole('button', { name: /^hint$/i }).click();
    await expect(
      page.locator(
        `#${ANCHORS.playArenaArrows} [data-arrow-from="c4"][data-arrow-to="e5"][data-arrow-color="green"]`,
      ),
    ).toBeVisible({ timeout: 15000 });

    expect(consoleErrors).toEqual([]);
    expect(pageErrors).toEqual([]);
  });

  for (const vp of LANDSCAPE_VIEWPORTS) {
    test(`keeps zero bounding-box overflow with all visual aids active at ${vp.name} (${vp.width}x${vp.height})`, async ({
      page,
    }) => {
      await page.setViewportSize({ width: vp.width, height: vp.height });
      await page.goto('/play?mode=etude&id=etude-3');

      await page.getByRole('button', { name: 'd4' }).click();
      await expect(page.locator(`#${ANCHORS.playArenaAdPill}`)).toBeVisible();
      await expect(page.locator(`#${ANCHORS.playArenaArrows}`)).toBeVisible();
      await expect(page.locator(`#${ANCHORS.playArenaMaterialBar}`)).toBeVisible();

      await assertZeroOverflow(page, vp.width === 568 && vp.height === 320);
    });
  }
});

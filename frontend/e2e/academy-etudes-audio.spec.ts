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

test.describe('Curated Academy Taste-Test Etudes & Web Audio Feedback E2E', () => {
  test('guides traps, supports retry, and completes all 5 etudes sequentially (0/5 -> 5/5)', async ({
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

    const etudeBar = page.locator(`#${ANCHORS.coachCornerEtudeBar}`);
    const resultCard = page.locator(`#${ANCHORS.coachCornerEtudeResult}`);
    const arrowsSvg = page.locator(`#${ANCHORS.playArenaArrows}`);

    await expect(etudeBar).toContainText('0/5 ✓');

    // Etude 1: Solve with Nc4xe5, verify Retry resets cleanly, re-solve, advance
    await page.getByRole('button', { name: 'c4' }).click();
    await page.getByRole('button', { name: 'e5' }).click();

    await expect(resultCard).toBeVisible();
    await expect(resultCard).toHaveAttribute('data-outcome', 'solved');
    await expect(etudeBar).toContainText('1/5 ✓');
    await expect(page.locator(`#${ANCHORS.toastBanner}`)).toContainText(/Nxe5/);

    await resultCard.getByRole('button', { name: /retry etude/i }).click();
    await expect(resultCard).toHaveCount(0);
    await expect(page.getByRole('button', { name: 'e5' })).toHaveAttribute('data-piece', 'r');

    await page.getByRole('button', { name: 'c4' }).click();
    await page.getByRole('button', { name: 'e5' }).click();
    await expect(resultCard).toHaveAttribute('data-outcome', 'solved');
    await resultCard.getByRole('button', { name: /next etude/i }).click();

    // Etude 2: Play Queen trap Qd2xd5, see red defender arrows, retry, then solve Ne3xg4
    await expect(page).toHaveURL(/mode=etude&id=etude-2/);
    await page.getByRole('button', { name: 'd2' }).click();
    await page.getByRole('button', { name: 'd5' }).click();

    await expect(resultCard).toHaveAttribute('data-outcome', 'trap');
    await expect(resultCard).toContainText(/c6 and e6/i);
    await expect(
      arrowsSvg.locator('[data-arrow-from="c6"][data-arrow-to="d5"][data-arrow-color="red"]'),
    ).toBeVisible();
    await expect(
      arrowsSvg.locator('[data-arrow-from="e6"][data-arrow-to="d5"][data-arrow-color="red"]'),
    ).toBeVisible();

    await resultCard.getByRole('button', { name: /retry etude/i }).click();
    await page.getByRole('button', { name: 'e3' }).click();
    await page.getByRole('button', { name: 'g4' }).click();
    await expect(resultCard).toHaveAttribute('data-outcome', 'solved');
    await expect(etudeBar).toContainText('2/5 ✓');
    await resultCard.getByRole('button', { name: /next etude/i }).click();

    // Etude 3: Play diagonal trap Qd4-f6, retry, then rescue Queen Qd4-e3
    await expect(page).toHaveURL(/mode=etude&id=etude-3/);
    await page.getByRole('button', { name: 'd4' }).click();
    await page.getByRole('button', { name: 'f6' }).click();

    await expect(resultCard).toHaveAttribute('data-outcome', 'trap');
    await expect(resultCard).toContainText(/under attack/i);

    await resultCard.getByRole('button', { name: /retry etude/i }).click();
    await page.getByRole('button', { name: 'd4' }).click();
    await page.getByRole('button', { name: 'e3' }).click();
    await expect(resultCard).toHaveAttribute('data-outcome', 'solved');
    await expect(etudeBar).toContainText('3/5 ✓');
    await resultCard.getByRole('button', { name: /next etude/i }).click();

    // Etude 4: Play missed mate Re1-e5, retry, then deliver Re1-e8#
    await expect(page).toHaveURL(/mode=etude&id=etude-4/);
    await page.getByRole('button', { name: 'e1' }).click();
    await page.getByRole('button', { name: 'e5' }).click();

    await expect(resultCard).toHaveAttribute('data-outcome', 'try_again');
    await expect(resultCard).toContainText(/e8/i);

    await resultCard.getByRole('button', { name: /retry etude/i }).click();
    await page.getByRole('button', { name: 'e1' }).click();
    await page.getByRole('button', { name: 'e8' }).click();
    await expect(resultCard).toHaveAttribute('data-outcome', 'solved');
    await expect(etudeBar).toContainText('4/5 ✓');
    await resultCard.getByRole('button', { name: /next etude/i }).click();

    // Etude 5: Play King trap Nd5-e7, retry, then execute Royal Fork Nd5-c7+
    await expect(page).toHaveURL(/mode=etude&id=etude-5/);
    await page.getByRole('button', { name: 'd5' }).click();
    await page.getByRole('button', { name: 'e7' }).click();

    await expect(resultCard).toHaveAttribute('data-outcome', 'trap');
    await expect(resultCard).toContainText(/e8/i);

    await resultCard.getByRole('button', { name: /retry etude/i }).click();
    await page.getByRole('button', { name: 'd5' }).click();
    await page.getByRole('button', { name: 'c7' }).click();

    await expect(resultCard).toHaveAttribute('data-outcome', 'solved');
    await expect(etudeBar).toContainText('5/5 ✓');
    await expect(resultCard).toContainText(/all 5 academy etudes mastered/i);
    await expect(
      arrowsSvg.locator('[data-arrow-from="c7"][data-arrow-to="e8"][data-arrow-color="green"]'),
    ).toBeVisible();
    await expect(
      arrowsSvg.locator('[data-arrow-from="c7"][data-arrow-to="a8"][data-arrow-color="green"]'),
    ).toBeVisible();

    expect(consoleErrors).toEqual([]);
    expect(pageErrors).toEqual([]);
  });

  test('synthesizes Web Audio oscillators on etude move and respects Visual Aids mute toggle', async ({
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

    await page.addInitScript(() => {
      const globalWin = window as unknown as {
        __audioOscCount: number;
        AudioContext?: typeof AudioContext;
        webkitAudioContext?: typeof AudioContext;
      };
      globalWin.__audioOscCount = 0;
      const BaseCtx = globalWin.AudioContext ?? globalWin.webkitAudioContext;
      if (BaseCtx) {
        const WrappedCtx = new Proxy(BaseCtx, {
          construct(target, args, newTarget) {
            const instance = Reflect.construct(target, args, newTarget) as AudioContext;
            const origCreateOsc = instance.createOscillator.bind(instance);
            instance.createOscillator = () => {
              globalWin.__audioOscCount += 1;
              return origCreateOsc();
            };
            return instance;
          },
        });
        globalWin.AudioContext = WrappedCtx;
        globalWin.webkitAudioContext = WrappedCtx;
      }
    });

    await page.setViewportSize({ width: 844, height: 390 });
    await page.goto('/play?mode=etude&id=etude-1');

    await page.getByRole('button', { name: 'c4' }).click();
    await page.getByRole('button', { name: 'e5' }).click();

    const oscAfterWin = await page.evaluate(
      () => (window as unknown as { __audioOscCount: number }).__audioOscCount,
    );
    expect(oscAfterWin).toBeGreaterThan(0);

    await page.getByRole('button', { name: /visual aids settings/i }).click();
    const popover = page.locator(`#${ANCHORS.visualAidsPopover}`);
    await popover.getByRole('button', { name: /tactile sound effects/i }).click();
    await page.keyboard.press('Escape');

    await page.evaluate(() => {
      (window as unknown as { __audioOscCount: number }).__audioOscCount = 0;
    });

    const resultCard = page.locator(`#${ANCHORS.coachCornerEtudeResult}`);
    await resultCard.getByRole('button', { name: /retry etude/i }).click();
    await page.getByRole('button', { name: 'c4' }).click();
    await page.getByRole('button', { name: 'e5' }).click();

    const oscWhileMuted = await page.evaluate(
      () => (window as unknown as { __audioOscCount: number }).__audioOscCount,
    );
    expect(oscWhileMuted).toBe(0);

    expect(consoleErrors).toEqual([]);
    expect(pageErrors).toEqual([]);
  });

  for (const vp of LANDSCAPE_VIEWPORTS) {
    test(`keeps zero bounding-box overflow on solved etude state at ${vp.name} (${vp.width}x${vp.height})`, async ({
      page,
    }) => {
      await page.setViewportSize({ width: vp.width, height: vp.height });
      await page.goto('/play?mode=etude&id=etude-1');

      await page.getByRole('button', { name: 'c4' }).click();
      await page.getByRole('button', { name: 'e5' }).click();

      await expect(page.locator(`#${ANCHORS.coachCornerEtudeBar}`)).toBeVisible();
      await expect(page.locator(`#${ANCHORS.coachCornerEtudeResult}`)).toBeVisible();

      await assertZeroOverflow(page, vp.width === 568 && vp.height === 320);
    });
  }
});

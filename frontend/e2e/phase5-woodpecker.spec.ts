import { expect, test, type Page } from '@playwright/test';
import { ANCHORS } from '../src/shared/anchors';

interface ViewportAuditSpec {
  name: string;
  width: number;
  height: number;
  expectPortraitGuard: boolean;
}

const NINE_VIEWPORTS: readonly ViewportAuditSpec[] = [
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

test.describe('Phase 5 Woodpecker: /woodpecker Dashboard, WoodpeckerArena & STRK-06 (#72)', () => {
  test('deep-links /woodpecker?cycle=6, verifies Cycles 1–7, Back/Forward, and STRK-06 sprint runner', async ({
    page,
  }) => {
    await page.setViewportSize({ width: 844, height: 390 });

    // 1. Cold-load /woodpecker?cycle=6 deep link
    await page.goto('/woodpecker?cycle=6');
    await expect(page.locator(`#${ANCHORS.woodpeckerDashboard}`)).toBeVisible();
    await expect(page.locator(`#${ANCHORS.woodpeckerDashboardCycles}`)).toBeVisible();
    await expect(page.locator(`#${ANCHORS.woodpeckerDashboardMetrics}`)).toBeVisible();
    await expect(page.locator(`#${ANCHORS.woodpeckerDashboardBottleneck}`)).toBeVisible();
    await expect(page.getByTestId('woodpecker-strk06-badge')).toBeVisible();

    // 2. Switch to Cycle 1 -> URL updates & Back/Forward restores Cycle 6
    await page.locator('[data-woodpecker-cycle="1"]').click();
    await expect(page).toHaveURL(/\/woodpecker\?cycle=1$/);
    await expect(page.getByRole('button', { name: /WP-5\.1\.3/i })).toBeVisible();

    await page.goBack();
    await expect(page).toHaveURL(/\/woodpecker\?cycle=6$/);
    await expect(page.getByTestId('woodpecker-strk06-badge')).toBeVisible();

    // 3. Launch Cycle 6 Sprint (WP-5.3.2) -> opens WoodpeckerArena with STRK-06 exemption
    await page.getByRole('button', { name: /Start Cycle 6|Resume Cycle 6|Restart Cycle 6/i }).click();
    await expect(page).toHaveURL(/\/learn\/wp_5_3_2\?tab=practice$/);
    await expect(page.locator(`#${ANCHORS.learnArenaWoodpecker}`)).toBeVisible();
    await expect(page.locator(`#${ANCHORS.learnArenaWoodpecker}`)).toHaveAttribute(
      'data-session-type',
      'woodpecker_sprint',
    );
    await expect(page.getByTestId('woodpecker-arena-strk06')).toBeVisible();
    await expect(page.locator(`#${ANCHORS.learnArenaWoodpeckerBatchBar}`)).toBeVisible();

    // 4. Skip first puzzle to stage pending batch & checkpoint manually to live backend
    await page.getByRole('button', { name: /Reveal & Skip/i }).click();
    const checkpointBtn = page.getByRole('button', { name: /Checkpoint Batch/i });
    await expect(checkpointBtn).toBeEnabled();
    await checkpointBtn.click();
    await expect(page.locator(`#${ANCHORS.toastBanner}`)).toContainText(/checkpoint saved/i);

    // 5. Return to Woodpecker Hub & verify Bottleneck Queue telemetry updated
    await page.getByRole('button', { name: /Woodpecker Hub/i }).click();
    await expect(page).toHaveURL(/\/woodpecker\?cycle=6$/);
    await expect(page.getByTestId('bottleneck-522-count')).not.toContainText(': 0');

    // 6. Launch WP-5.2.2 Bottleneck Re-Drill -> live telemetry banner visible
    await page.getByRole('button', { name: /Launch WP-5\.2\.2/i }).click();
    await expect(page).toHaveURL(/\/learn\/wp_5_2_2\?tab=practice$/);
    await expect(page.getByTestId('woodpecker-bottleneck-banner')).toContainText(
      /Live telemetry queue/i,
    );
  });

  test('passes 9-viewport bounding-box & zero-overflow audit on /woodpecker and WoodpeckerArena', async ({
    page,
  }) => {
    for (const targetUrl of ['/woodpecker?cycle=6', '/learn/wp_5_3_2?tab=practice']) {
      await page.goto(targetUrl);
      for (const vp of NINE_VIEWPORTS) {
        await page.setViewportSize({ width: vp.width, height: vp.height });
        if (vp.expectPortraitGuard) {
          await expect(
            page.locator(`#${ANCHORS.portraitGuard}`),
            `${targetUrl} @ ${vp.name} should show PortraitGuard`,
          ).toBeVisible();
        } else {
          await expect(
            page.locator(`#${ANCHORS.portraitGuard}`),
            `${targetUrl} @ ${vp.name} should hide PortraitGuard`,
          ).toBeHidden();
          await assertZeroOverflowAndBounds(page);
        }
      }
    }
  });
});

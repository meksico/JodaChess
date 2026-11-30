import { expect, test, type Page } from '@playwright/test';
import { ANCHORS } from '../src/shared/anchors';

const LANDSCAPE_VIEWPORTS = [
  { name: 'SE Landscape', width: 568, height: 320 },
  { name: 'Phone Landscape 667', width: 667, height: 375 },
  { name: 'Phone Landscape 844', width: 844, height: 390 },
  { name: 'Tablet Landscape', width: 1024, height: 768 },
  { name: 'Desktop', width: 1280, height: 800 },
] as const;

async function assertZeroHorizontalOverflow(page: Page) {
  const layout = await page.evaluate(() => {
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
      outOfBounds,
    };
  });

  expect(
    layout.scrollWidth,
    `scrollWidth=${layout.scrollWidth} > clientWidth=${layout.clientWidth}`,
  ).toBeLessThanOrEqual(layout.clientWidth);
  expect(layout.outOfBounds, JSON.stringify(layout.outOfBounds)).toEqual([]);
}

test.describe('Post-Game 5D Scorecard, Highlight Move & 5s Feedback Pulse E2E', () => {
  test('solves an etude, persists deterministic 5D scorecard to backend, survives cold reload, and logs 5s pulse', async ({
    page,
    request,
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

    // Solve Etude 1 (Nc4xe5)
    await page.getByRole('button', { name: 'c4' }).click();
    await page.getByRole('button', { name: 'e5' }).click();
    await expect(page.locator(`#${ANCHORS.coachCornerEtudeResult}`)).toBeVisible();

    // Finish session -> POST /api/games -> navigate to /scorecard/<real-id>
    const saveGamePromise = page.waitForResponse(
      (res) => res.url().includes('/api/games') && res.request().method() === 'POST',
    );
    await page.getByRole('button', { name: /^finish$/i }).click();
    const saveGameRes = await saveGamePromise;
    expect(saveGameRes.status()).toBe(201);
    const savedJson = (await saveGameRes.json()) as { gameId: string; savedAt: string };
    expect(savedJson.gameId).toMatch(/^game-/);

    await expect(page).toHaveURL(new RegExp(`/scorecard/${savedJson.gameId}$`));
    await expect(page.locator(`#${ANCHORS.scorecardView}`)).toBeVisible();
    await expect(page.getByTestId('scorecard-radar-svg')).toBeVisible();
    await expect(page.getByTestId('scorecard-best-move')).toContainText('Nxe5');
    await expect(page.getByTestId('scorecard-turning-point')).toContainText('Nxe5');

    // Verify backend persisted latestScores5d onto player profile (/api/me)
    const meRes = await request.get('/api/me', {
      headers: { Authorization: 'Bearer dev:player@jodachess.local' },
    });
    expect(meRes.status()).toBe(200);
    const meJson = (await meRes.json()) as {
      latestScores5d: { material: number; tactics: number };
    };
    expect(meJson.latestScores5d).toBeTruthy();
    expect(meJson.latestScores5d.tactics).toBe(100);

    // Cold reload /scorecard/<gameId> to verify GET /api/games/<gameId> persistence
    await page.reload();
    await expect(page.getByTestId('scorecard-radar-svg')).toBeVisible();
    await expect(page.getByTestId('scorecard-best-move')).toContainText('Nxe5');

    // Toggle EN -> UK on scorecard and verify Ukrainian labels
    await page.getByRole('button', { name: /switch language/i }).click();
    await expect(
      page.getByRole('heading', { name: /післяматчева 5d-картка навичок/i }),
    ).toBeVisible();
    await page.getByRole('button', { name: /змінити мову/i }).click();
    await expect(
      page.getByRole('heading', { name: /post-game 5d skill scorecard/i }),
    ).toBeVisible();

    // Submit 5-second pulse with note -> POST /api/feedback/pulse
    await page.getByRole('button', { name: /just right/i }).click();
    await page
      .locator(`#${ANCHORS.scorecardViewPulseNote}`)
      .fill('Clear 5D radar and free rook visual!');

    const pulsePromise = page.waitForResponse(
      (res) => res.url().includes('/api/feedback/pulse') && res.request().method() === 'POST',
    );
    await page.getByRole('button', { name: /save pulse & continue/i }).click();
    const pulseRes = await pulsePromise;
    expect(pulseRes.status()).toBe(201);

    await expect(page).toHaveURL(/\/play\?mode=sparring&level=1$/);
    await expect(page.locator(`#${ANCHORS.toastBanner}`)).toContainText(/pulse saved/i);

    // Confirm pulse is persisted in backend admin feedback API
    const adminRes = await request.get('/api/admin/feedback?filter=pulse', {
      headers: { Authorization: 'Bearer dev:player@jodachess.local' },
    });
    expect(adminRes.status()).toBe(200);
    const adminJson = (await adminRes.json()) as {
      pulses: Array<{ gameId: string; rating: string; note: string }>;
    };
    expect(
      adminJson.pulses.some(
        (pulse) =>
          pulse.gameId === savedJson.gameId &&
          pulse.rating === 'just_right' &&
          pulse.note === 'Clear 5D radar and free rook visual!',
      ),
    ).toBe(true);

    expect(consoleErrors).toEqual([]);
    expect(pageErrors).toEqual([]);
  });

  test('plays a Street Sparring move in Debrief mode and renders Debrief Coach Recap on scorecard', async ({
    page,
  }) => {
    await page.setViewportSize({ width: 844, height: 390 });
    await page.goto('/play?mode=sparring&level=1');

    // Switch Coach to Debrief mode
    await page.getByRole('button', { name: /toggle live or debrief/i }).click();

    // Play e2 -> e4 and wait for AI reply
    await page.getByRole('button', { name: 'e2' }).click();
    await page.getByRole('button', { name: 'e4' }).click();
    await expect(page.locator(`#${ANCHORS.coachCornerFeed}`)).toContainText(/Coach played/i, {
      timeout: 20_000,
    });

    // Finish game -> verify scorecard + debrief recap
    const savePromise = page.waitForResponse(
      (res) => res.url().includes('/api/games') && res.request().method() === 'POST',
    );
    await page.getByRole('button', { name: /^finish$/i }).click();
    expect((await savePromise).status()).toBe(201);

    await expect(page.getByTestId('scorecard-radar-svg')).toBeVisible();
    await expect(page.getByTestId('scorecard-best-move')).toContainText('1. e4');
    await expect(page.getByTestId('scorecard-debrief-recap')).toContainText(/Coach played/i);
  });

  for (const vp of LANDSCAPE_VIEWPORTS) {
    test(`audits 5D Scorecard zero horizontal overflow at ${vp.name} (${vp.width}x${vp.height})`, async ({
      page,
    }) => {
      await page.setViewportSize({ width: vp.width, height: vp.height });
      await page.goto('/scorecard/demo-game');

      await expect(page.locator(`#${ANCHORS.scorecardView}`)).toBeVisible();
      await expect(page.getByTestId('scorecard-radar-svg')).toBeVisible();
      await expect(page.locator(`#${ANCHORS.scorecardViewPulse}`)).toBeVisible();
      await assertZeroHorizontalOverflow(page);
    });
  }
});

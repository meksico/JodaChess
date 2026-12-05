import { describe, expect, it } from 'vitest';
import { buildRouteUrl, parseRoute } from './routes';

describe('routes registry (RULE-ROUTING / RULE-DEEP-LINK)', () => {
  it('parses and builds canonical routes cleanly', () => {
    expect(parseRoute('/', '')).toEqual({
      route: { name: 'play', mode: 'sparring', level: 1 },
      canonicalUrl: '/play?mode=sparring&level=1',
    });

    expect(parseRoute('/signin', '?filter=confusing')).toEqual({
      route: { name: 'signin' },
      canonicalUrl: '/signin',
    });

    expect(parseRoute('/play', '?mode=sparring&level=3')).toEqual({
      route: { name: 'play', mode: 'sparring', level: 3 },
      canonicalUrl: '/play?mode=sparring&level=3',
    });

    expect(parseRoute('/play', '?mode=etude&id=etude-3')).toEqual({
      route: { name: 'play', mode: 'etude', id: 'etude-3' },
      canonicalUrl: '/play?mode=etude&id=etude-3',
    });

    expect(parseRoute('/scorecard/game-42', '')).toEqual({
      route: { name: 'scorecard', gameId: 'game-42' },
      canonicalUrl: '/scorecard/game-42',
    });

    expect(parseRoute('/admin/feedback', '?filter=confusing')).toEqual({
      route: { name: 'admin', filter: 'confusing' },
      canonicalUrl: '/admin/feedback?filter=confusing',
    });

    expect(
      parseRoute('/admin/feedback', '?filter=all&fromDate=2026-12-01&limit=10'),
    ).toEqual({
      route: { name: 'admin', filter: 'all', fromDate: '2026-12-01', limit: 10 },
      canonicalUrl: '/admin/feedback?filter=all&fromDate=2026-12-01&limit=10',
    });

    // Invalid fromDate / default limit / out-of-range limit sanitize cleanly
    expect(
      parseRoute('/admin/feedback', '?filter=pulse&fromDate=2026-02-31&limit=25'),
    ).toEqual({
      route: { name: 'admin', filter: 'pulse' },
      canonicalUrl: '/admin/feedback?filter=pulse',
    });
    expect(parseRoute('/admin/feedback', '?filter=all&limit=500')).toEqual({
      route: { name: 'admin', filter: 'all' },
      canonicalUrl: '/admin/feedback?filter=all',
    });
  });

  it('keeps query parameters strictly view-scoped', () => {
    const adminUrl = buildRouteUrl({ name: 'admin', filter: 'pulse' });
    expect(adminUrl).toBe('/admin/feedback?filter=pulse');
    expect(adminUrl).not.toContain('mode=');
    expect(adminUrl).not.toContain('id=');

    const playParsed = parseRoute(
      '/play',
      '?mode=sparring&level=2&filter=confusing&fromDate=2026-12-01&limit=10',
    );
    expect(playParsed.canonicalUrl).toBe('/play?mode=sparring&level=2');
    expect(playParsed.canonicalUrl).not.toContain('filter=');
    expect(playParsed.canonicalUrl).not.toContain('fromDate=');
    expect(playParsed.canonicalUrl).not.toContain('limit=');
  });

  it('recovers safely with notices on invalid etude, missing gameId, or unknown paths', () => {
    const badEtude = parseRoute('/play', '?mode=etude&id=etude-99');
    expect(badEtude.notice).toBe('invalidEtude');
    expect(badEtude.canonicalUrl).toBe('/play?mode=etude&id=etude-1');

    const missingGame = parseRoute('/scorecard/', '');
    expect(missingGame.notice).toBe('missingGame');
    expect(missingGame.canonicalUrl).toBe('/play?mode=sparring&level=1');

    const unknown = parseRoute('/does/not/exist', '');
    expect(unknown.notice).toBe('unknownRoute');
    expect(unknown.canonicalUrl).toBe('/play?mode=sparring&level=1');
  });
});

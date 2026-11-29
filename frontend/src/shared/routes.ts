export type PlayMode = 'sparring' | 'etude';
export type SparringLevel = 1 | 2 | 3;
export type EtudeId = 'etude-1' | 'etude-2' | 'etude-3' | 'etude-4' | 'etude-5';
export type AdminFilter = 'all' | 'confusing' | 'pulse';

export type AppRoute =
  | { name: 'signin' }
  | { name: 'play'; mode: 'sparring'; level: SparringLevel }
  | { name: 'play'; mode: 'etude'; id: EtudeId }
  | { name: 'scorecard'; gameId: string }
  | { name: 'admin'; filter: AdminFilter };

export type RouteNoticeKey = 'invalidEtude' | 'missingGame' | 'unknownRoute';

export const ROUTE_PATHS = {
  root: '/',
  signin: '/signin',
  play: '/play',
  scorecardBase: '/scorecard',
  adminFeedback: '/admin/feedback',
} as const;

export const QUERY_KEYS = {
  mode: 'mode',
  level: 'level',
  id: 'id',
  filter: 'filter',
} as const;

export const ETUDE_IDS: readonly EtudeId[] = [
  'etude-1',
  'etude-2',
  'etude-3',
  'etude-4',
  'etude-5',
] as const;

export const DEFAULT_PLAY_ROUTE: AppRoute = {
  name: 'play',
  mode: 'sparring',
  level: 1,
};

const VALID_ADMIN_FILTERS: readonly AdminFilter[] = ['all', 'confusing', 'pulse'] as const;

function normalizePathname(pathname: string): string {
  if (!pathname || pathname === '/') {
    return '/';
  }
  const trimmed = pathname.replace(/\/+$/, '');
  return trimmed || '/';
}

function isEtudeId(value: string | null): value is EtudeId {
  return value !== null && (ETUDE_IDS as readonly string[]).includes(value);
}

function parseSparringLevel(value: string | null): SparringLevel {
  if (value === '2') {
    return 2;
  }
  if (value === '3') {
    return 3;
  }
  return 1;
}

function parseAdminFilter(value: string | null): AdminFilter {
  if (value !== null && (VALID_ADMIN_FILTERS as readonly string[]).includes(value)) {
    return value as AdminFilter;
  }
  return 'all';
}

export function buildRouteUrl(route: AppRoute): string {
  switch (route.name) {
    case 'signin':
      return ROUTE_PATHS.signin;
    case 'play': {
      const params = new URLSearchParams();
      params.set(QUERY_KEYS.mode, route.mode);
      if (route.mode === 'etude') {
        params.set(QUERY_KEYS.id, route.id);
      } else {
        params.set(QUERY_KEYS.level, String(route.level));
      }
      return `${ROUTE_PATHS.play}?${params.toString()}`;
    }
    case 'scorecard':
      return `${ROUTE_PATHS.scorecardBase}/${encodeURIComponent(route.gameId)}`;
    case 'admin': {
      const params = new URLSearchParams();
      params.set(QUERY_KEYS.filter, route.filter);
      return `${ROUTE_PATHS.adminFeedback}?${params.toString()}`;
    }
  }
}

export function parseRoute(
  pathname: string,
  search: string,
): { route: AppRoute; notice?: RouteNoticeKey; canonicalUrl: string } {
  const path = normalizePathname(pathname);
  const params = new URLSearchParams(search);

  if (path === ROUTE_PATHS.root) {
    return {
      route: DEFAULT_PLAY_ROUTE,
      canonicalUrl: buildRouteUrl(DEFAULT_PLAY_ROUTE),
    };
  }

  if (path === ROUTE_PATHS.signin) {
    const route: AppRoute = { name: 'signin' };
    return {
      route,
      canonicalUrl: buildRouteUrl(route),
    };
  }

  if (path === ROUTE_PATHS.play) {
    const rawMode = params.get(QUERY_KEYS.mode);
    if (rawMode === 'etude') {
      const rawId = params.get(QUERY_KEYS.id);
      if (isEtudeId(rawId)) {
        const route: AppRoute = { name: 'play', mode: 'etude', id: rawId };
        return { route, canonicalUrl: buildRouteUrl(route) };
      }
      const fallbackEtude: AppRoute = { name: 'play', mode: 'etude', id: 'etude-1' };
      return {
        route: fallbackEtude,
        notice: 'invalidEtude',
        canonicalUrl: buildRouteUrl(fallbackEtude),
      };
    }

    const route: AppRoute = {
      name: 'play',
      mode: 'sparring',
      level: parseSparringLevel(params.get(QUERY_KEYS.level)),
    };
    return { route, canonicalUrl: buildRouteUrl(route) };
  }

  if (path === ROUTE_PATHS.scorecardBase || path.startsWith(`${ROUTE_PATHS.scorecardBase}/`)) {
    const rawSegment = path.slice(ROUTE_PATHS.scorecardBase.length).replace(/^\/+/, '');
    let decodedSegment = '';
    try {
      decodedSegment = decodeURIComponent(rawSegment).trim();
    } catch {
      decodedSegment = '';
    }
    if (!decodedSegment || decodedSegment.includes('/')) {
      return {
        route: DEFAULT_PLAY_ROUTE,
        notice: 'missingGame',
        canonicalUrl: buildRouteUrl(DEFAULT_PLAY_ROUTE),
      };
    }
    const route: AppRoute = { name: 'scorecard', gameId: decodedSegment };
    return { route, canonicalUrl: buildRouteUrl(route) };
  }

  if (path === ROUTE_PATHS.adminFeedback) {
    const route: AppRoute = {
      name: 'admin',
      filter: parseAdminFilter(params.get(QUERY_KEYS.filter)),
    };
    return { route, canonicalUrl: buildRouteUrl(route) };
  }

  return {
    route: DEFAULT_PLAY_ROUTE,
    notice: 'unknownRoute',
    canonicalUrl: buildRouteUrl(DEFAULT_PLAY_ROUTE),
  };
}

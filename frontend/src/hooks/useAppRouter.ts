import { useCallback, useEffect, useState } from 'react';
import {
  buildRouteUrl,
  parseRoute,
  type AppRoute,
  type RouteNoticeKey,
} from '../shared/routes';

export interface NavigateOptions {
  replace?: boolean;
}

export function useAppRouter(onRouteNotice?: (notice: RouteNoticeKey) => void): {
  route: AppRoute;
  navigate: (nextRoute: AppRoute, options?: NavigateOptions) => void;
} {
  const [route, setRoute] = useState<AppRoute>(() => {
    const parsed = parseRoute(window.location.pathname, window.location.search);
    return parsed.route;
  });

  useEffect(() => {
    const initial = parseRoute(window.location.pathname, window.location.search);
    const currentFull = `${window.location.pathname}${window.location.search}`;
    if (currentFull !== initial.canonicalUrl) {
      window.history.replaceState(null, '', initial.canonicalUrl);
    }
    if (initial.notice && onRouteNotice) {
      onRouteNotice(initial.notice);
    }
  }, [onRouteNotice]);

  useEffect(() => {
    const handlePopState = () => {
      const parsed = parseRoute(window.location.pathname, window.location.search);
      setRoute(parsed.route);
      if (parsed.notice && onRouteNotice) {
        onRouteNotice(parsed.notice);
      }
    };
    window.addEventListener('popstate', handlePopState);
    return () => {
      window.removeEventListener('popstate', handlePopState);
    };
  }, [onRouteNotice]);

  const navigate = useCallback((nextRoute: AppRoute, options?: NavigateOptions) => {
    const nextUrl = buildRouteUrl(nextRoute);
    const currentUrl = `${window.location.pathname}${window.location.search}`;
    if (currentUrl !== nextUrl) {
      if (options?.replace) {
        window.history.replaceState(null, '', nextUrl);
      } else {
        window.history.pushState(null, '', nextUrl);
      }
    }
    setRoute(nextRoute);
  }, []);

  return { route, navigate };
}
